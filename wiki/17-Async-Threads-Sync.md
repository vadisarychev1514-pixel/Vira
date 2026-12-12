# 17. Асинхронность (`async`/`await`/`yield`), `Thread` и `lock`

## Асинхронные функции (`async` / `await`) и генераторы (`yield`)

`async`-функции исполняются на нативных потоках ОС (`pthread_create` / `pthread_join`):

```csharp
async i64 heavy_calc(i64 x) {
    return x * x + 10;
}

dyn i64[] gen_nums() {
    yield 10;
    yield 20;
    yield 30;
}

i32 main() {
    var fut = heavy_calc(7);
    print(await fut);  # 59

    for v in gen_nums() { print(v); }
    return 0;
}
```

---

## Потоки (`Thread`), `lock`, `volatile` и `threadlocal`

```csharp
global i32 shared_cnt = 0;
threadlocal i32 tls_val = 11;

void worker() {
    tls_val = 99;
    lock (shared_cnt) {
        shared_cnt += 1;
    }
}

i32 main() {
    volatile i32 flag = 1;
    Thread t = Thread(worker);
    t.start();
    t.join();
    print(shared_cnt, tls_val, flag);  # 1 11 1
    return 0;
}
```

---

## Задачи

1. Запусти две `async`-задачи параллельно и дождись их результатов через `await`.
2. Создай 4 потока `Thread`, инкрементирующих общий счётчик внутри `lock (...) { ... }`.
3. Напиши генератор `yield`, возвращающий первые `N` квадратов чисел.
