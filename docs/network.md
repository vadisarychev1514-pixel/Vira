# Сетевая архитектура Vira

Документ описывает сетевой стек Vira: текущую модель, целевую event-loop архитектуру,
устройство арен, C-модуль `net/net.c`, связку async/await с event loop, методику
бенчмарков и статус этапов.

> Основание: `.kilo/plans/1796300245701-arc-safety-plan.md`.
> Термины: **соединение** — TCP-сокет; **запрос** — один HTTP/1.1 запрос/ответ
> в keep-alive-соединении.

---

## 1. Модель: текущая и целевая

### Текущая (по коду)

- `runtime/net_runtime.ll` — **блокирующие** сокеты: `__net_tcp_listen/accept/send/recv`,
  `__net_http_get`, `__net_http_reply`.
- Модель **thread-per-connection**: один поток на соединение, блокирующее чтение/запись.
- HTTP/1.1 без keep-alive: соединение живёт ровно один запрос.
- TLS — через `dlopen` libssl.
- Нет `epoll`/`O_NONBLOCK`/`io_uring` в исходной редакции (добавлено частично, см. §6).

Проблемы текущей модели:

| Проблема | Следствие |
|---|---|
| Поток на соединение | 10k соединений = 10k потоков, память стека и переключения контекста |
| Блокирующий I/O | ядро простаивает на `accept`/`recv`, один event loop невозможен |
| Одно ядро на цикл | при переходе на 1 event loop — упор в одно ядро, проигрыш Go (GOMAXPROCS) в 4–8 раз |
| Нет keep-alive | оверхед TCP-handshake на каждый запрос, низкий req/s |

### Целевая

- **epoll, edge-triggered** (`EPOLLET`) + `EPOLLRDHUP` — сразу, без level-triggered.
- **Неблокирующие сокеты** (`O_NONBLOCK`), `accept4`, `readv`/`writev`.
- **N воркер-потоков**, у каждого **независимый epoll** и свой `accept` на
  `SO_REUSEPORT`-сокете — с 1-го этапа, а не с 6-го.
- **Две арены на соединение** (см. §2).
- **Async/await** поверх event loop (см. §4).
- Блокирующий API (`tcp_*`, `http_*`) сохраняется для обратной совместимости.

```
        SO_REUSEPORT
   ┌─────────┬─────────┬─────────┐
   │ worker0 │ worker1 │ workerN │   ← N потоков, у каждого свой epoll
   │  epoll  │  epoll  │  epoll  │      (EPOLLET | EPOLLRDHUP)
   └────┬────┴────┬────┴────┬────┘
        │         │         │
     conn_arena  conn_arena  conn_arena     ← живёт пока жив сокет
        │         │         │
     req_arena   req_arena   req_arena      ← сброс после каждого ответа
```

Почему `SO_REUSEPORT` + N воркеров с 1-го этапа: один event loop упирается в одно
ядро и проигрывает Go (`GOMAXPROCS`) в 4–8 раз. `SO_REUSEPORT` даёт ядерный
load-balancing без общего приёма и без блокировок между воркерами.

---

## 2. Две арены: `connection_arena` и `request_arena`

Арена — bump-аллокатор (`arena_new`/`arena_alloc`/`arena_reset`/`arena_free`).
На соединение выделяются **две** арены:

| Арена | Время жизни | Что хранит |
|---|---|---|
| `connection_arena` | пока жив сокет | буферы соединения, состояние keep-alive, TLS-контекст |
| `request_arena` | один запрос | разобранный запрос, заголовки, тело, ответ |

После отправки ответа `request_arena` **сбрасывается** (`arena_reset`), а
`connection_arena` остаётся. Память запроса переиспользуется, а не накапливается.

### Почему это решает RSS на keep-alive

При keep-alive одно соединение обслуживает **сотни тысяч** запросов. Если арена
одна на соединение и не сбрасывается, RSS растёт линейно по числу запросов
(утечка по факту, хотя формально память «жива» до конца соединения). Две арены
разрывают эту связь:

```
100 000 запросов в одном keep-alive-соединении:

  одна арена:   RSS ~ O(число_запросов)   →  утечка
  две арены:    RSS ~ O(1)                →  request_arena сброшен 100 000 раз
```

Целевой критерий: **RSS ≤ 50 МБ на 10k соединений**, стабильный на 100-цикловом
стрессе.

---

## 3. C-модуль `net/net.c`

`net/net.c` (~418 строк, C-ABI, без `main()`, зависит только от libc) — INDIRECT-слой:
тонкие обёртки сисколлов и HTTP/1.1-парсер. Линкуется при `./selfbuild.sh`.
В LLVM IR остаётся только связка с async/await и аренами. Это снимает ад с
выравниванием (`struct epoll_event` на x86_64 — packed, 12 байт) и `errno`.

### Экспортируемые функции

**epoll-обёртки:**

| Функция | Назначение |
|---|---|
| `v_epoll_create()` | `epoll_create1(0)` |
| `v_epoll_add(ep, fd, events)` | `epoll_ctl(ADD)`, `data.fd = fd` |
| `v_epoll_del(ep, fd)` | `epoll_ctl(DEL)` |
| `v_epoll_wait(ep, out_fds, max, ms)` | `epoll_wait`, до 64 событий за вызов, отдаёт массив `fd` |
| `v_set_nonblock(fd)` | `F_SETFL \| O_NONBLOCK` |

**HTTP/1.1 парсер:**

| Функция | Назначение |
|---|---|
| `v_http_parse_request(buf, len, out)` | разбор request-line + заголовков; возвращает `>0` (байт consumed), `0` (неполный запрос), `-1` (ошибка). Заполняет `v_request`: `method`, `path`, `host`, `content_length`, `chunked`, `keep_alive` |
| `v_http_parse_headers(buf, len, out, outsz)` | копирует сырой блок заголовков без финального CRLFCRLF |

Поддерживаемые методы: `GET/POST/PUT/DELETE/HEAD/OPTIONS/PATCH/OTHER`.
Keep-alive определяется по версии (`HTTP/1.1` → keep-alive по умолчанию) и
заголовку `Connection: close/keep-alive`. `Transfer-Encoding: chunked`
распознаётся; `Content-Length` парсится с защитой от переполнения.

**Socket-утилиты:**

| Функция | Назначение |
|---|---|
| `v_write_all(fd, buf, len)` | полная запись с обработкой `EINTR` |
| `v_read_line(fd, buf, max)` | чтение строки до `\n` |

> Примечание: `accept4`/`readv`/`writev` по плану (этап 1) относятся к
> `runtime/net_runtime.ll` (builtins `net_accept4` и т.п.); в `net/net.c` их
> пока нет — см. §6.

В `runtime/net_runtime.ll` дополнительно экспортируются (для IR-связки):
`__net_epoll_create/add/wait`, `__net_set_nonblock`, `__net_tcp_*`,
`__net_http_*`, `__net_udp_*`, `__net_client_*`, `__net_unchunk`,
`__net_is_chunked`, `__net_parse_url/status`.

---

## 4. Async/await и event loop

`async`/`await` в языке уже есть (pthread-реализация). Задача этапа 2 — подключить
`await` к event loop:

- `await tcp_accept(...)` — future, завершается, когда epoll сообщает о новом
  соединении на listen-сокете; поток **не блокируется**.
- `await tcp_read(...)` — future, завершается по `EPOLLIN`/`EPOLLRDHUP`.
- `await tcp_write(...)` — future, завершается по `EPOLLOUT` (частичная запись
  доигрывается через `writev`).

Схема:

```
   await tcp_read(fd)            epoll_wait (EPOLLET)
        │                               │
        ▼                               ▼
   future { state, fd }  ──►  worker loop  ──►  readable?
        │                               │ да
        └──────────  resume  ◄──────────┘
```

Воркер крутит `epoll_wait`, сопоставляет готовый `fd` с future и резюмирует
соответствующую корутину. Один поток обслуживает тысячи соединений, не блокируясь.

---

## 5. Метрики и сравнение с Go

### Что меряем

| Метрика | Как снимаем |
|---|---|
| **req/s** | `wrk`/`hey` против Vira и Go `net/http`, keep-alive |
| **p50 / p99** | latency-гистограмма из `wrk`/`hey` |
| **RSS** | `ps`/`/proc/<pid>/status` (VmRSS) под нагрузкой и после стресса |
| **throughput raw TCP** | `wrk`/`hey` или `tcp` бенч |
| **UDP packets/s, потери** | `bench/net/` UDP-сценарий |

### Инструменты

- `wrk -t<threads> -c<conns> -d<dur> <url>` — основной HTTP-нагрузчик.
- `hey -z <dur> -c <conns> <url>` — альтернатива с гистограммой.
- Go-сервер-эталон: `net/http` с тем же handler.
- Скрипт сравнения: `bench/net/` (этап 6).

### Правила честного замера

1. Одинаковое железо, один и тот же `wrk`-сценарий для Vira и Go.
2. `GOMAXPROCS` = число воркеров Vira (паритет по ядрам).
3. Прогрев (JIT/кэши) до замера; медиана из 3–5 прогонов.
4. keep-alive обязателен; отдельно — `Connection: close`.
5. RSS снимать **после** 100-циклового стресса, а не только на пике.

Целевые критерии (из плана):

- HTTP keep-alive: **req/s ≥ Go**, **p99 ≤ Go**.
- Raw TCP: throughput ≥ Go.
- UDP: packets/s ≥ Go, потери 0.
- TLS: req/s ≥ Go.
- RSS: ≤ 50 МБ на 10k соединений.

---

## 6. Статус этапов

Отметки отражают фактическое состояние репозитория на момент написания
(проверено по `runtime/net_runtime.ll`, `net/net.c`, `compiler/03_expr.lang`,
`tests/`, `bench/`).

| Этап | Содержание | Статус | Чекбоксы |
|---|---|---|---|
| 1 | Неблокирующий I/O + epoll-ядро + воркеры | 🟡 частично | `[x]` epoll-обёртки (`__net_epoll_*` в заголовке драйвера) · `[x]` `net_set_nonblock` · `[x]` builtins `epoll_*` · `[x]` `accept4` (`__net_async_accept`) · `[x]` `SO_REUSEPORT` + N воркеров (`bench/net/vira_server.lang`) · `[x]` `tests/t70.lang`, `tests/t71.lang` · `[ ]` `readv`/`writev` |
| 2 | Async TCP + async/await | 🟡 частично | `[x]` `__net_async_accept`/`__net_async_write`, `net_wait_fd` с таймаутом · `[x]` `tests/t72.lang` · `[ ]` синтаксис `await tcp_*` |
| 3 | HTTP/1.1 сервер (keep-alive, chunked, sendfile, арены) | 🟡 частично | `[x]` HTTP/1.1 парсер в `net/net.c` (keep-alive/chunked) · `[x]` keep-alive в рантайме: `tcp_recv_request`/`tcp_recv_request_i` (per-fd пользовательский буфер, pipelining) + `http_reply_keepalive` (`Connection: keep-alive`) · `[x]` `std/http.va` `Server`, переписанный `std/http_server.va` · `[x]` арены (`runtime/arena_runtime.ll`, `tests/t73.lang`) · `[x]` `tests/t74.lang` (100 запросов по одному соединению) · `[ ]` `sendfile` |
| 4 | HTTP-клиент (пул, async, TLS) | 🟡 частично | `[x]` `__net_client_*` (базовый клиент) · `[x]` `Client` в `std/http.va` с повторным использованием соединения · `[ ]` пул соединений · `[ ]` async `http_get` · `[ ]` TLS |
| 5 | UDP (`recvmmsg`/`sendmmsg`) | 🟡 частично | `[x]` `__net_udp_open/send/recv` + builtin `udp_*` · `[ ]` `recvmmsg`/`sendmmsg` · `[ ]` тест в `tests/` |
| 6 | Бенчмарки и тюнинг | 🟡 частично | `[x]` `bench/net/` (`loadgen.c`, `ref_server.c`, `go_server.go`, `run.sh`) · `[x]` Vira-сервер: epoll + `SO_REUSEPORT` + `TCP_NODELAY` (`net_set_nodelay`) · `[x]` замер на этой машине: ~1.47M req/s, p50 ~0.25 ms (50 соединений, pipeline 10, 10 с) · `[ ]` `SO_BUSY_POLL` · `[ ]` таблица Vira vs Go на одной машине |
| 7 | io_uring (опционально) | ⚪ не начат | `[ ]` `io_uring_setup/enter` · `[ ]` флаг `--net-backend` |

Легенда: `[x]` сделано · `[ ]` нет · 🟡 частично · ⚪ не начат.

### Критерии готовности (на каждый этап)

- `./selfbuild.sh` собирается (мост линкуется вручную).
- `./lang test` — все тесты, включая новые.
- Бенчмарк: Vira ≥ Go по req/s и p99 (или зафиксировано, где нет).
- 100-цикловой стресс: RSS стабилен, утечек нет.
- `git diff --stat` — только плановые изменения.

### Вне зоны

HTTP/2, QUIC, HTTP/3, прокси/балансировщики, pipelining (осознанно не делаем).