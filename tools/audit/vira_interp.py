#!/usr/bin/env python3
"""Эталонный интерпретатор Vira (tier A харнесса OD-2).

Исполняет исходники runtime/prelude/*.lang напрямую на Python — независимая
реализация той же семантики, которую компилятор опускает в LLVM IR. Расхождения
интерпретатора и скомпилированного кода — кандидаты в баги кодогенерации.

Семантика снята исполнением и чтением компилятора (см. KNOWN_DEVIATIONS.md):
  - целочисленные +,-,* считаются в расширенной ширине (i32->i64, i64->i128),
    заворачивание в declared width — при присваивании/передаче (04_ops.lang);
  - / и % — C-стиль (к нулю), в ширине широкого операнда, без расширения;
    b==0 -> DivisionByZero, INT_MIN/-1 -> ArithmeticOverflow;
  - сдвиги в ширине широкого операнда; amount<0 или >= ширины ->
    ShiftOutOfRange; >> арифметический, >>> логический;
  - сравнения с NaN — всегда false (упорядоченные fcmp), включая !=;
  - строки — изменяемые байтовые буферы UTF-8; s[i] — ЗНАКОВЫЙ байт (i8);
  - chr: c<128 (включая отрицательные) — один байт c&0xFF, дальше 2/3/4 байта
    UTF-8; ord — декодирование кодпоинта с первой позиции;
  - целочисленный литерал: i32, если влезает, иначе i64 (03_expr.lang:3315).
"""
import re
import sys

sys.setrecursionlimit(1_000_000)

# ----------------------------- исключения -----------------------------

class ViraError(Exception):
    """Ошибка времени выполнения Vira (имя как в catch)."""

    def __init__(self, name):
        super().__init__(name)
        self.name = name


def div_zero():
    return ViraError("DivisionByZero")


def idx_oob():
    return ViraError("IndexOutOfBounds")


def shift_oob():
    return ViraError("ShiftOutOfRange")


def arith_ovf():
    return ViraError("ArithmeticOverflow")


def pop_empty():
    return ViraError("PopFromEmptyArray")


def invalid_int():
    return ViraError("InvalidInteger")


# ----------------------------- лексер -----------------------------

TWO_OPS = ["==", "!=", "<=", ">=", "&&", "||", "++", "--", "+=", "-=",
           "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>=", "->", "=>",
           "<<", ">>", ">>>", ".."]
ONE_OPS = set("+-*/%<>=!&|^~()[]{},;:.?")

ESCAPES = {"n": 10, "t": 9, "r": 13, "0": 0, "'": 39, "\\": 92, '"': 34}


class Tok:
    __slots__ = ("kind", "val", "pos")

    def __init__(self, kind, val, pos):
        self.kind = kind  # id, int, double, str, op, eof
        self.val = val
        self.pos = pos

    def __repr__(self):
        return f"Tok({self.kind},{self.val!r})"


def lex(src):
    toks = []
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if c in " \t\r\n":
            i += 1
            continue
        if c == "#":  # комментарий до конца строки
            while i < n and src[i] != "\n":
                i += 1
            continue
        if c == '"':
            i += 1
            buf = []
            while i < n and src[i] != '"':
                if src[i] == "\\":
                    esc = src[i + 1]
                    if esc not in ESCAPES:
                        raise SyntaxError(f"VA109 unknown escape \\{esc}")
                    buf.append(ESCAPES[esc])
                    i += 2
                else:
                    buf.append(ord(src[i]))
                    i += 1
            if i >= n:
                raise SyntaxError("незакрытая строка")
            i += 1
            toks.append(Tok("str", bytes(buf), i))
            continue
        if c.isdigit():
            j = i
            while j < n and src[j].isdigit():
                j += 1
            if j < n and src[j] == "." and j + 1 < n and src[j + 1].isdigit():
                j += 1
                while j < n and src[j].isdigit():
                    j += 1
                if j < n and src[j] in "eE":
                    k = j + 1
                    if k < n and src[k] in "+-":
                        k += 1
                    if k < n and src[k].isdigit():
                        j = k
                        while j < n and src[j].isdigit():
                            j += 1
                toks.append(Tok("double", float(src[i:j]), i))
            else:
                toks.append(Tok("int", int(src[i:j]), i))
            i = j
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            toks.append(Tok("id", src[i:j], i))
            i = j
            continue
        matched = False
        for op in TWO_OPS:
            if src.startswith(op, i):
                if op == ">>" and src.startswith(">>>", i):
                    continue
                toks.append(Tok("op", op, i))
                i += len(op)
                matched = True
                break
        if matched:
            continue
        if src.startswith(">>>", i):
            toks.append(Tok("op", ">>>", i))
            i += 3
            continue
        if c in ONE_OPS:
            toks.append(Tok("op", c, i))
            i += 1
            continue
        raise SyntaxError(f"неожиданный символ {c!r} на {i}")
    toks.append(Tok("eof", None, n))
    return toks


# ----------------------------- парсер -----------------------------

TYPES = {"i64", "i32", "i1", "i8", "i16", "double", "str"}
INT_TYPES = {"i64": 64, "i32": 32, "i1": 1, "i8": 8, "i16": 16}


def is_type_start(t):
    if t.kind != "id":
        return False
    if t.val in TYPES:
        return True
    if t.val == "dyn":
        return True
    return False


class Parser:
    def __init__(self, toks):
        self.toks = toks
        self.i = 0

    def pk(self, k=0):
        return self.toks[min(self.i + k, len(self.toks) - 1)]

    def next(self):
        t = self.toks[self.i]
        self.i += 1
        return t

    def expect(self, val):
        t = self.next()
        if t.val != val:
            raise SyntaxError(f"ожидалось {val!r}, получено {t.val!r} @ {t.pos}")
        return t

    def accept(self, val):
        if self.pk().val == val:
            return self.next()
        return None

    # ---- типы ----
    def parse_type(self):
        t = self.next()
        if t.val == "dyn":
            el = self.next().val
            self.expect("[")
            self.expect("]")
            return f"dyn {el}[]"
        return t.val

    # ---- функции ----
    def parse_functions(self):
        fns = {}
        while self.pk().kind != "eof":
            self.parse_fn(fns)
        return fns

    def parse_fn(self, fns):
        ret = self.parse_type()
        name = self.next().val
        self.expect("(")
        params = []
        if self.pk().val != ")":
            while True:
                pt = self.parse_type()
                pn = self.next().val
                params.append((pt, pn))
                if not self.accept(","):
                    break
        self.expect(")")
        self.expect("{")
        body = self.parse_block()
        fns[name] = {"ret": ret, "params": params, "body": body}

    # ---- операторы ----
    def parse_block(self):
        if self.pk().val == "{":  # тела while/if: скобку едим здесь, у fn — снаружи
            self.next()
        stmts = []
        while self.pk().val != "}" and self.pk().kind != "eof":
            stmts.append(self.parse_stmt())
        self.expect("}")
        return stmts

    def parse_stmt(self):
        t = self.pk()
        # decl: TYPE name [= expr]
        if is_type_start(t) and self._looks_like_decl():
            ty = self.parse_type()
            out = []
            while True:
                name = self.next().val
                init = None
                if self.accept("="):
                    init = self.parse_expr()
                out.append(("decl", ty, name, init))
                if not self.accept(","):
                    break
            self.accept(";")
            return ("seq", out)
        if t.val == "if":
            return self.parse_if()
        if t.val == "while":
            self.next()
            self.expect("(")
            cond = self.parse_expr()
            self.expect(")")
            body = self.parse_block()
            return ("while", cond, body)
        if t.val == "return":
            self.next()
            e = None
            if self.pk().val not in ("}", ";"):
                e = self.parse_expr()
            self.accept(";")
            return ("return", e)
        if t.val == "break":
            self.next()
            self.accept(";")
            return ("break",)
        if t.val == ";":
            self.next()
            return ("nop",)
        # expression statement (присваивание, вызов, ++/--, индексная запись)
        e = self.parse_expr()
        self.accept(";")
        return ("expr", e)

    def _looks_like_decl(self):
        # TYPE name — отличаем от приведения i64(x): после типа идёт имя
        k = 1
        if self.pk().val == "dyn":
            k += 1  # elem
            k += 2  # [ ]
        t2 = self.pk(k)
        return t2.kind == "id"

    def parse_if(self):
        self.next()
        self.expect("(")
        cond = self.parse_expr()
        self.expect(")")
        then = self.parse_block()
        branches = [(cond, then)]
        els = []
        while self.accept("elif"):
            self.expect("(")
            c2 = self.parse_expr()
            self.expect(")")
            b2 = self.parse_block()
            branches.append((c2, b2))
        if self.accept("else"):
            if self.pk().val == "if":
                els = [self.parse_if()]
            else:
                els = self.parse_block()
        return ("if", branches, els)

    # ---- выражения (цепочка приоритетов 04_ops.lang) ----
    def parse_expr(self):
        return self.parse_or()

    def parse_or(self):
        e = self.parse_and()
        while self.pk().val == "||":
            self.next()
            r = self.parse_and()
            e = ("or", e, r)
        return e

    def parse_and(self):
        e = self.parse_cmp()
        while self.pk().val == "&&":
            self.next()
            r = self.parse_cmp()
            e = ("and", e, r)
        return e

    def parse_cmp(self):
        e = self.parse_bit()
        while self.pk().val in ("==", "!=", "<", "<=", ">", ">="):
            op = self.next().val
            r = self.parse_bit()
            e = ("cmp", op, e, r)
        return e

    def parse_bit(self):
        e = self.parse_shift()
        while self.pk().val in ("&", "^", "|"):
            op = self.next().val
            r = self.parse_shift()
            e = ("bit", op, e, r)
        return e

    def parse_shift(self):
        e = self.parse_add()
        while self.pk().val in ("<<", ">>", ">>>"):
            op = self.next().val
            r = self.parse_add()
            e = ("shift", op, e, r)
        return e

    def parse_add(self):
        e = self.parse_mul()
        while self.pk().val in ("+", "-"):
            op = self.next().val
            r = self.parse_mul()
            e = ("arith", op, e, r)
        return e

    def parse_mul(self):
        e = self.parse_pow()
        while self.pk().val in ("*", "/", "%"):
            op = self.next().val
            r = self.parse_pow()
            e = ("arith", op, e, r)
        return e

    def parse_pow(self):
        e = self.parse_unary()
        while self.pk().val == "**":
            self.next()
            r = self.parse_unary()
            e = ("pow", e, r)
        return e

    def parse_unary(self):
        t = self.pk()
        if t.val == "-":
            self.next()
            return ("neg", self.parse_unary())
        if t.val == "!":
            self.next()
            return ("not", self.parse_unary())
        if t.val == "~":
            self.next()
            return ("bnot", self.parse_unary())
        if t.val == "+":
            self.next()
            return self.parse_unary()
        return self.parse_postfix()

    def parse_postfix(self):
        e = self.parse_primary()
        while True:
            t = self.pk()
            if t.val == "(" and e[0] == "name":
                e = self.parse_call(e)
            elif t.val == "[":
                self.next()
                idx = self.parse_expr()
                self.expect("]")
                e = ("index", e, idx)
            elif t.val == "++":
                self.next()
                e = ("postinc", e, 1)
            elif t.val == "--":
                self.next()
                e = ("postinc", e, -1)
            elif t.val == "=":
                self.next()
                r = self.parse_expr()
                e = ("assign", e, r)
            elif t.val in ("+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>="):
                op = self.next().val[:-1]
                r = self.parse_expr()
                e = ("compound", op, e, r)
            else:
                return e

    def parse_call(self, name_e):
        self.expect("(")
        args = []
        if self.pk().val != ")":
            while True:
                args.append(self.parse_expr())
                if not self.accept(","):
                    break
        self.expect(")")
        return ("call", name_e[1], args)

    def parse_mall(self, name):
        """mall(i8, n) — первый аргумент это тип-литерал, не выражение."""
        self.expect("(")
        ty = self.next().val  # i8 и т.п.
        args = []
        while self.accept(","):
            args.append(self.parse_expr())
        self.expect(")")
        return ("mall", ty, args)

    def parse_primary(self):
        t = self.next()
        if t.kind == "int":
            # литерал: i32, если влезает, иначе i64 (03_expr.lang:3315)
            ty = "i32" if -(2**31) <= t.val <= 2**31 - 1 else "i64"
            return ("lit", t.val, ty)
        if t.kind == "double":
            return ("dlit", t.val)
        if t.kind == "str":
            return ("slit", t.val)
        if t.val == "(":
            # C-приведение: (i64)(expr) — тип смотрим на pk(0), закрывающая на pk(1)
            save = self.i
            if self.pk().kind == "id" and self.pk().val in TYPES and self.pk(1).val == ")":
                ty = self.next().val
                self.expect(")")
                if self.pk().val == "(":
                    self.expect("(")
                    e = self.parse_expr()
                    self.expect(")")
                    return ("cast", ty, e)
                self.i = save
            e = self.parse_expr()
            self.expect(")")
            return e
        if t.kind == "id":
            # приведение типа: i64(expr), double(expr), dyn i64[](expr)
            if t.val in TYPES or t.val == "dyn":
                save = self.i
                try:
                    ty = self.parse_type()
                    if self.pk().val == "(":
                        self.expect("(")
                        e = self.parse_expr()
                        self.expect(")")
                        return ("cast", ty, e)
                except SyntaxError:
                    pass
                self.i = save
            if self.pk().val == "(":
                # mall(i8, n): первый аргумент — тип, не выражение
                if t.val == "mall":
                    return self.parse_mall(t.val)
                return self.parse_call(("name", t.val))
            return ("name", t.val)
        if t.val == "[":
            # литерал массива: [a, b, c] — тип элемента выводится по первому
            elems = []
            if self.pk().val != "]":
                while True:
                    elems.append(self.parse_expr())
                    if not self.accept(","):
                        break
            self.expect("]")
            return ("arrlit", elems)
        if t.val == "(":
            # C-приведение: (i64)(expr) — t уже съеден, тип смотрим на pk(0)
            save = self.i
            if self.pk().kind == "id" and self.pk().val in TYPES and self.pk(1).val == ")":
                ty = self.next().val
                self.expect(")")
                if self.pk().val == "(":
                    self.expect("(")
                    e = self.parse_expr()
                    self.expect(")")
                    return ("cast", ty, e)
                self.i = save
            e = self.parse_expr()
            self.expect(")")
            return e
        raise SyntaxError(f"неожиданный токен {t.val!r} @ {t.pos}")


# ----------------------------- значения -----------------------------

class VArr:
    """Динамический массив Vira: элементы + тип элемента."""
    __slots__ = ("el", "a")

    def __init__(self, el, a=None):
        self.el = el
        self.a = list(a) if a else []


class VStr:
    """Строка Vira: изменяемый буфер знаковых байтов (i8), NUL-терминированная.
    Логическая длина — до первого нулевого байта (strlen-семантика драйвера):
    mall(n) даёт буфер из n нулей, len() == 0, а не n."""
    __slots__ = ("b",)

    def __init__(self, b=b""):
        self.b = bytearray(b)

    def strlen(self):
        z = self.b.find(0)
        return len(self.b) if z < 0 else z

    def sbyte(self, i):
        v = self.b[i]
        return v - 256 if v >= 128 else v

    def set_byte(self, i, v):
        self.b[i] = v & 0xFF

    def decode(self):
        return bytes(self.b[:self.strlen()]).decode("utf-8", errors="replace")

    def content(self):
        return bytes(self.b[:self.strlen()])


def S64(v):
    """Заворачивание в знаковый i64 — компилятор эмитит add/sub/mul i64 без
    nsw (03_expr.lang:230-241), поэтому каждая арифметическая операция
    заворачивает результат в 64 бита, как и сдвиг влево (shl i64)."""
    v = int(v) & 0xFFFFFFFFFFFFFFFF
    return v - (1 << 64) if v >= (1 << 63) else v


def wrap(v, ty):
    """Заворачивание значения в declared width (присваивание/передача/возврат)."""
    if ty in INT_TYPES:
        bits = INT_TYPES[ty]
        if bits == 1:
            return 1 if (isinstance(v, int) and v) else 0
        m = 1 << bits
        x = int(v) & (m - 1)
        return x - m if x >= (m >> 1) else x
    if ty == "double":
        return float(v)
    if ty == "str":
        return v if isinstance(v, VStr) else VStr(str(v).encode("utf-8", errors="surrogateescape"))
    if ty.startswith("dyn"):
        el = ty[4:-2]
        if isinstance(v, list):  # литерал массива -> VArr объявленного типа
            return VArr(el, [wrap(x, el) for x in v])
        if isinstance(v, VArr):
            return v  # ССЫЛОЧНАЯ семантика: rng-боксы и выходные массивы мутируются
        # dyn — тегированное объединение: скаляр в dyn-параметре легален
        return v
    return v


def type_of_val(v):
    if isinstance(v, VStr):
        return "str"
    if isinstance(v, VArr):
        return f"dyn {v.el}[]"
    if isinstance(v, bool):
        return "i1"
    if isinstance(v, int):
        return "i64"
    return "double"


def is_str_ty(ty):
    return ty == "str" or ty.endswith("i8*")


# ----------------------------- интерпретатор -----------------------------

class Interp:
    def __init__(self, fns):
        self.fns = fns  # name -> {ret, params, body}
        self.call_depth = 0
        self.max_depth = 20000

    # ---- вызов функции ----
    def call(self, name, args):
        f = self.fns.get(name)
        if f is None:
            b = BUILTINS.get(name)
            if b is None:
                raise ViraError(f"undefined function {name}")
            return b(self, args)
        if len(args) != len(f["params"]):
            raise ViraError(f"arity mismatch {name}")
        env = {}
        for (pt, pn), av in zip(f["params"], args):
            env[pn] = wrap(av, pt)
        self.call_depth += 1
        if self.call_depth > self.max_depth:
            self.call_depth -= 1
            raise ViraError("StackOverflow")
        try:
            r = self.exec_block(f["body"], Scope(env))
        finally:
            self.call_depth -= 1
        return wrap(r, f["ret"]) if r is not None else self._zero(f["ret"])

    def _zero(self, ty):
        if ty in INT_TYPES:
            return 0
        if ty == "double":
            return 0.0
        if ty == "str":
            return VStr()
        if ty.startswith("dyn"):
            el = ty[4:-2]
            return VArr(el)
        return None

    # ---- исполнение ----
    def exec_block(self, stmts, sc):
        for st in stmts:
            r = self.exec_stmt(st, sc)
            if r is not None:
                return r
        return None

    def exec_stmt(self, st, sc):
        op = st[0]
        if op == "expr":
            self.eval(st[1], sc)
            return None
        if op == "decl":
            for _, ty, name, init in st[2:] if False else []:
                pass
            return None
        if op == "seq":
            for d in st[1]:
                _, ty, name, init = d
                v = self._zero(ty) if init is None else wrap(self.eval(init, sc), ty)
                sc.vars[name] = v
            return None
        if op == "if":
            for cond, body in st[1]:
                if truthy(self.eval(cond, sc)):
                    return self.exec_block(body, Scope(parent=sc))
            return self.exec_block(st[2], Scope(parent=sc)) if st[2] else None
        if op == "while":
            cond, body = st[1], st[2]
            while truthy(self.eval(cond, sc)):
                r = self.exec_block(body, Scope(parent=sc))
                if r is not None:
                    if r == "__break__":
                        return None
                    return r
            return None
        if op == "return":
            v = self.eval(st[1], sc) if st[1] is not None else None
            return ("ret", v) if False else v
        if op == "break":
            return "__break__"
        if op == "nop":
            return None
        raise ViraError(f"unknown stmt {op}")

    # ---- выражения ----
    def eval(self, e, sc):
        k = e[0]
        if k == "lit":
            return e[1]
        if k == "dlit":
            return e[1]
        if k == "slit":
            return VStr(e[1])
        if k == "arrlit":
            return [self.eval(x, sc) for x in e[1]]
        if k == "name":
            try:
                return sc.lookup(e[1])
            except KeyError:
                raise ViraError(f"undefined variable {e[1]}")
        if k == "or":
            return 1 if (truthy(self.eval(e[1], sc)) or truthy(self.eval(e[2], sc))) else 0
        if k == "and":
            return 1 if (truthy(self.eval(e[1], sc)) and truthy(self.eval(e[2], sc))) else 0
        if k == "not":
            return 0 if truthy(self.eval(e[1], sc)) else 1
        if k == "neg":
            v = self.eval(e[1], sc)
            return -v if isinstance(v, int) else -v
        if k == "bnot":
            return wrap(~self.eval(e[1], sc), "i64")
        if k == "cast":
            return self.cast(e[1], self.eval(e[2], sc))
        if k == "index":
            return self.index(e, sc)
        if k == "call":
            args = [self.eval(a, sc) for a in e[2]]
            return self.call(e[1], args)
        if k == "mall":
            n = self.eval(e[2][0], sc) if e[2] else 0
            return VStr(bytes(int(n)))  # нулевой байтовый буфер
        if k == "assign":
            return self.assign(e[1], self.eval(e[2], sc), sc)
        if k == "compound":
            cur = self.eval(e[2], sc)
            r = self.eval(e[3], sc)
            if e[1] in ("&", "|", "^"):
                v = self.bit_op(e[1], cur, r)
            elif e[1] in ("<<", ">>", ">>>"):
                v = self.shift_op(e[1], cur, r)
            else:
                v = self.binop_arith(e[1], cur, r)
            return self.assign(e[2], v, sc)
        if k == "postinc":
            lv = e[1]
            old = self.eval(lv, sc)
            self.assign(lv, old + e[2], sc)
            return old
        if k == "cmp":
            return self.cmp_op(e[1], self.eval(e[2], sc), self.eval(e[3], sc))
        if k == "arith":
            return self.binop_arith(e[1], self.eval(e[2], sc), self.eval(e[3], sc))
        if k == "bit":
            return self.bit_op(e[1], self.eval(e[2], sc), self.eval(e[3], sc))
        if k == "shift":
            return self.shift_op(e[1], self.eval(e[2], sc), self.eval(e[3], sc))
        if k == "pow":
            return self.eval(e[1], sc) ** self.eval(e[2], sc)
        raise ViraError(f"unknown expr {k}")

    def assign(self, lv, val, sc):
        if lv[0] == "name":
            # Vira: переменные живут на уровне функции — обновляем там, где
            # имя найдено (иначе i++ в теле цикла создаёт копию и цикл вечен)
            t = sc
            while t is not None:
                if lv[1] in t.vars:
                    t.vars[lv[1]] = val
                    return val
                t = t.parent
            sc.vars[lv[1]] = val
            return val
        if lv[0] == "index":
            cont = self.eval(lv[1], sc)
            idx = self.eval(lv[2], sc)
            if isinstance(cont, VStr):
                # запись в строку: проверка по ТЕКУЩЕМУ strlen (emit_rt_check_idx_str):
                # записанный NUL обрезает strlen, дальнейшие записи за ним — OOB
                if idx < 0 or idx > cont.strlen():
                    raise idx_oob()
                if idx == len(cont.b):
                    cont.b.append(0)
                cont.set_byte(idx, int(val))
                return val
            if isinstance(cont, VArr):
                if idx < 0 or idx >= len(cont.a):
                    raise idx_oob()
                cont.a[idx] = wrap(val, cont.el)
                return val
            raise ViraError("bad index assign")
        if lv[0] == "cast":
            # присваивание через приведение — не встречается в прелюдии
            raise ViraError("cast assign unsupported")
        raise ViraError(f"bad lvalue {lv[0]}")

    def index(self, e, sc):
        cont = self.eval(e[1], sc)
        idx = self.eval(e[2], sc)
        if isinstance(cont, VStr):
            # s[i] легален при i == strlen (чтение терминатора, 0);
            # байт ЗНАКОВЫЙ (i8): 0xD0 читается как -48
            if idx < 0 or idx > cont.strlen():
                raise idx_oob()
            if idx == cont.strlen():
                return 0
            return cont.sbyte(idx)
        if isinstance(cont, VArr):
            if idx < 0 or idx >= len(cont.a):
                raise idx_oob()
            return cont.a[idx]
        raise ViraError("index on non-array")

    def cast(self, ty, v):
        if ty in INT_TYPES:
            if isinstance(v, float):
                if v != v:  # NaN
                    return 0
                v = int(v)  # к нулю
            return wrap(int(v), ty)
        if ty == "double":
            return float(v)
        if ty == "str":
            return v if isinstance(v, VStr) else VStr()
        if ty.startswith("dyn"):
            return v
        return v

    # ---- операторы ----
    def cmp_op(self, op, a, b):
        # строки: байтовое сравнение
        if isinstance(a, VStr) or isinstance(b, VStr):
            av, bv = a.decode() if isinstance(a, VStr) else a, b.decode() if isinstance(b, VStr) else b
            c = (av > bv) - (av < bv)
            return {"==": c == 0, "!=": c != 0, "<": c < 0,
                    "<=": c <= 0, ">": c > 0, ">=": c >= 0}[op] and 1 or 0
        # double: упорядоченные сравнения — NaN даёт false для всех операций,
        # включая != (проверено исполнением: z/z != z/z -> 0)
        if isinstance(a, float) or isinstance(b, float):
            fa, fb = float(a), float(b)
            if fa != fa or fb != fb:  # NaN участвует — всё false
                return 0
            r = {"==": fa == fb, "!=": fa != fb, "<": fa < fb,
                 "<=": fa <= fb, ">": fa > fb, ">=": fa >= fb}[op]
            return 1 if r else 0
        r = {"==": a == b, "!=": a != b, "<": a < b,
             "<=": a <= b, ">": a > b, ">=": a >= b}[op]
        return 1 if r else 0

    def binop_arith(self, op, a, b):
        if op == "+" and isinstance(a, VStr) and isinstance(b, VStr):
            return VStr(a.content() + b.content())
        if isinstance(a, VArr) or isinstance(b, VArr):
            raise ViraError("array arithmetic unsupported")
        if isinstance(a, float) or isinstance(b, float):
            fa, fb = float(a), float(b)
            if op == "+":
                return fa + fb
            if op == "-":
                return fa - fb
            if op == "*":
                return fa * fb
            if op == "/":
                return fdiv(fa, fb)
            if op == "%":
                return fmod(fa, fb)
        # целочисленные: +,-,* — заворачивание в i64 на КАЖДОЙ операции
        # (компилятор эмитит add/sub/mul i64 без nsw — 03_expr.lang:230-241);
        # /,% — C-стиль
        a, b = int(a), int(b)
        if op == "+":
            return S64(a + b)
        if op == "-":
            return S64(a - b)
        if op == "*":
            return S64(a * b)
        if op == "/":
            if b == 0:
                raise div_zero()
            if a == -(2**63) and b == -1:
                raise arith_ovf()
            q = abs(a) // abs(b)
            return -q if (a < 0) != (b < 0) else q
        if op == "%":
            if b == 0:
                raise div_zero()
            r = abs(a) % abs(b)
            return -r if a < 0 else r
        raise ViraError(f"bad arith {op}")

    def bit_op(self, op, a, b):
        a, b = int(a), int(b)
        # LLVM or/and/xor i64 — 64-битные операции: операнды усекаются,
        # результат интерпретируется как знаковый (компилятор эмитит
        # именно их — 03_expr.lang:238-247). Python-побитовые на
        # бесконечной точности дают другой результат, когда левый
        # операнд сдвига отрицателен (rotate_left_bits_i64).
        if op == "&":
            return S64(a & b)
        if op == "|":
            return S64(a | b)
        if op == "^":
            return S64(a ^ b)
        raise ViraError(f"bad bit {op}")

    def shift_op(self, op, a, b):
        a, b = int(a), int(b)
        # Ширина сдвига в прелюдии — i64 (хэши/CRC/биты); статические проверки
        # константных сдвигов ловит компилятор (VA312), до рантайма они не доходят.
        # Сдвиг в i32-объявленных переменных интерпретатором не отслеживается
        # (значения без типов) — учитывается как ограничение в отчёте.
        if b < 0 or b >= 64:
            raise shift_oob()
        if op == "<<":
            return S64(a << b)
        if op == ">>":
            return a >> b  # арифметический (Python)
        if op == ">>>":
            return S64((a & ((1 << 64) - 1)) >> b)  # логический
        raise ViraError(f"bad shift {op}")


class Scope:
    """Лексическая область видимости с родителем (блоки видят внешние vars)."""

    __slots__ = ("vars", "parent")

    def __init__(self, vars=None, parent=None):
        self.vars = vars if vars is not None else {}
        self.parent = parent

    def lookup(self, name):
        sc = self
        while sc is not None:
            if name in sc.vars:
                return sc.vars[name]
            sc = sc.parent
        raise KeyError(name)


def truthy(v):
    if isinstance(v, VStr):
        return len(v.b) > 0
    if isinstance(v, VArr):
        return len(v.a) > 0
    return bool(v)


def fdiv(a, b):
    """IEEE-754 деление (Python бросает ZeroDivisionError — не то)."""
    if b == 0:
        if a == 0 or a != a:
            return float("nan")
        return float("inf") if (a > 0) == (str(b)[0] != "-") else float("-inf")
    return a / b


def fmod(a, b):
    import math
    if b == 0 or a != a or b != b:
        return float("nan")
    return math.fmod(a, b)


# ----------------------------- встроенные -----------------------------

def _bi_len(ip, args):
    (v,) = args
    if isinstance(v, VStr):
        return v.strlen()
    if isinstance(v, VArr):
        return len(v.a)
    raise ViraError("len on non-array")


def _bi_push(ip, args):
    arr, v = args
    arr.a.append(wrap(v, arr.el))
    return 0


def _bi_pop(ip, args):
    (arr,) = args
    if not arr.a:
        raise pop_empty()
    return arr.a.pop()


def _bi_sort(ip, args):
    (arr,) = args
    if arr.el == "str":
        arr.a.sort(key=lambda s: bytes(s.b))
    else:
        arr.a.sort()
    return 0


def _bi_chr(ip, args):
    (c,) = args
    c = int(c)
    if c < 128:  # включая отрицательные: один байт c & 0xFF
        return VStr(bytes([c & 0xFF]))
    if c < 2048:
        return VStr(bytes([0xC0 | (c >> 6), 0x80 | (c & 63)]))
    if c < 65536:
        return VStr(bytes([0xE0 | (c >> 12), 0x80 | ((c >> 6) & 63), 0x80 | (c & 63)]))
    return VStr(bytes([0xF0 | (c >> 18), 0x80 | ((c >> 12) & 63),
                       0x80 | ((c >> 6) & 63), 0x80 | (c & 63)]))


def _bi_ord(ip, args):
    (s,) = args
    b = s.content()
    if not b:
        return 0
    b0 = b[0]
    if b0 < 128:
        return b0
    if b0 & 0xE0 == 0xC0:
        return ((b0 & 0x1F) << 6) | (b[1] & 63) if len(b) > 1 else ((b0 & 0x1F) << 6)
    if b0 & 0xF0 == 0xE0:
        c = (b0 & 0x0F) << 12
        c |= (b[1] & 63) << 6 if len(b) > 1 else 0
        c |= (b[2] & 63) if len(b) > 2 else 0
        return c
    c = (b0 & 0x07) << 18
    c |= (b[1] & 63) << 12 if len(b) > 1 else 0
    c |= (b[2] & 63) << 6 if len(b) > 2 else 0
    c |= (b[3] & 63) if len(b) > 3 else 0
    return c


def _bi_abs(ip, args):
    (v,) = args
    return abs(v)


def _bi_min(ip, args):
    a, b = args
    return min(a, b)


def _bi_max(ip, args):
    a, b = args
    return max(a, b)


def _bi_gcd(ip, args):
    import math
    a, b = args
    return math.gcd(abs(int(a)), abs(int(b)))


def _bi_isqrt(ip, args):
    (v,) = args
    v = int(v)
    if v < 0:
        raise ViraError("isqrt of negative")
    import math
    return math.isqrt(v)


def _bi_ipow(ip, args):
    b, e = args
    b, e = int(b), int(e)
    if e < 0:
        return 0
    r = 1
    for _ in range(e):
        r *= b
    return r


def _bi_pmod(ip, args):
    a, b = args
    a, b = int(a), int(b)
    if b == 0:
        raise div_zero()
    return a % b


def _bi_popcount(ip, args):
    (v,) = args
    return bin(int(v) & ((1 << 64) - 1)).count("1")


def _bi_sqrt(ip, args):
    import math
    (v,) = args
    v = float(v)
    if v < 0:
        return float("nan")
    return math.sqrt(v)


def _bi_floor(ip, args):
    import math
    (v,) = args
    v = float(v)
    if v != v or v in (float("inf"), float("-inf")):
        return v
    return float(math.floor(v))


def _bi_exp(ip, args):
    import math
    (v,) = args
    try:
        return math.exp(float(v))
    except OverflowError:
        return float("inf")


def _bi_log(ip, args):
    import math
    (v,) = args
    v = float(v)
    if v < 0:
        return float("nan")
    if v == 0:
        return float("-inf")
    return math.log(v)


def _bi_fabs(ip, args):
    (v,) = args
    return abs(float(v))


def _bi_clampf(ip, args):
    v, lo, hi = args
    v, lo, hi = float(v), float(lo), float(hi)
    if v != v:
        return v
    return max(lo, min(hi, v))


def _bi_str_find(ip, args):
    s, sub = args
    bb, sb = s.content(), sub.content()
    if not sb:
        return 0
    n, m = len(bb), len(sb)
    for i in range(n - m + 1):
        if bb[i:i + m] == sb:
            return i
    return -1


def _bi_str_from_i64(ip, args):
    (v,) = args
    return VStr(str(int(v)).encode())


def _bi_str_to_i(ip, args):
    (s,) = args
    t = s.b.decode().strip(" \t\r\n")
    body = t[1:] if t[:1] == "-" else t
    if not body or not body.isdigit() or not body.isascii():
        raise invalid_int()
    v = int(t)
    if not (-(2**31) <= v <= 2**31 - 1):
        raise invalid_int()
    return v


def _bi_str_to_lower(ip, args):
    (s,) = args
    out = bytearray()
    for byte in s.b:
        out.append(byte + 32 if 65 <= byte <= 90 else byte)
    return VStr(bytes(out))


def _bi_str_trim(ip, args):
    (s,) = args
    b = s.content()
    return VStr(b.strip(b" \t\r\n"))


def _bi_str_join(ip, args):
    arr, sep = args
    out = bytearray()
    for i, item in enumerate(arr.a):
        if i:
            out += sep.content()
        out += item.content()
    return VStr(bytes(out))


def _bi_str_split(ip, args):
    s, sep = args
    out = VArr("str")
    bb = s.content()
    sb = sep.content()
    if not sb:
        out.a.append(VStr(bb))
        return out
    parts = bb.split(sb)
    for p in parts:
        out.a.append(VStr(p))
    return out


def _bi_strarr_contains(ip, args):
    arr, v = args
    vb = v.content()
    for item in arr.a:
        if item.content() == vb:
            return 1
    return 0


def _bi_str_hex(ip, args):
    (v,) = args
    return VStr(f"{int(v) & ((1 << 64) - 1):x}".encode())


def _bi_mall(ip, args):
    # mall(i8, n) — нулевой байтовый буфер (строка-приёмник)
    _ty, n = args
    return VStr(bytes(int(n)))


BUILTINS = {
    "len": _bi_len, "push": _bi_push, "pop": _bi_pop, "sort": _bi_sort,
    "chr": _bi_chr, "ord": _bi_ord, "abs": _bi_abs, "min": _bi_min,
    "max": _bi_max, "gcd": _bi_gcd, "isqrt": _bi_isqrt, "ipow": _bi_ipow,
    "pmod": _bi_pmod, "popcount": _bi_popcount, "sqrt": _bi_sqrt,
    "floor": _bi_floor, "exp": _bi_exp, "log": _bi_log, "fabs": _bi_fabs,
    "clampf": _bi_clampf, "str_find": _bi_str_find,
    "str_from_i64": _bi_str_from_i64, "str_to_i": _bi_str_to_i,
    "str_to_lower": _bi_str_to_lower, "str_trim": _bi_str_trim,
    "str_join": _bi_str_join, "str_split": _bi_str_split,
    "strarr_contains": _bi_strarr_contains, "str_hex": _bi_str_hex,
    "mall": _bi_mall,
}


# ----------------------------- API -----------------------------

def load_prelude(root=".", libs=None):
    """Парсит runtime/prelude/*.lang (все или список)."""
    import os
    pre = os.path.join(root, "runtime", "prelude")
    man = open(os.path.join(pre, "manifest.txt")).read().split()
    if libs:
        man = [m for m in man if m[:-5] in libs]
    fns = {}
    for lf in man:
        src = open(os.path.join(pre, lf), encoding="utf-8").read()
        fns.update(Parser(lex(src)).parse_functions())
    return Interp(fns)


def call_value(ip, name, args):
    """Вызов с Vira-значениями аргументами (уже wrap по типам параметров)."""
    return ip.call(name, args)


if __name__ == "__main__":
    ip = load_prelude(".")
    # быстрые самопроверки по снятым исполнением значениям
    print("str_rfind:", call_value(ip, "str_rfind", [VStr(b"hello world"), VStr(b"o")]))  # 7
    print("str_count_occ:", call_value(ip, "str_count_occ", [VStr(b"aaa"), VStr(b"aa")]))  # 1
    print("f_is_nan(z/z):", call_value(ip, "f_is_nan", [float("nan")]))  # 1 (интерпретатор знает про NaN)
    print("i64arr_sum:", call_value(ip, "i64arr_sum", [VArr("i64", [1, 2, 3])]))  # 6
    print("isqrt:", call_value(ip, "isqrt_i64", [17]))  # 4
