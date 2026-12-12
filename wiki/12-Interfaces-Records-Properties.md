# 12. Интерфейсы, `records`, свойства `init`, `with` и `using`

## Интерфейсы и `using` (`IDisposable`)

```csharp
interface IDisposable {
    void Dispose();
}

class FileBox implements IDisposable {
    i32 fd;
    FileBox(i32 f) { this.fd = f; }
    void Dispose() {
        print($"Закрыт fd={this.fd}");
    }
}

i32 main() {
    using (FileBox f = new FileBox(3)) {
        print($"Работаем с fd={f.fd}");
    }
    return 0;
}
```

---

## `abstract`, `sealed`, `partial`, анонимные объекты

`abstract`-класс нельзя создать через `new` (ошибка `VA218`), а `sealed`-класс нельзя наследовать (`VA219`). Отдельного синтаксиса абстрактных методов (`void run();`) в языке нет: абстрактный класс задаёт общие поля и обычные методы с телами, а наследники их переопределяют.

```csharp
abstract class BaseItem {
    i32 kind;
}

sealed class Leaf : BaseItem {
    i32 val;
    Leaf(i32 k, i32 v) { kind = k; val = v; }
}

partial class Part { i32 a; }
partial class Part { i32 b; }

# Анонимный объект
var anon = new { x = 10, y = 20 };
print(anon.x + anon.y);
```

```csharp
i32 main() {
    Leaf l = new Leaf(1, 99);
    print(l.kind, l.val);   # 1 99
    return 0;
}
```

---

## `record`, `{ get; init; }` и `with`

```csharp
record Point(i32 X, i32 Y) {
    i32 Z { get; init; }
}

i32 main() {
    Point p1 = new Point(10, 20);
    Point p2 = p1 with { X = 99 };
    print(p2.X, p2.Y);  # 99 20
    return 0;
}
```

---

## Задачи

1. Создай `interface ILogger { void log(str msg); }` и два класса `ConsoleLogger`, `FileLogger`, реализующие его.
2. Создай `record User(str Name, i32 Age)`, создай копию через `with { Age = 25 }` и выведи оба объекта.
3. Реализуй `IDisposable` и проверь автоматический вызов `Dispose()` на выходе из блока `using`.
