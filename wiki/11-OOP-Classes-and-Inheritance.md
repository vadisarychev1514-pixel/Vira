# 11. ООП: классы, конструкторы, наследование и модификаторы

## Классы, конструкторы и деструкторы

```csharp
class Resource {
    public i32 id;
    private i32 secret;

    Resource(i32 id) {
        this.id = id;
        this.secret = id * 10;
    }

    ~Resource() {
        print($"Ресурс {this.id} освобождён");
    }

    public i32 get_secret() {
        return this.secret;
    }
}
```

---

## Наследование, `: this(...)`, `: base(...)`, `static` и `readonly`

```csharp
class Animal {
    readonly i32 legs;
    static i32 count = 0;

    static Animal() {
        count = 100;
    }

    Animal(i32 l) {
        this.legs = l;
        count++;
    }

    void speak() {
        print("...");
    }
}

class Dog : Animal {
    Dog() : base(4) { }
    void bark() {
        print("Гав!");
    }
}
```

Поддерживаются:
- `public`, `private`, `protected`
- `readonly` поля (запись разрешена только в конструкторе) и `static readonly`
- Перегрузка конструкторов по числу аргументов и делегирование `: this(...)` / `: base(...)`
- Статический конструктор `static C()` (вызывается автоматически перед `main`)

---

## Задачи

1. Создай класс `BankAccount` с `private i64 balance`, методами `deposit`, `withdraw` и конструктором.
2. Создай иерархию `Shape -> Rectangle` с `: base(...)` и конструктором по умолчанию `: this(1, 1)`.
3. Добавь в класс `Config` поля `readonly i32 port` и `static readonly i32 max_conn = 64` и проверь чтение.
