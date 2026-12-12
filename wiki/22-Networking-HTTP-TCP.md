# 22. Работа с сетью (`HttpClient`, `HTTPS`, `TcpListener`, `UdpClient`, `json_get`)

В Vira встроен полноценный сетевой стек в стиле C# (`System.Net.Http` + `System.Net.Sockets`) с нативным **HTTPS**, декодированием **`Transfer-Encoding: chunked`**, **таймаутами**, **UDP** и **JSON-экстрактором `json_get`**.

> Честный нюанс про HTTPS: TLS не линкуется в бинарь — рантайм на первом HTTPS-запросе подгружает `libssl` через `dlopen` (`libssl.so.3`, fallback `libssl.so`) и вызывает OpenSSL (`TLS_method`, `SSL_new`, `SSL_connect`, …). Если на машине нет OpenSSL, `http://`-запросы продолжают работать, а `https://` — нет. Проверено вживую: `http_get("https://example.com/")` и `HttpClient.get("https://…")` возвращают 200.

---

## Запрос к OpenRouter API в 5 строк

```csharp
HttpClient ai = new HttpClient()
ai.set_timeout(15000)
ai.bearer("sk-or-v1-ТВОЙ_КЛЮЧ")

str payload = "{\"model\":\"openai/gpt-4o-mini\",\"messages\":[{\"role\":\"user\",\"content\":\"Привет!\"}]}"
HttpResponse res = ai.post_json("https://openrouter.ai/api/v1/chat/completions", payload)

if (res.ok) {
    print(json_get(res.body, "choices.0.message.content"))
} else {
    print($"HTTP {res.status}: {res.body}")
}
```

### Методы `HttpClient` и поля `HttpResponse`
- `client.bearer(token)` — сразу ставит `Authorization: Bearer <token>` и `Content-Type: application/json`
- `client.set_header(key, value)` / `client.add_header(key, value)`
- `client.set_timeout(ms)` — таймаут на приём/отправку (`SO_RCVTIMEO` / `SO_SNDTIMEO`, по умолчанию `30000` мс)
- `client.get(url)`, `client.get_string(url)`, `client.post(url, body)`, `client.post_json(url, json)`, `client.put(url, body)`, `client.delete(url)`
- `HttpResponse`: `.status` (`i32`), `.ok` (`bool`, 200..299), `.body` / `.content` (`str`), `.headers` (`str`)
- `json_get(json_str, "a.b.0.c")` — быстрое извлечение значений из JSON (объекты и массивы любой вложенности)

---

## HTTP-сервер с роутингом на `TcpListener`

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

---

## `TcpClient` (прямой TCP-клиент)

```csharp
TcpClient cli = new TcpClient("127.0.0.1", 8080)
cli.send("PING\n")
str reply = cli.recv(1024)
print(reply)
cli.close()
```

---

## `UdpClient`

```csharp
UdpClient srv = new UdpClient(9000)
UdpClient cli = new UdpClient()
cli.send_to("127.0.0.1", 9000, "UDP_PING")
str msg = srv.recv(1024)
print(msg)
cli.close()
srv.close()
```

---

## Полный список низкоуровневых сетевых функций

- **HTTP-сервер**: `http_method(raw)`, `http_path(raw)`, `http_body(raw)`, `http_reply(cli, html)`, `http_reply_json(cli, json)`, `http_reply_status(cli, code, ctype, body)`
- **Быстрые HTTP-запросы**: `http_get(url)`, `http_post(url, body)`
- **Сырой TCP**: `tcp_connect(host, port)`, `tcp_listen(port)`, `tcp_listen_reuseport(port)`, `tcp_accept(srv)`, `tcp_send(fd, data)`, `tcp_recv(fd, max_bytes)`, `tcp_recv_request(fd, max_bytes)`, `tcp_close(fd)`
- **Асинхронность и epoll** (нативный неблокирующий стек в `runtime/net_runtime.ll`, без блокирующих промежуточных слоёв): `tcp_async_accept`, `tcp_async_write`, `net_wait_fd`, `net_set_nonblock`, `net_set_nodelay`, `num_cores`, `epoll_create`, `epoll_add`, `epoll_wait`
- **JSON**: `json_get(json_str, "path.0.key")`

Альтернатива магическим классам выше — рукописный модуль `std/http.va` (keep-alive сервер + класс `Client` с `Client.open(host, port)`, `get`, `post`, `close` поверх `tcp_*`) и высокоуровневый `std/http_server.va` (`module http_server` с `pub class Request/Response`, `IHandler`, `listen(port, handler)`, `ok(body)`, `not_found()`). Подключение — `import "std/http_server.va";`, вызовы — `http_server.listen(...)`.
