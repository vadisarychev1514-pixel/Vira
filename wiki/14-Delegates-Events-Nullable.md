# 14. Делегаты, события, лямбды и Nullable (`T?`)

## Делегаты и события (`delegate`, `event`)

```csharp
delegate i32 BinaryOp(i32 a, i32 b);

i32 mul(i32 x, i32 y) { return x * y; }

class Button {
    event void OnClick();
    void Press() { OnClick(); }
}

void handler1() { print("Clicked 1!"); }
void handler2() { print("Clicked 2!"); }

i32 main() {
    BinaryOp op = mul;
    print(op(6, 7));  # 42

    Button btn = new Button();
    btn.OnClick += handler1;
    btn.OnClick += handler2;
    btn.Press();
    return 0;
}
```

---

## Лямбда-выражения и Nullable (`T?`, `null`, `?.`, `??`)

```csharp
class Box {
    i32 val;
    Box(i32 v) { this.val = v; }
}

i32 main() {
    i32? maybe = null;
    i32 safe = maybe ?? 100;
    print(safe);  # 100

    Box? b = null;
    i32? x = b?.val;
    print(x ?? -1);  # -1
    return 0;
}
```

---

## Задачи

1. Создай делегат `FilterFn(i32 x) -> bool` и передай его в функцию фильтрации.
2. Сделай событие `OnChanged`, подпиши 2 обработчика через `+=`, вызови, затем отпиши один через `-=`.
3. Напиши пример безопасной цепочки с `T?`, `?.` и `??`.
