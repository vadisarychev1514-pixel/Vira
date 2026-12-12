# 18. Метапрограммирование, рефлексия и препроцессор

## Атрибуты и простая рефлексия

```csharp
[Serializable]
class User {
    i32 id;
    str name;
}

i32 main() {
    User u;
    print(typeof(u).name);
    print(nameof(u));
    print(sizeof(User));
    for f in get_fields(User) {
        print(f);
    }
    return 0;
}
```

---

## Препроцессор (`#define`, `#if`, `#ifdef`, `#else`, `#endif`, `#include`)

```csharp
#define VERSION 2
#define DEBUG_MODE

#if VERSION >= 2
#define GREETING "Vira v2"
#else
#define GREETING "v1"
#endif

i32 main() {
    print(GREETING);
#ifdef DEBUG_MODE
    print("Отладка включена");
#endif
    return 0;
}
```

---

## Задачи

1. Используй `get_fields(...)` для вывода всех полей класса `Product(i32 id, str title, double price)`.
2. Напиши условную компиляцию через `#ifdef PROD` / `#else` / `#endif`.
3. Вынеси вспомогательную функцию в файл `utils.va` и подключи его через `#include "utils.va"`.
