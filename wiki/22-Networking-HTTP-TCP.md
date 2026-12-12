# 22. Работа с сетью (`HttpClient`, `HTTPS`, `TcpListener`, `UdpClient`, `json_get`)

> Сеть — поток байтов за границей программы: сначала проверьте границу, потом доверяйте данным.

## Цели главы

- Выполнить HTTPS-запрос `GET` к `example.com` и напечатать `status` и `ok` ответа.
- Отправить `POST`-JSON через `post_json` и объяснить, почему HTTP-статус `405` — это данные ответа, а не авария клиента.
- Собрать TCP-сервер на `TcpListener`, TCP- и UDP-клиентов и объяснить ping-pong на уровне `send`/`recv`.
- Назвать, что происходит при первом HTTPS-запросе в рантайме и что будет, если на машине нет OpenSSL.

## 1. Сеть как поток: интерфейс вместо реализации

В духе SICP («streams and interfaces») сетевой стек Vira — это поток байтов плюс договор об интерфейсе поверх него. Встроен полноценный стек в стиле C# (`System.Net.Http` + `System.Net.Sockets`): нативный **HTTPS**, декодирование **`Transfer-Encoding: chunked`**, **таймауты**, **UDP** и **JSON-экстрактор `json_get`**.

> Честный нюанс про HTTPS: TLS не линкуется в бинарь — рантайм на первом HTTPS-запросе подгружает `libssl` через `dlopen` (`libssl.so.3`, fallback `libssl.so`) и вызывает OpenSSL (`TLS_method`, `SSL_new`, `SSL_connect`, …). Если на машине нет OpenSSL, `http://`-запросы продолжают работать, а `https://` — нет. Проверено вживую: `http_get("https://example.com/")` и `HttpClient.get("https://…")` возвращают 200.

По терминологии задания это та же точка входа в рантайме: `runtime/net_runtime.ll`, функция `__net_ensure_ssl`. Классы `HttpClient`, `TcpListener`, `TcpClient`, `UdpClient` — «компиляторная магия»: их методы не написаны на Vira, они встроены в компилятор и рантайм, а вызываются как обычные методы обычных классов.

Минимальная проверка HTTPS — обе дороги («быстрая функция» и «класс») в одной программе:

```csharp
i32 main() {
    HttpClient c = new HttpClient()
    c.set_timeout(15000)
    HttpResponse r = c.get("https://example.com/")
    print(r.status, r.ok)
    print(http_get("https://example.com/") != "")
    return 0
}
```

Проверенный вывод:

```text
200 1
1
```

Защитное программирование на этой границе (в духе McConnell, *Code Complete*): сетевой ответ — недоверенные данные. Статус `404` или `405` не обязан быть исключением: сначала читайте `.status` и `.ok`, и только потом разбирайте `.body`.

## 2. `HttpClient`: заголовки, таймаут, методы и `HttpResponse`

Настройка клиента делается вызовами до запроса:

```csharp
HttpClient ai = new HttpClient()
ai.set_timeout(15000)
ai.bearer("sk-or-v1-ТВОЙ_КЛЮЧ")
```

- `client.bearer(token)` — сразу ставит `Authorization: Bearer <token>` и `Content-Type: application/json`
- `client.set_header(key, value)` / `client.add_header(key, value)`
- `client.set_timeout(ms)` — таймаут на приём/отправку (`SO_RCVTIMEO` / `SO_SNDTIMEO`, по умолчанию `30000` мс)
- `client.get(url)`, `client.get_string(url)`, `client.post(url, body)`, `client.post_json(url, json)`, `client.put(url, body)`, `client.delete(url)`
- `HttpResponse`: `.status` (`i32`), `.ok` (`bool`, 200..299), `.body` / `.content` (`str`), `.headers` (`str`)
- `json_get(json_str, "a.b.0.c")` — быстрое извлечение значений из JSON (объекты и массивы любой вложенности)

Шаблон запроса к API (токен — свой, настоящий ключ в учебный код и в логи не вписываем):

```csharp
str payload = "{\"model\":\"openai/gpt-4o-mini\",\"messages\":[{\"role\":\"user\",\"content\":\"Привет!\"}]}"
HttpResponse res = ai.post_json("https://openrouter.ai/api/v1/chat/completions", payload)

if (res.ok) {
    print(json_get(res.body, "choices.0.message.content"))
} else {
    print($"HTTP {res.status}: {res.body}")
}
```

Те же методы проверялись живьём на `example.com` (без настоящего API-ключа): `set_header`, `bearer`, `post_json` и `get_string` компилируются и выполняются; `POST`/`PUT`/`DELETE` на `example.com` возвращают статус `405` (сервер метод не разрешает) и `ok == 0`, а `GET` — `200`. Это и есть защитный вывод: `405` говорит о сервере и методе, а не о том, что клиент «сломался».

## 3. HTTP-сервер с роутингом на `TcpListener`

```csharp
TcpListener srv = new TcpListener(8080)
srv.start()

while (true) {
    TcpClient cli = srv.accept()
    str raw = cli.recv(4096)
    str method = http_method(raw)
    str path = http_path(raw)
    str body = http_body(raw)

    if (path == "/api") {
        http_reply_json(cli, "{\"ok\":true}")
    } else {
        http_reply(cli, $"<h1>{method} {path}</h1>")
    }
    cli.close()
}
```

Приёмы `accept()` / `recv()` / `http_method()` / `http_path()` / `http_reply_json()` в этой главе проверены парой «одноразовый сервер + клиент» на свободном порту: сервер напечатал `GET /api`, клиент получил ответ `200 OK` с телом `{"ok":true}`. Цикл выше — та же механика, повторённая бесконечно; выбирайте свободный порт под свою машину.

## 4. `TcpClient` и `UdpClient`: прямой ping-pong

```csharp
TcpClient cli = new TcpClient("127.0.0.1", 8080)
cli.send("PING\n")
str reply = cli.recv(1024)
print(reply)
cli.close()
```

```csharp
UdpClient srv = new UdpClient(9000)
UdpClient cli = new UdpClient()
cli.send_to("127.0.0.1", 9000, "UDP_PING")
str msg = srv.recv(1024)
print(msg)
cli.close()
srv.close()
```

TCP ping-pong и UDP-обмен в проверочной паре сработали: клиент отправил текстовый запрос, сервер ответил JSON, а UDP-пакет дошёл одним сообщением `UDP_PING` без установки соединения. Граница здесь та же, что у HTTP: `recv` возвращает строку потока, и её формат — договор двух ваших программ, а не обещание Vira сохранять границы сообщений.

## 5. Низкоуровневые функции и рукописные модули

- **HTTP-сервер**: `http_method(raw)`, `http_path(raw)`, `http_body(raw)`, `http_reply(cli, html)`, `http_reply_json(cli, json)`, `http_reply_status(cli, code, ctype, body)`
- **Быстрые HTTP-запросы**: `http_get(url)`, `http_post(url, body)`
- **Сырой TCP**: `tcp_connect(host, port)`, `tcp_listen(port)`, `tcp_listen_reuseport(port)`, `tcp_accept(srv)`, `tcp_send(fd, data)`, `tcp_recv(fd, max_bytes)`, `tcp_recv_request(fd, max_bytes)`, `tcp_close(fd)`
- **Асинхронность и epoll** (нативный неблокирующий стек в `runtime/net_runtime.ll`, без блокирующих промежуточных слоёв): `tcp_async_accept`, `tcp_async_write`, `net_wait_fd`, `net_set_nonblock`, `net_set_nodelay`, `num_cores`, `epoll_create`, `epoll_add`, `epoll_wait`
- **JSON**: `json_get(json_str, "path.0.key")`

Альтернатива магическим классам выше — рукописный модуль `std/http.va` (keep-alive сервер + класс `Client` с `Client.open(host, port)`, `get`, `post`, `close` поверх `tcp_*`) и высокоуровневый `std/http_server.va` (`module http_server` с `pub class Request/Response`, `IHandler`, `listen(port, handler)`, `ok(body)`, `not_found()`). Подключение — `import "std/http_server.va";`, вызовы — `http_server.listen(...)`. Список рукописных модулей целиком — в главе 26: [26-Std-Modules-and-Prelude](26-Std-Modules-and-Prelude.md).

## Совершенный код

- Ставьте `set_timeout(ms)` до первого запроса: умолчание `30000` мс может быть не тем таймаутом, который нужен вашей программе.
- Проверяйте `res.ok` и печатайте `res.status` при неудаче; разбирайте тело через `json_get` только после успешной проверки.
- Не печатайте токен из `bearer(...)` и не храните настоящий ключ в учебном исходнике.
- Закрывайте сокеты (`cli.close()`) на всех путях выхода из обработчика, а не только на счастливом пути.
- Помните про среду HTTPS: нет `libssl` рядом с рантаймом — `http://` работает, `https://` нет (см. раздел 1).
- Для сервера на потоке явно называйте метод и путь (`http_method`, `http_path`), а не ищите подстроки в сыром `raw` вручную.

## Упражнения

1. ★ Выполните `GET https://example.com/` через `http_get` и через `HttpClient.get`; напечатайте оба статуса и убедитесь, что оба равны `200`.
2. ★★ Отправьте `post_json("https://example.com/", "{\"ping\":true}")`; напечатайте `status` и `ok`. Объясните одной фразой, почему `405` — не ошибка клиента.
3. ★★ Напишите пару TCP-программ ping-pong на свободном порту: сервер отвечает на `PING` строкой `PONG`, клиент печатает ответ и закрывается.
4. ★★ Добавьте в сервер из раздела 3 ветку для неизвестного пути через `http_reply_status(cli, 404, ...)` вместо страницы-заглушки.
5. ★★★ Сделайте UDP ping-pong из раздела 4 двусторонним: второй участник отвечает эхом, а программа печатает оба сообщения и закрывает оба сокета.

## Типичные ошибки

- `VA410: missing runtime net_runtime.ll` — рядом с бинарём нет рантайма сети (см. главу 27: [27-Error-Codes-Limits-Tooling](27-Error-Codes-Limits-Tooling.md)); это ошибка упаковки/запуска, а не вашего запроса.
- `VA320: unknown constructor … with argument` — неверные аргументы конструктора магического класса (например, `TcpClient` не с той парой «хост, порт»); сверьтесь с сигнатурами из разделов 3–4.
- `VA208: import not found` — путь к рукописному модулю (`std/http_server.va`) не нашёлся; проверьте написание пути и каталог, из которого запускается компилятор.
- Статус `405`/`404` в `.status` при живом клиенте — не код ошибки компилятора, а ответ сервера: читайте `.status`/`.ok`, прежде чем винить сеть.

## Резюме и контрольные вопросы

- HTTPS работает через рантаймную подгрузку `libssl` (`dlopen`, `__net_ensure_ssl`); без OpenSSL доступен только `http://`.
- `HttpClient` — интерфейс над потоком: `bearer`/`set_header`/`set_timeout` до запроса, методы `get`/`get_string`/`post`/`post_json`/`put`/`delete` возвращают `HttpResponse` с полями `.status`, `.ok`, `.body`, `.headers`.
- `TcpListener`/`TcpClient`/`UdpClient` — тот же поток без HTTP-надстройки; ping-pong проверен живой парой клиент/сервер.

1. Что именно подгружается при первом HTTPS-запросе и что случится без `libssl`?
2. Почему тело ответа нельзя разбирать `json_get` до проверки `res.ok`?
3. Чем `post_json` на `example.com` со статусом `405` отличается от сетевой аварии?

## Задачи к главе

1. **HTTPS-клиент:** программа печатает статус и первые 200 символов тела `GET https://example.com/`; при `ok == false` печатает статус и заголовки.
2. **JSON-консоль:** запрос с `bearer` (токен-заглушка) и `post_json`; полезная нагрузка извлекается `json_get(res.body, "choices.0.message.content")` только в ветке `res.ok`.
3. **Мини-сервер:** `TcpListener` на свободном порту, роутинг `/api` → JSON, всё остальное → `http_reply_status` с кодом `404`.
4. **UDP-проверка:** две программы (или две роли в одной) обмениваются `UDP_PING`/`UDP_PONG`; обе корректно закрывают сокеты.
