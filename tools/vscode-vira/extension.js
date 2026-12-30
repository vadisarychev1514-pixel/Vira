// Vira Book Runner + Vira Notebook controller.
//
// Two native surfaces, both driven by the real self-hosted compiler
// binary (`./lang`) — no Python, no Jupyter kernel process, no ZMQ:
//
// 1. Markdown book: clicking "Run Vira block N" above a ```lang fence
//    compiles that block with `./lang book` and shows the output in
//    the "Vira" output channel.
// 2. Notebooks (.ipynb): a NotebookController bound to VSCode's
//    built-in `jupyter-notebook` type. Pick "Vira" in the notebook
//    kernel picker (Select Kernel), then Run Cell / Run All execute
//    each cell by compiling it with `./lang build` in a temp dir and
//    running the resulting binary. Outputs land in the cell as
//    stdout/stderr stream items, so they save back into the .ipynb.
//
// Development use:
//   code --extensionDevelopmentPath=tools/vscode-vira <file.md|file.ipynb>
// (or symlink this folder into ~/.vscode/extensions/vira.vira-book).
// Also registers the `langconc` language (grammar, snippets,
// completion, hover, diagnostics) merged from the former
// standalone lang-conc extension (editor/ removed).
const vscode = require("vscode");
const { spawn } = require("child_process");
const cp = require("child_process");
const fs = require("fs");
const os = require("os");
const path = require("path");

let channel;
let activeChild = null;
let execOrder = 0;
const NB_LANGS = ["vira", "langconc"];
const MAX_CAPTURE = 64 * 1024 * 1024;

function isFile(p) {
  try {
    return !!p && fs.statSync(p).isFile();
  } catch (e) {
    return false;
  }
}

// Locate the Vira compiler: explicit vira.langPath setting first, then
// walk up from the document/notebook path looking for ./lang (or
// ./langc), then workspace folders. Returns null when not found.
function findLang(startPath) {
  const configured = vscode.workspace.getConfiguration("vira").get("langPath", "");
  if (configured) return configured;
  const cands = new Set();
  const starts = [];
  if (startPath) starts.push(path.resolve(startPath));
  for (const folder of vscode.workspace.workspaceFolders || []) {
    starts.push(folder.uri.fsPath);
  }
  for (const start of starts) {
    let dir = isFile(start) ? path.dirname(start) : start;
    for (;;) {
      cands.add(path.join(dir, "lang"));
      cands.add(path.join(dir, "langc"));
      const parent = path.dirname(dir);
      if (parent === dir) break;
      dir = parent;
    }
  }
  const home = process.env.HOME || "";
  cands.add("/home/vadim/Документы/LANG/lang");
  cands.add("/home/vadim/Документы/LANG/langc");
  cands.add("/home/vadim/Документы/CT/ct");
  if (home) {
    cands.add(path.join(home, ".local", "bin", "vira"));
    cands.add(path.join(home, ".local", "bin", "lang"));
  }
  let best = null;
  let bestTs = -1;
  for (const p of cands) {
    if (!isFile(p)) continue;
    try {
      const ts = fs.statSync(p).mtimeMs;
      if (ts > bestTs) {
        bestTs = ts;
        best = p;
      }
    } catch (_) {}
  }
  return best;
}

// Run a process capturing stdout/stderr (stdin = /dev/null, so cells
// reading stdin get EOF, exactly like `./lang book`). Killing happens
// via the notebook execution token (or the interrupt handler).
function runProcess(file, args, cwd, cancelToken) {
  return new Promise((resolve) => {
    let child;
    try {
      child = spawn(file, args, { cwd, stdio: ["ignore", "pipe", "pipe"] });
    } catch (e) {
      resolve({ rc: -1, out: "", err: String((e && e.message) || e), signal: null });
      return;
    }
    activeChild = child;
    let out = "";
    let err = "";
    let settled = false;
    const done = (res) => {
      if (settled) return;
      settled = true;
      if (activeChild === child) activeChild = null;
      if (disp && disp.dispose) {
        try { disp.dispose(); } catch (e) { /* ignore */ }
      }
      resolve(res);
    };
    let disp = null;
    if (cancelToken) {
      if (cancelToken.isCancellationRequested) {
        try { child.kill(); } catch (e) { /* ignore */ }
      }
      disp = cancelToken.onCancellationRequested(() => {
        try { child.kill(); } catch (e) { /* ignore */ }
      });
    }
    child.stdout.on("data", (d) => {
      if (out.length < MAX_CAPTURE) out += d.toString();
    });
    child.stderr.on("data", (d) => {
      if (err.length < MAX_CAPTURE) err += d.toString();
    });
    child.on("error", (e) => {
      err += String((e && e.message) || e) + "\n";
      done({ rc: -1, out, err, signal: null });
    });
    child.on("close", (code, signal) => {
      done({ rc: typeof code === "number" ? code : -1, out, err, signal: signal || null });
    });
  });
}

async function runBook(extraArgs) {
  const editor = vscode.window.activeTextEditor;
  if (!editor) return;
  const doc = editor.document;
  await doc.save();
  const cwd = path.dirname(doc.uri.fsPath);
  const args = ["book", doc.uri.fsPath, ...extraArgs];
  const lang = findLang(doc.uri.fsPath);
  channel.show(true);
  channel.appendLine("$ vira " + args.join(" "));
  let res;
  if (!lang) {
    res = { rc: -1, out: "", err: "Vira compiler `./lang` not found (set vira.langPath)." };
  } else {
    res = await runProcess(lang, args, cwd, null);
  }
  if (res.out) channel.append(res.out.endsWith("\n") ? res.out : res.out + "\n");
  if (res.err) channel.append(res.err.endsWith("\n") ? res.err : res.err + "\n");
  channel.appendLine(res.rc === 0 ? "[vira] OK" : "[vira] FAILED rc=" + res.rc);
  if (extraArgs.includes("--write")) await vscode.workspace.openTextDocument(doc.uri).then((d) => d.save());
}

class ViraCodeLensProvider {
  provideCodeLenses(doc) {
    const lenses = [];
    let block = 0;
    for (let i = 0; i < doc.lineCount; i++) {
      const t = doc.lineAt(i).text.trim();
      if (t === "```lang" || t === "```vira") {
        block++;
        const range = new vscode.Range(i, 0, i, 0);
        lenses.push(new vscode.CodeLens(range, {
          title: "▶ Run Vira block " + block,
          command: "vira.runBlock",
          arguments: [{ line: i + 1, block: block }],
        }));
      }
    }
    return lenses;
  }
}

// --- Notebook controller (native, no Jupyter kernel) ---

function isViraNotebook(nb) {
  try {
    const md = (nb && nb.metadata) || {};
    const li = md.language_info && String(md.language_info.name || "").toLowerCase();
    const ks = md.kernelspec && String(md.kernelspec.name || "").toLowerCase();
    return li === "vira" || ks === "vira";
  } catch (e) {
    return false;
  }
}

function applyAffinity(controller, nb) {
  if (!isViraNotebook(nb)) return;
  if (vscode.NotebookControllerAffinity && controller.updateNotebookAffinity) {
    controller.updateNotebookAffinity(nb, vscode.NotebookControllerAffinity.Preferred);
  }
}

async function executeCell(cell, notebook, controller) {
  const execution = controller.createNotebookCellExecution(cell);
  execution.executionOrder = ++execOrder;
  execution.start(Date.now());
  await execution.clearOutput();

  const fail = async (msg, errObj) => {
    const items = [];
    if (errObj && vscode.NotebookCellOutputItem.error) {
      items.push(vscode.NotebookCellOutputItem.error(errObj));
    }
    if (msg) items.push(vscode.NotebookCellOutputItem.text(String(msg), "text/plain"));
    if (items.length === 0) items.push(vscode.NotebookCellOutputItem.text("failed", "text/plain"));
    await execution.replaceOutput(new vscode.NotebookCellOutput(items));
    execution.end(false, Date.now());
  };

  const langId = String((cell.document && cell.document.languageId) || "").toLowerCase();
  if (NB_LANGS.indexOf(langId) < 0) {
    await fail(
      "Vira notebook controller only runs vira/langconc cells (this cell: " + (langId || "unknown") + ").",
      new Error("unsupported cell language: " + (langId || "unknown"))
    );
    return;
  }

  const nbPath = notebook.uri.scheme === "file" ? notebook.uri.fsPath : null;
  const cwd = nbPath ? path.dirname(nbPath) : process.cwd();
  const lang = findLang(nbPath || cwd);
  if (!lang) {
    await fail(
      "Vira compiler `./lang` not found. Run from the Vira repository or set vira.langPath in settings.",
      new Error("Vira compiler `./lang` not found")
    );
    return;
  }

  let tmp = null;
  try {
    tmp = fs.mkdtempSync(path.join(os.tmpdir(), "vira-nb-"));
    const src = path.join(tmp, "cell.lang");
    const bin = path.join(tmp, "cell.bin");
    const code = cell.document.getText();
    fs.writeFileSync(src, code.endsWith("\n") ? code : code + "\n", "utf8");

    const b = await runProcess(lang, ["build", src, "-o", bin], cwd, execution.token);
    if (execution.token.isCancellationRequested) {
      await execution.replaceOutput(new vscode.NotebookCellOutput([
        vscode.NotebookCellOutputItem.text("cancelled", "text/plain"),
      ]));
      execution.end(undefined, Date.now());
      return;
    }
    if (b.rc !== 0) {
      await fail(
        ("$ " + lang + " build " + src + " -o " + bin + "\n" + b.out + b.err).trim() ||
          ("build failed rc=" + b.rc),
        new Error("Vira build failed (rc=" + b.rc + ")")
      );
      return;
    }

    const r = await runProcess(bin, [], cwd, execution.token);
    if (execution.token.isCancellationRequested) {
      const outs = [];
      if (r.out) outs.push(new vscode.NotebookCellOutput([vscode.NotebookCellOutputItem.stdout(r.out)]));
      if (r.err) outs.push(new vscode.NotebookCellOutput([vscode.NotebookCellOutputItem.stderr(r.err)]));
      outs.push(new vscode.NotebookCellOutput([vscode.NotebookCellOutputItem.text("cancelled", "text/plain")]));
      await execution.replaceOutput(outs);
      execution.end(undefined, Date.now());
      return;
    }
    const outputs = [];
    if (r.out) outputs.push(new vscode.NotebookCellOutput([vscode.NotebookCellOutputItem.stdout(r.out)]));
    if (r.err) outputs.push(new vscode.NotebookCellOutput([vscode.NotebookCellOutputItem.stderr(r.err)]));
    if (outputs.length > 0) await execution.replaceOutput(outputs);
    if (r.rc !== 0) {
      if (!r.err) {
        await execution.appendOutput(new vscode.NotebookCellOutput([
          vscode.NotebookCellOutputItem.stderr("program exited with rc=" + r.rc + "\n"),
        ]));
      }
      execution.end(false, Date.now());
      return;
    }
    execution.end(true, Date.now());
  } catch (e) {
    await fail(String((e && e.message) || e), e instanceof Error ? e : new Error(String(e)));
  } finally {
    if (tmp) {
      try { fs.rmSync(tmp, { recursive: true, force: true }); } catch (e) { /* ignore */ }
    }
  }
}

async function executeCells(cells, notebook, controller) {
  for (const cell of cells) {
    if (cell.kind !== vscode.NotebookCellKind.Code) continue;
    await executeCell(cell, notebook, controller);
  }
}

// --- langconc language support (merged from standalone lang-conc ext) ---
const KEYWORDS = [
  ['if', 'Условие if (cond) { ... }'],
  ['elif', 'Дополнительная ветка elif (cond) { ... }'],
  ['else', 'Ветка иначе else { ... }'],
  ['also', 'Независимая ветка also if (cond) { ... }'],
  ['switch', 'Выбор по значению switch (x) { case ...: b; }'],
  ['cswitch', 'Многоветочный выбор cswitch (x) { case ...: }'],
  ['match', 'Pattern matching выражение match (x) { ... }'],
  ['case', 'Ветка выбора case val:'],
  ['b', 'Выход из ветки case в switch'],
  ['while', 'Цикл while (cond) { ... }'],
  ['do', 'Цикл с постусловием do { ... } while (cond)'],
  ['for', 'Цикл for x in arr или for i in (init; cond; step)'],
  ['in', 'Разделитель foreach (for x in arr) или readonly ref-параметр (in T x)'],
  ['out', 'Выходной параметр функции (out T x)'],
  ['ref', 'Передача/возврат по ссылке (ref T x)'],
  ['params', 'Переменное число аргументов (params T[] args)'],
  ['break', 'Досрочный выход из цикла / switch'],
  ['cont', 'Переход к следующей итерации цикла'],
  ['wait', 'Пауза / ожидание: wait; или wait(ms);'],
  ['return', 'Возврат значения из функции'],
  ['yield', 'Возврат очередного элемента генератора (yield val)'],
  ['async', 'Асинхронная функция (pthread)'],
  ['await', 'Ожидание результата async-функции'],
  ['try', 'Блок перехвата исключений try { ... } catch (...) { ... }'],
  ['catch', 'Обработчик исключений catch (T e) { ... }'],
  ['throw', 'Выброс исключения throw expr'],
  ['struct', 'Автоупакованная структура struct Name { ... }'],
  ['raw', 'Структура с фиксированным C-ABI порядком полей: raw struct'],
  ['class', 'Класс с полями и методами class Name { ... }'],
  ['interface', 'Интерфейс interface IName { ... }'],
  ['implements', 'Реализация интерфейса class C implements IName'],
  ['abstract', 'Абстрактный класс или метод'],
  ['sealed', 'Запечатанный класс (запрет наследования)'],
  ['partial', 'Частичный класс partial class Name'],
  ['record', 'Запись (immutable/value-like) record Point(i32 X, i32 Y)'],
  ['with', 'Копирование записи с изменением полей p with { X = 1 }'],
  ['get', 'Геттер свойства { get; init; }'],
  ['init', 'Init-only сеттер свойства { get; init; }'],
  ['set', 'Сеттер свойства'],
  ['enum', 'Перечисление enum Color { Red, Green }'],
  ['union', 'Объединение union Val { i32 i; double d; }'],
  ['delegate', 'Делегат delegate R Name(args)'],
  ['event', 'Событие event void OnClick() (+= / -=)'],
  ['operator', 'Перегрузка оператора или пользовательский литерал'],
  ['implicit', 'Неявное приведение implicit operator T(S x)'],
  ['explicit', 'Явное приведение explicit operator T(S x)'],
  ['public', 'Публичный доступ к члену класса'],
  ['private', 'Приватный доступ к члену класса'],
  ['protected', 'Защищённый доступ (класс и наследники)'],
  ['static', 'Статический член класса / статический конструктор static C()'],
  ['readonly', 'Поле только для чтения (инициализация в конструкторе или static readonly)'],
  ['volatile', 'Запрет кэширования чтений/записей (load/store volatile)'],
  ['threadlocal', 'Локальная переменная потока (TLS)'],
  ['weak', 'Слабая ссылка weak T w = obj (w.target())'],
  ['lock', 'Синхронизация критической секции lock (obj) { ... }'],
  ['using', 'Блок автоматического вызова Dispose() (IDisposable)'],
  ['new', 'Создание объекта new C(...) или анонимного new { x = 1 }'],
  ['let', 'Деструктуризация кортежей let (a, b) = pair'],
  ['var', 'Автовывод типа переменной'],
  ['const', 'Константа времени компиляции / статическая константа'],
  ['global', 'Глобальная переменная'],
  ['stack', 'Строгое размещение на стеке (побег адреса запрещён)'],
  ['heap', 'Размещение в куче (управляется через mall/clear или scope)'],
  ['scope', 'RAII-автоочистка на выходе из блока {}'],
  ['fix', 'Массив фиксированного размера: fix i32[N]'],
  ['unsafe', 'Блок небезопасного кода (указатели, fixed, stackalloc)'],
  ['fixed', 'Фиксация адреса переменной/массива в unsafe-блоке'],
  ['stackalloc', 'Выделение массива на стеке stackalloc T[N]'],
  ['checked', 'Проверка переполнения арифметики'],
  ['unchecked', 'Отключение проверки переполнения арифметики'],
  ['this', 'Указатель на текущий экземпляр класса или : this(...)'],
  ['base', 'Вызов конструктора/метода базового класса : base(...)'],
  ['default', 'Значение типа по умолчанию'],
  ['null', 'Нулевой указатель / пустое значение T?'],
  ['true', 'Логическая истина'],
  ['false', 'Логическая ложь'],
  ['import', 'Импорт модуля: import "module.va";'],
  ['module', 'Пространство имён / модуль: module name { pub ... }'],
  ['pub', 'Экспорт члена модуля (по умолчанию приватно)'],
  ['defer', 'Выполнить при выходе из области видимости (LIFO)'],
  ['when', 'Охранное условие в match (i32 n when n > 0 => ...)'],
  ['Result', 'Результат Result<T, E> (Ok / Err)'],
  ['List', 'Обобщённый список List<T>'],
  ['Dict', 'Обобщённый словарь Dict<K, V>'],
  ['Ok', 'Успешное значение Result<T, E>'],
  ['Err', 'Значение ошибки Result<T, E>'],
  ['extern', 'Внешняя C-функция или блок: extern "C" i32 puts(str s);'],
  ['where', 'Ограничение на параметр типа: where T : IComparable'],
  ['and', 'Логическое И (алиас &&)'],
  ['or', 'Логическое ИЛИ (алиас ||)'],
  ['not', 'Логическое НЕ (алиас !)'],
  ['True', 'Истина (алиас true, bool)'],
  ['False', 'Ложь (алиас false, bool)'],
  ['None', 'Пустой указатель (алиас null)'],
  ['lazy', 'Ленивый импорт (по умолчанию все prelude/std-зеркала и так ленивые)']
];

const TYPES = [
  ['void', 'Пустой тип возврата функции'],
  ['bool', 'Логический тип (true/false, True/False)'],
  ['i1', '1-битное логическое значение (внутри LLVM)'],
  ['int', 'Универсальный авторазмерный int (%__Dyn: i8→i16→i24→i32→i48→i64→i96→bi; при int a = read() — строгий ввод целого)'],
  ['flt', 'Вещественный тип с автоподгонкой (f32 ≤7 цифр → f64 8–15 → dec >15)'],
  ['dec', 'Точная десятичная арифметика (%Dec*, произвольная точность, 0.1 + 0.2 == 0.3)'],
  ['f32', 'Вещественный 32-битный тип IEEE-754 (float)'],
  ['f64', 'Вещественный 64-битный тип IEEE-754 (double)'],
  ['d32', 'Точный десятичный тип (%Dec*, 0.1 + 0.2 == 0.3)'],
  ['d64', 'Точный десятичный тип (%Dec*, 0.1 + 0.2 == 0.3)'],
  ['d128', 'Точный десятичный тип (%Dec*, произвольная точность)'],
  ['u', 'Беззнаковое целое 64 бита (алиас u64)'],
  ['iint', 'Знаковое целое 64 бита (алиас isize)'],
  ['chr', 'Символьный тип (алиас char / i8)'],
  ['obj', 'C-ABI словарь/дескриптор (obj_new, .set, .get, .has, .free)'],
  ['var_float', 'Алиас flt (автоподгонка float → double → dec)'],
  ['i8', 'Знаковое целое 8 бит (1 байт)'],
  ['i16', 'Знаковое целое 16 бит (2 байта)'],
  ['i24', 'Знаковое целое 24 бита (честные 3 байта)'],
  ['i32', 'Знаковое целое 32 бита (4 байта)'],
  ['i48', 'Знаковое целое 48 бит (честные 6 байт)'],
  ['i64', 'Знаковое целое 64 бита (8 байт)'],
  ['i96', 'Знаковое целое 96 бит (честные 12 байт)'],
  ['i128', 'Знаковое целое 128 бит (16 байт)'],
  ['u8', 'Беззнаковое целое 8 бит (1 байт)'],
  ['u16', 'Беззнаковое целое 16 бит (2 байта)'],
  ['u24', 'Беззнаковое целое 24 бита (честные 3 байта)'],
  ['u32', 'Беззнаковое целое 32 бита (4 байта)'],
  ['u48', 'Беззнаковое целое 48 бит (честные 6 байт)'],
  ['u64', 'Беззнаковое целое 64 бита (8 байт)'],
  ['u96', 'Беззнаковое целое 96 бит (честные 12 байт)'],
  ['u128', 'Беззнаковое целое 128 бит (16 байт)'],
  ['usize', 'Беззнаковый размер указателя (64 бита)'],
  ['isize', 'Знаковый размер указателя (64 бита)'],
  ['bi', 'Большое целое произвольной точности (BigInt, %__Bi*)'],
  ['float', '32-битное число IEEE-754 (алиас f32)'],
  ['double', '64-битное число IEEE-754 (алиас f64)'],
  ['decimal', 'Точное десятичное число (%Dec*, 0.1 + 0.2 == 0.3)'],
  ['bdecimal', 'Точное десятичное число произвольной точности (%Dec*, алиас dec)'],
  ['char', 'Символ (i8)'],
  ['str', 'Строка (C-строка ptr)'],
  ['string', 'Строковый тип (эквивалент str)'],
  ['ptr', 'Нетипизированный указатель'],
  ['dyn', 'Динамический тегированный тип или массив dyn T[]'],
  ['list', 'Динамический список list<T> / list'],
  ['dict', 'Словарь dict<K, V>'],
  ['object', 'Универсальный тегированный тип (i32, str, f64, bool, bi)'],
  ['Thread', 'Поток ОС (pthread): Thread(fn), .start(), .join()'],
  ['HttpClient', 'HTTP/HTTPS клиент в стиле C#: new HttpClient(), .set_header(), .get(), .post()'],
  ['HttpResponse', 'HTTP-ответ: .status, .ok, .body, .headers'],
  ['TcpListener', 'TCP-сервер: new TcpListener(port), .start(), .accept(), .stop()'],
  ['TcpClient', 'TCP-клиент: new TcpClient(host, port), .send(), .recv(), .close()'],
  ['UdpClient', 'UDP-клиент/сервер: new UdpClient(port?), .send_to(ip, port, msg), .recv(), .close()'],
  ['var_type', 'Устаревший алиас int (вывод типа по инициализатору)'],
  ['var_int', 'Устаревший алиас int (целочисленный вывод)']
];

const BUILTINS = [
  ['print', 'print(${1:val})', 'Вывод значений в stdout. Опции: sep=" ", end="\\n", prec=N (-1 для %.17g), flush=true'],
  ['read', 'read(${1:"prompt"})', 'Ввод: a = read() / dyn a = read() — автотип (int→float→bool→str); int a = read(), f64 x = read(), str s = read() — строгий ввод (без int(read()))'],
  ['sum', 'sum(${1:arr})', 'Сумма элементов динамического массива (нативный цикл LLVM)'],
  ['any', 'any(${1:arr})', 'true если хотя бы один элемент массива ненулевой (short-circuit)'],
  ['all', 'all(${1:arr})', 'true если все элементы массива ненулевые (short-circuit)'],
  ['read_line', 'read_line()', 'Быстрое чтение строки целиком (getline, 200k строк / 0.01s)'],
  ['input', 'input()', 'Короткий алиас read_line() — читает строку целиком с пробелами'],
  ['panic', 'panic(${1:"msg"})', 'Пишет "panic: <msg>" в stderr и завершает процесс с кодом 1'],
  ['obj_new', 'obj_new()', 'Создаёт новый C-ABI словарь/объект obj'],
  ['trim', 'trim(${1:s})', 'Алиас str_trim(s) — обрезает пробелы по краям'],
  ['split', 'split(${1:s}, ${2:sep})', 'Алиас str_split(s, sep) — разбивает строку по разделителю'],
  ['join', 'join(${1:arr}, ${2:sep})', 'Алиас str_join(arr, sep) — склеивает массив строк'],
  ['find', 'find(${1:s}, ${2:sub})', 'Алиас str_find(s, sub) — индекс подстроки (-1 если нет)'],
  ['replace', 'replace(${1:s}, ${2:a}, ${3:b})', 'Алиас str_replace(s, a, b) — замена подстроки'],
  ['upper', 'upper(${1:s})', 'Алиас str_to_upper(s) — верхний регистр'],
  ['lower', 'lower(${1:s})', 'Алиас str_to_lower(s) — нижний регистр'],
  ['stoi', 'stoi(${1:s})', 'Алиас str_to_i(s) — строка → целое'],
  ['stof', 'stof(${1:s})', 'Алиас str_to_f(s) — строка → double'],
  ['itos', 'itos(${1:n})', 'Алиас str_from_i64(n) — целое → строка'],
  ['fread', 'fread(${1:path})', 'Алиас file_read(path) — чтение файла целиком'],
  ['fwrite', 'fwrite(${1:path}, ${2:text})', 'Алиас file_write(path, text) — запись файла'],
  ['mall', 'mall(${1:type}, ${2:count})', 'Выделить память в куче (malloc)'],
  ['reall', 'reall(${1:ptr}, ${2:bytes})', 'Перевыделить блок памяти (realloc)'],
  ['clear', 'clear(${1:ptr})', 'Освободить память в куче (free)'],
  ['len', 'len(${1:arr})', 'Длина массива dyn[]/fix[]/list или строки str'],
  ['push', 'push(${1:arr}, ${2:val})', 'Добавить элемент в динамический массив dyn[]'],
  ['pop', 'pop(${1:arr})', 'Удалить и вернуть последний элемент dyn[]'],
  ['min', 'min(${1:a}, ${2:b})', 'Минимум из двух значений'],
  ['max', 'max(${1:a}, ${2:b})', 'Максимум из двух значений'],
  ['abs', 'abs(${1:x})', 'Модуль числа'],
  ['swap', 'swap(${1:a}, ${2:b})', 'Обмен значений двух переменных'],
  ['sqrt', 'sqrt(${1:x})', 'Квадратный корень (double)'],
  ['floor', 'floor(${1:x})', 'Округление вниз (double)'],
  ['ceil', 'ceil(${1:x})', 'Округление вверх (double)'],
  ['round', 'round(${1:x})', 'Округление к ближайшему (double)'],
  ['fabs', 'fabs(${1:x})', 'Модуль вещественного числа (double)'],
  ['sin', 'sin(${1:x})', 'Синус (double)'],
  ['cos', 'cos(${1:x})', 'Косинус (double)'],
  ['tan', 'tan(${1:x})', 'Тангенс (double)'],
  ['log', 'log(${1:x})', 'Натуральный логарифм (double)'],
  ['exp', 'exp(${1:x})', 'Экспонента e^x (double)'],
  ['pow', 'pow(${1:base}, ${2:exp})', 'Возведение в степень (double)'],
  ['str_to_i', 'str_to_i(${1:s})', 'Преобразовать строку в целое число'],
  ['str_to_f', 'str_to_f(${1:s})', 'Преобразовать строку в double'],
  ['str_sub', 'str_sub(${1:s}, ${2:l}, ${3:r})', 'Подстрока [l, r)'],
  ['str_split', 'str_split(${1:s}, ${2:sep})', 'Разбить строку по разделителю в dyn str[]'],
  ['str_join', 'str_join(${1:arr}, ${2:sep})', 'Склеить массив строк через разделитель'],
  ['str_trim', 'str_trim(${1:s})', 'Удалить пробелы по краям строки'],
  ['str_find', 'str_find(${1:s}, ${2:sub})', 'Поиск подстроки (индекс или -1)'],
  ['str_replace', 'str_replace(${1:s}, ${2:old}, ${3:new})', 'Замена всех вхождений подстроки'],
  ['str_to_upper', 'str_to_upper(${1:s})', 'Перевести строку в верхний регистр'],
  ['str_to_lower', 'str_to_lower(${1:s})', 'Перевести строку в нижний регистр'],
  ['sort', 'sort(${1:arr})', 'Быстрая сортировка (Radix Sort O(N) для i32/i64, qsort для double)'],
  ['resize', 'resize(${1:arr}, ${2:n})', 'Изменить размер dyn[] или dyn[][] до n элементов'],
  ['typeof', 'typeof(${1:val})', 'Тип значения как строка (или typeof(a, b, c))'],
  ['sizeof', 'sizeof(${1:val})', 'Compile-time размер типа/переменной в байтах (поддерживает sizeof(a, b, c); для i24/i48/i96 — 3/6/12)'],
  ['memsize', 'memsize(${1:val})', 'Реальный размер в памяти в байтах (включая кучу для bi, dec, str и memsize(a, b, c))'],
  ['nameof', 'nameof(${1:ident})', 'Имя идентификатора как строковый литерал'],
  ['get_fields', 'get_fields(${1:Type})', 'Список полей структуры/класса (рефлексия)'],
  ['rand', 'rand()', 'Случайное число (i32)'],
  ['srand', 'srand(${1:seed})', 'Инициализация генератора случайных чисел'],
  ['time', 'time(0)', 'Текущее время Unix (i64)'],
  ['exit', 'exit(${1:code})', 'Завершить процесс с кодом возврата'],
  ['sys_exec', 'sys_exec(${1:"cmd"})', 'Выполнить команду ОС (system)'],
  ['remove_file', 'remove_file(${1:"file.txt"})', 'Удалить файл (remove)'],
  ['llvm_compile', 'llvm_compile(${1:ir}, ${2:out}, ${3:triple}, ${4:opt}, ${5:obj}, ${6:ext})', 'Собрать LLVM IR через встроенный LLVM+LLD'],
  ['dict_new', 'dict_new()', 'Создать словарь (str -> i64/str)'],
  ['dict_set', 'dict_set(${1:d}, ${2:key}, ${3:val})', 'Записать пару ключ-значение в словарь'],
  ['dict_get', 'dict_get(${1:d}, ${2:key})', 'Получить значение из словаря'],
  ['dict_has', 'dict_has(${1:d}, ${2:key})', 'Проверить наличие ключа в словаре'],
  ['list_new', 'list_new()', 'Создать динамический список'],
  ['map_new', 'map_new()', 'Создать хеш-таблицу (i64 -> i64)'],
  ['map_set', 'map_set(${1:m}, ${2:key}, ${3:val})', 'Записать пару ключ-значение в map'],
  ['map_get', 'map_get(${1:m}, ${2:key})', 'Получить значение из map по ключу'],
  ['map_has', 'map_has(${1:m}, ${2:key})', 'Проверить наличие ключа в map'],
  ['pq_new', 'pq_new()', 'Создать min-heap очередь с приоритетом (i64)'],
  ['pq_push', 'pq_push(${1:q}, ${2:val})', 'Добавить элемент в очередь с приоритетом'],
  ['pq_pop', 'pq_pop(${1:q})', 'Извлечь минимум из очереди с приоритетом'],
  ['pq_top', 'pq_top(${1:q})', 'Посмотреть минимум без извлечения'],
  ['pq_len', 'pq_len(${1:q})', 'Размер очереди с приоритетом'],
  ['file_read', 'file_read(${1:"file.txt"})', 'Прочитать весь файл в строку str'],
  ['file_write', 'file_write(${1:"file.txt"}, ${2:text})', 'Записать строку в файл'],
  ['now_ms', 'now_ms()', 'Текущее время в миллисекундах (i64)'],
  ['http_get', 'http_get(${1:"http://example.com/"})', 'HTTP GET запрос (возвращает тело ответа)'],
  ['http_post', 'http_post(${1:"http://example.com/"}, ${2:body})', 'HTTP POST запрос (возвращает тело ответа)'],
  ['http_reply', 'http_reply(${1:client_fd}, ${2:"<h1>OK</h1>"})', 'Отправить HTTP 200 OK ответ клиенту'],
  ['http_reply_json', 'http_reply_json(${1:client_fd}, ${2:json})', 'Отправить HTTP 200 OK JSON-ответ'],
  ['http_reply_status', 'http_reply_status(${1:fd}, ${2:200}, ${3:"application/json"}, ${4:body})', 'Отправить HTTP ответ с заданным статусом и Content-Type'],
  ['http_method', 'http_method(${1:raw_req})', 'Извлечь метод запроса (GET, POST, ...)'],
  ['http_path', 'http_path(${1:raw_req})', 'Извлечь путь запроса (/api/...)'],
  ['http_body', 'http_body(${1:raw_req})', 'Извлечь тело HTTP-запроса'],
  ['json_get', 'json_get(${1:json}, ${2:"choices.0.message.content"})', 'Извлечь значение из JSON по пути через точку'],
  ['bearer', 'bearer(${1:"sk-..."})', 'Установить Authorization: Bearer и Content-Type: application/json'],
  ['set_timeout', 'set_timeout(${1:5000})', 'Установить таймаут сокета в миллисекундах'],
  ['send_to', 'send_to(${1:"127.0.0.1"}, ${2:9000}, ${3:msg})', 'Отправить UDP-пакет на адрес и порт'],
  ['tcp_connect', 'tcp_connect(${1:"127.0.0.1"}, ${2:8080})', 'Подключиться по TCP (возвращает fd)'],
  ['tcp_listen', 'tcp_listen(${1:8080})', 'Открыть TCP-сервер на порту (возвращает server_fd)'],
  ['tcp_accept', 'tcp_accept(${1:server_fd})', 'Принять входящее TCP-подключение'],
  ['tcp_send', 'tcp_send(${1:fd}, ${2:msg})', 'Отправить строку по TCP'],
  ['tcp_recv', 'tcp_recv(${1:fd}, ${2:4096})', 'Принять строку по TCP'],
  ['tcp_close', 'tcp_close(${1:fd})', 'Закрыть сокет'],
  ['where', 'where(${1:x => cond})', 'LINQ-фильтрация массива dyn[]'],
  ['select', 'select(${1:x => expr})', 'LINQ-преобразование элементов массива dyn[]'],
  ['sum', 'sum()', 'LINQ-сумма элементов массива'],
  ['count', 'count()', 'LINQ-количество элементов массива'],
  ['start', 'start()', 'Запустить поток Thread'],
  ['join', 'join()', 'Дождаться завершения потока Thread'],
  ['target', 'target()', 'Получить значение слабой ссылки weak'],
  ['str_at', 'str_at(${1:s}, ${2:i})', 'Код символа строки по индексу i'],
  ['strbuf_new', 'strbuf_new()', 'Создать строитель строк (strbuf) для быстрого накопления текста'],
  ['strbuf_append', 'strbuf_append(${1:b}, ${2:s})', 'Дописать строку в strbuf'],
  ['strbuf_str', 'strbuf_str(${1:b})', 'Забрать накопленную строку из strbuf'],
  ['isqrt', 'isqrt(${1:x})', 'Целочисленный квадратный корень (i64)'],
  ['factorial', 'factorial(${1:n})', 'Факториал n (i64)'],
  ['sign', 'sign(${1:x})', 'Знак числа: -1, 0 или 1'],
  ['popcount', 'popcount(${1:x})', 'Число установленных бит в числе'],
  ['clz', 'clz(${1:x})', 'Ведущие нулевые биты (count leading zeros)'],
  ['ctz', 'ctz(${1:x})', 'Завершающие нулевые биты (count trailing zeros)'],
  ['byteswap', 'byteswap(${1:x})', 'Перевернуть порядок байтов числа'],
  ['gcd', 'gcd(${1:a}, ${2:b})', 'Наибольший общий делитель (i64)'],
  ['lcm', 'lcm(${1:a}, ${2:b})', 'Наименьшее общее кратное (i64)'],
  ['ipow', 'ipow(${1:base}, ${2:exp})', 'Целая степень base^exp (i64)'],
  ['pmod', 'pmod(${1:a}, ${2:m})', 'Положительный остаток a mod m'],
  ['rotl', 'rotl(${1:x}, ${2:n})', 'Циклический сдвиг влево на n бит'],
  ['rotr', 'rotr(${1:x}, ${2:n})', 'Циклический сдвиг вправо на n бит'],
  ['clamp', 'clamp(${1:x}, ${2:lo}, ${3:hi})', 'Ограничить значение диапазоном [lo, hi] (i64)'],
  ['asin', 'asin(${1:x})', 'Арксинус (double)'],
  ['acos', 'acos(${1:x})', 'Арккосинус (double)'],
  ['atan', 'atan(${1:x})', 'Арктангенс (double)'],
  ['trunc', 'trunc(${1:x})', 'Целая часть double к нулю'],
  ['fract', 'fract(${1:x})', 'Дробная часть double'],
  ['log10', 'log10(${1:x})', 'Десятичный логарифм (double)'],
  ['log2', 'log2(${1:x})', 'Двоичный логарифм (double)'],
  ['exp2', 'exp2(${1:x})', '2^x (double)'],
  ['sinh', 'sinh(${1:x})', 'Гиперболический синус (double)'],
  ['cosh', 'cosh(${1:x})', 'Гиперболический косинус (double)'],
  ['tanh', 'tanh(${1:x})', 'Гиперболический тангенс (double)'],
  ['deg2rad', 'deg2rad(${1:x})', 'Градусы в радианы (double)'],
  ['rad2deg', 'rad2deg(${1:x})', 'Радианы в градусы (double)'],
  ['hypot', 'hypot(${1:x}, ${2:y})', 'Гипотенуза sqrt(x*x + y*y) (double)'],
  ['atan2', 'atan2(${1:y}, ${2:x})', 'Арктангенс двух аргументов (double)'],
  ['minf', 'minf(${1:a}, ${2:b})', 'Минимум двух double'],
  ['maxf', 'maxf(${1:a}, ${2:b})', 'Максимум двух double'],
  ['signf', 'signf(${1:x})', 'Знак double: -1, 0 или 1'],
  ['clampf', 'clampf(${1:x}, ${2:lo}, ${3:hi})', 'Ограничить double диапазоном [lo, hi]'],
  ['lerp', 'lerp(${1:a}, ${2:b}, ${3:t})', 'Линейная интерполяция double: a + (b-a)*t'],
  ['absf', 'absf(${1:x})', 'Модуль double'],
  ['powf', 'powf(${1:base}, ${2:exp})', 'Степень double base^exp'],
  ['min3', 'min3(${1:a}, ${2:b}, ${3:c})', 'Минимум из трёх значений (i64)'],
  ['max3', 'max3(${1:a}, ${2:b}, ${3:c})', 'Максимум из трёх значений (i64)'],
  ['str_repeat', 'str_repeat(${1:s}, ${2:n})', 'Повторить строку n раз'],
  ['str_reverse', 'str_reverse(${1:s})', 'Развернуть строку'],
  ['str_count', 'str_count(${1:s}, ${2:sub})', 'Число вхождений подстроки'],
  ['str_starts_with', 'str_starts_with(${1:s}, ${2:prefix})', 'Строка начинается с префикса (1/0)'],
  ['str_ends_with', 'str_ends_with(${1:s}, ${2:suffix})', 'Строка заканчивается суффиксом (1/0)'],
  ['str_pad_left', 'str_pad_left(${1:s}, ${2:width})', 'Дополнить строку слева пробелами до width'],
  ['str_pad_right', 'str_pad_right(${1:s}, ${2:width})', 'Дополнить строку справа пробелами до width'],
  ['str_capitalize', 'str_capitalize(${1:s})', 'Первая буква заглавная, остальные строчные'],
  ['str_swapcase', 'str_swapcase(${1:s})', 'Поменять регистр букв на противоположный'],
  ['str_is_digit', 'str_is_digit(${1:s})', 'Строка состоит из цифр (1/0)'],
  ['str_is_alpha', 'str_is_alpha(${1:s})', 'Строка состоит из букв (1/0)'],
  ['str_is_alnum', 'str_is_alnum(${1:s})', 'Строка состоит из букв и цифр (1/0)'],
  ['chr', 'chr(${1:code})', 'Символ по кодпоинту (UTF-8)'],
  ['ord', 'ord(${1:s})', 'Код первого символа строки'],
  ['str_hex', 'str_hex(${1:x})', 'Число в шестнадцатеричной строке'],
  ['str_bin', 'str_bin(${1:x})', 'Число в двоичной строке'],
  ['str_oct', 'str_oct(${1:x})', 'Число в восьмеричной строке'],
  ['basename', 'basename(${1:path})', 'Имя файла из пути (после последнего /)'],
  ['dirname', 'dirname(${1:path})', 'Каталог из пути (до последнего /)'],
  ['str_replace_all', 'str_replace_all(${1:s}, ${2:old}, ${3:new})', 'Заменить все вхождения подстроки (алиас str_replace)'],
  ['arr_sum', 'arr_sum(${1:arr})', 'Сумма элементов dyn-массива'],
  ['arr_max', 'arr_max(${1:arr})', 'Максимум элементов dyn-массива'],
  ['arr_min', 'arr_min(${1:arr})', 'Минимум элементов dyn-массива'],
  ['arr_contains', 'arr_contains(${1:arr}, ${2:val})', 'Есть ли значение в массиве (1/0)'],
  ['arr_index_of', 'arr_index_of(${1:arr}, ${2:val})', 'Индекс значения в массиве или -1'],
  ['arr_count', 'arr_count(${1:arr}, ${2:val})', 'Сколько раз значение встречается в массиве'],
  ['arr_reverse', 'arr_reverse(${1:arr})', 'Развернуть массив'],
  ['arr_fill', 'arr_fill(${1:arr}, ${2:val})', 'Заполнить все элементы массива значением'],
  ['arr_binsearch', 'arr_binsearch(${1:arr}, ${2:val})', 'Бинарный поиск в отсортированном массиве'],
  ['arr_unique', 'arr_unique(${1:arr})', 'Удалить дубликаты из массива'],
  ['arr_rotate', 'arr_rotate(${1:arr}, ${2:k})', 'Циклический сдвиг массива на k'],
  ['arr_concat', 'arr_concat(${1:a}, ${2:b})', 'Склеить два массива'],
  ['arr_clone', 'arr_clone(${1:arr})', 'Копия массива'],
  ['arr_slice', 'arr_slice(${1:arr}, ${2:l}, ${3:r})', 'Срез массива [l, r)'],
  ['arr_join', 'arr_join(${1:arr}, ${2:sep})', 'Склеить элементы массива через разделитель'],
  ['arr_parse', 'arr_parse(${1:s})', 'Распарсить числа из строки в dyn i64[]'],
  ['strarr_contains', 'strarr_contains(${1:arr}, ${2:val})', 'Есть ли строка в dyn str[] (1/0)'],
  ['strarr_index_of', 'strarr_index_of(${1:arr}, ${2:val})', 'Индекс строки в dyn str[] или -1'],
  ['tcp_listen_reuseport', 'tcp_listen_reuseport(${1:port})', 'TCP-сервер с SO_REUSEPORT на порту'],
  ['tcp_recv_request', 'tcp_recv_request(${1:fd})', 'Принять HTTP-запрос целиком с сокета'],
  ['tcp_recv_request_i', 'tcp_recv_request_i(${1:fd})', 'Принять HTTP-запрос с таймаутом (i)'],
  ['tcp_async_accept', 'tcp_async_accept(${1:server_fd})', 'Неблокирующий accept (epoll)'],
  ['tcp_async_write', 'tcp_async_write(${1:fd}, ${2:msg})', 'Неблокирующая отправка по TCP'],
  ['net_wait_fd', 'net_wait_fd(${1:fd}, ${2:timeout_ms})', 'Ждать готовности сокета к чтению'],
  ['net_set_nonblock', 'net_set_nonblock(${1:fd})', 'Перевести сокет в неблокирующий режим'],
  ['net_set_nodelay', 'net_set_nodelay(${1:fd})', 'Отключить Nagle (TCP_NODELAY)'],
  ['num_cores', 'num_cores()', 'Число ядер процессора'],
  ['epoll_create', 'epoll_create()', 'Создать epoll-инстанс'],
  ['epoll_add', 'epoll_add(${1:ep}, ${2:fd})', 'Добавить fd в epoll'],
  ['epoll_wait', 'epoll_wait(${1:ep}, ${2:timeout_ms})', 'Ждать события epoll'],
  ['http_reply_keepalive', 'http_reply_keepalive(${1:fd}, ${2:"text/html"}, ${3:body})', 'HTTP-ответ с Connection: keep-alive'],
  ['arena_new', 'arena_new(${1:bytes})', 'Создать арену памяти arena на bytes байт'],
  ['arena_alloc', 'arena_alloc(${1:arena}, ${2:bytes})', 'Выделить блок из арены (bump)'],
  ['arena_handle', 'arena_handle(${1:arena})', 'Хэндл арены / текущий указатель'],
  ['arena_at', 'arena_at(${1:ptr}, ${2:index})', 'Элемент по индексу в блоке арены'],
  ['arena_reset', 'arena_reset(${1:arena})', 'Сбросить арену (offset = 0, без free)'],
  ['arena_free', 'arena_free(${1:arena})', 'Освободить арену целиком'],
  ['arena_contains', 'arena_contains(${1:arena}, ${2:ptr})', 'Принадлежит ли указатель арене (1/0)']
];

const DOCS = new Map([
  ...KEYWORDS,
  ...TYPES,
  ...BUILTINS.map(([name, , doc]) => [name, doc])
]);

// Prelude signatures (1864 functions), generated by gen-index.js from
// runtime/prelude/*.lang. Loaded lazily, only when completion/hover runs.
let preludeSigs = null;
function loadPreludeSigs() {
  if (preludeSigs) return preludeSigs;
  preludeSigs = new Map();
  try {
    const idx = require("./prelude-index.json");
    for (const pair of idx) {
      if (Array.isArray(pair) && pair.length >= 2) preludeSigs.set(pair[0], pair[1]);
    }
  } catch (_) {
    /* index missing: completion falls back to builtins only */
  }
  return preludeSigs;
}

// Std module index: std/*.va parsed into files/modules/members so that
// qualified `mod.member` access gets hover/completion/definition/import
// paths, both here (fallback providers) and in the native ./lang lsp.
let stdIndex = null;
function moduleKind() {
  return (vscode.CompletionItemKind && vscode.CompletionItemKind.Module) || 9;
}
function parseStdFile(text, ipath, fspath, idx) {
  const lines = text.split('\n');
  let modname = '';
  for (let li = 0; li < lines.length; li++) {
    const raw = lines[li];
    let t = raw.trim();
    if (!modname) {
      const mm = t.match(/^module\s+([A-Za-z_][A-Za-z0-9_]*)/);
      if (mm) {
        modname = mm[1];
        idx.modules.push({ name: modname, ipath, fspath, line: li, col: Math.max(0, raw.indexOf(modname)) });
      }
    }
    let pub = false;
    if (t.startsWith('pub ')) { pub = true; t = t.slice(4).trim(); }
    let name = null, kind = 'fn';
    const cm = t.match(/^(class|struct|interface|enum|record|union)\s+([A-Za-z_][A-Za-z0-9_]*)/);
    if (cm) { name = cm[2]; kind = 'class'; }
    else if (t.endsWith('{') && t.includes('(')) {
      const fm = t.match(/([A-Za-z_][A-Za-z0-9_]*)\s*\(/);
      if (fm && !/^(if|while|for|switch|catch|return|elif|also)$/.test(fm[1])) name = fm[1];
    }
    if (!name) continue;
    if (!modname && !(pub || kind === 'class')) continue;
    let sig = t;
    if (sig.endsWith('{')) sig = sig.slice(0, -1).trim();
    let col = 0;
    if (kind === 'fn') {
      const pp = raw.indexOf('(');
      if (pp > 0) { col = pp; while (col > 0 && /[A-Za-z0-9_]/.test(raw[col - 1])) col--; }
    } else col = Math.max(0, raw.indexOf(name));
    idx.members.push({ mod: modname, name, sig, pub, kind, line: li, col, ipath, fspath });
  }
}
function parsePreludeFile(text, modname, ipath, fspath, idx) {
  const lines = text.split('\n');
  if (!idx.modules.some(m => m.name === modname)) {
    idx.modules.push({ name: modname, ipath, fspath, line: 0, col: 0 });
  }
  for (let li = 0; li < lines.length; li++) {
    const raw = lines[li];
    const t = raw.trim();
    if (!t || t.startsWith('#') || t.startsWith('//')) continue;
    const cm = t.match(/^(class|struct|interface|enum|record|union)\s+([A-Za-z_][A-Za-z0-9_]*)/);
    let name = null, kind = 'fn';
    if (cm) {
      name = cm[2];
      kind = 'class';
    } else if (/^[A-Za-z_][A-Za-z0-9_<>\[\],\s\*]*\s+([A-Za-z_][A-Za-z0-9_]*)\s*\([^)]*\)\s*\{$/.test(t) && !raw.startsWith(' ') && !raw.startsWith('\t')) {
      const fm = t.match(/([A-Za-z_][A-Za-z0-9_]*)\s*\(/);
      if (fm && !/^(if|while|for|switch|catch|return|elif|also)$/.test(fm[1])) name = fm[1];
    }
    if (!name) continue;
    let sig = t;
    if (sig.endsWith('{')) sig = sig.slice(0, -1).trim();
    const col = Math.max(0, raw.indexOf(name));
    idx.members.push({ mod: modname, name, sig, pub: true, kind, line: li, col, ipath, fspath });
  }
}
function loadStdIndex(extraRoot) {
  if (stdIndex) return stdIndex;
  stdIndex = { files: [], modules: [], members: [] };
  const baseRoots = [];
  if (extraRoot) baseRoots.push(extraRoot);
  try {
    let dir = path.resolve(__dirname, '..', '..');
    baseRoots.push(dir);
  } catch (_) {}
  baseRoots.push(process.cwd());
  baseRoots.push('/home/vadim/Документы/LANG');
  for (const folder of (vscode.workspace && vscode.workspace.workspaceFolders) || []) {
    baseRoots.push(folder.uri.fsPath);
  }

  const seenStd = new Set();
  const seenPrelude = new Set();
  const seenModNames = new Set();
  for (const baseRoot of baseRoots) {
    if (!baseRoot) continue;
    const stdRoot = path.basename(baseRoot) === 'std' ? baseRoot : path.join(baseRoot, 'std');
    if (!seenStd.has(stdRoot)) {
      seenStd.add(stdRoot);
      let names;
      try { names = fs.readdirSync(stdRoot).filter(n => n.endsWith('.va')).sort(); } catch (_) { names = null; }
      if (names) {
        for (const base of names) {
          if (stdIndex.files.some(f => f.base === base)) continue;
          const fspath = path.join(stdRoot, base);
          let text;
          try { text = fs.readFileSync(fspath, 'utf8'); } catch (_) { continue; }
          const ipath = 'std/' + base;
          stdIndex.files.push({ base, ipath, fspath });
          parseStdFile(text, ipath, fspath, stdIndex);
        }
        for (const m of stdIndex.modules) seenModNames.add(m.name);
      }
    }
    const repoRoot = path.basename(baseRoot) === 'std' ? path.dirname(baseRoot) : baseRoot;
    const preRoot = path.join(repoRoot, 'runtime', 'prelude');
    if (!seenPrelude.has(preRoot)) {
      seenPrelude.add(preRoot);
      let pnames;
      try { pnames = fs.readdirSync(preRoot).filter(n => n.endsWith('.lang')).sort(); } catch (_) { pnames = null; }
      if (pnames) {
        for (const base of pnames) {
          const modname = base.replace(/\.lang$/, '');
          if (seenModNames.has(modname)) continue;
          const fspath = path.join(preRoot, base);
          let text;
          try { text = fs.readFileSync(fspath, 'utf8'); } catch (_) { continue; }
          const ipath = modname;
          stdIndex.files.push({ base, ipath, fspath, modname, prelude: true });
          parsePreludeFile(text, modname, ipath, fspath, stdIndex);
          seenModNames.add(modname);
        }
      }
    }
  }
  return stdIndex;
}
function listLocalImports(docPath) {
  if (!docPath) return [];
  const dir = path.dirname(docPath);
  const self = path.basename(docPath);
  try {
    return fs.readdirSync(dir)
      .filter(n => (n.endsWith('.va') || n.endsWith('.lang')) && n !== self)
      .sort()
      .map(n => ({ name: n, fspath: path.join(dir, n) }));
  } catch (_) {
    return [];
  }
}
const STD_VIRTUAL_IMPORTS = {
  math: {
    mods: ['scalar', 'float', 'floatlib'],
    desc: 'составной модуль (scalar + float)'
  }
};
function stdExpandMod(mod) {
  if (STD_VIRTUAL_IMPORTS[mod]) return STD_VIRTUAL_IMPORTS[mod].mods;
  return [mod];
}
function stdModuleSummary(stdIdx, modname) {
  const mods = stdExpandMod(modname);
  const seen = new Set();
  const mems = [];
  for (const m of stdIdx.members) {
    if (!m.pub || !mods.includes(m.mod) || seen.has(m.name)) continue;
    seen.add(m.name);
    mems.push(m);
  }
  const count = mems.length;
  const sample = mems.slice(0, 8).map(m => m.name).join(', ');
  return { count, sample: count > 8 ? sample + ', …' : sample };
}
function qualAt(text, lineNo, colNo) {
  const lines = text.split('\n');
  const ln = lines[lineNo] || '';
  const cc = Math.max(0, Math.min(colNo, ln.length));
  let l = cc;
  while (l > 0 && /[A-Za-z0-9_]/.test(ln[l - 1])) l--;
  let r = cc;
  while (r < ln.length && /[A-Za-z0-9_]/.test(ln[r])) r++;
  const res = { kind: '', mod: '', mem: '', ws: l, we: r, memcol: l, line: ln };
  if (r > l) {
    const word = ln.slice(l, r);
    if (l >= 2 && ln[l - 1] === '.') {
      let ms = l - 1;
      while (ms > 0 && /[A-Za-z0-9_]/.test(ln[ms - 1])) ms--;
      if (ms < l - 1) { res.kind = 'member'; res.mod = ln.slice(ms, l - 1); res.mem = word; res.memcol = l; return res; }
    }
    if (ln[r] === '.') { res.kind = 'module'; res.mod = word; res.mem = word; res.memcol = l; return res; }
    res.mem = word;
    return res;
  }
  if (cc > 0 && ln[cc - 1] === '.') {
    let ms = cc - 1;
    while (ms > 0 && /[A-Za-z0-9_]/.test(ln[ms - 1])) ms--;
    if (ms < cc - 1) { res.kind = 'member'; res.mod = ln.slice(ms, cc - 1); res.mem = ''; res.memcol = cc; }
  }
  return res;
}
function stdModKnown(idx, mod) {
  return !!mod && (!!STD_VIRTUAL_IMPORTS[mod] || idx.modules.some(m => m.name === mod) || idx.members.some(m => m.mod === mod));
}
function stdFind(idx, mod, name) {
  return idx.members.find(m => m.mod === mod && m.name === name && m.pub) || null;
}
function stdFindBare(idx, name) {
  return idx.members.find(m => m.name === name && (m.pub || m.kind === 'class')) || null;
}
const STD_SPECIAL_IMPORTS = new Set(['slow', 'future', '__future__', 'gc', 'hyprland', 'pep8']);
// Карта алиас -> реальный модуль из import-строк документа
// (import "std/frac.va" as f; / import frac as f;). Зеркалит
// lsp_scan_imports/lsp_real_mod в compiler/08_driver.lang.
function scanStdImports(text, idx) {
  const map = new Map();
  for (const raw of String(text || '').split('\n')) {
    const t = raw.trim();
    if (!(t.startsWith('import ') || t.startsWith('#include'))) continue;
    let spec = '';
    if (t.startsWith('#include')) {
      const m = t.match(/"([^"]+)"/);
      spec = m ? m[1] : '';
    } else {
      const rest = t.slice(7).trim();
      if (rest.startsWith('"')) {
        const m = rest.match(/"([^"]+)"/);
        spec = m ? m[1] : '';
      } else {
        const wm = rest.match(/^[A-Za-z0-9_.\/]+/);
        spec = wm ? wm[0] : '';
      }
    }
    if (!spec || STD_SPECIAL_IMPORTS.has(spec)) continue;
    let real = spec;
    const md = idx.modules.find(m => m.ipath === spec);
    if (md) real = md.name;
    else if (spec.includes('/')) real = spec.split('/').pop().replace(/\.va$/, '');
    const am = t.match(/\bas\s+([A-Za-z_][A-Za-z0-9_]*)/);
    const alias = am ? am[1] : real;
    if (alias && real && !map.has(alias)) map.set(alias, real);
  }
  return map;
}
function stdRealMod(imports, mod) {
  return imports && imports.has(mod) ? imports.get(mod) : mod;
}

function activateLangconc(context) {
  const provider = vscode.languages.registerCompletionItemProvider(
    'langconc',
    {
      provideCompletionItems(document, position) {
        const stdIdx = loadStdIndex();
        if (position) {
          const text0 = document.getText();
          const q = qualAt(text0, position.line, position.character);
          const pref = q.line.slice(0, Math.max(0, Math.min(position.character, q.line.length))).trim();
          const isImportLine = /^import(?:\s|$)/.test(pref);
          const isIncludeLine = /^#include(?:\s|$)/.test(pref);
          if ((isImportLine || isIncludeLine) && pref.includes('"')) {
            const out = [];
            for (const f of stdIdx.files) {
              if (f.prelude) continue;
              const md = stdIdx.modules.find(m => m.ipath === f.ipath);
              const it = new vscode.CompletionItem(f.ipath, moduleKind());
              if (md) {
                const info = stdModuleSummary(stdIdx, md.name);
                it.detail = 'std-модуль ' + md.name + ' (' + info.count + ' команд)';
                if (info.sample) it.documentation = new vscode.MarkdownString('Модуль `' + md.name + '`: `' + info.sample + '`');
              } else {
                it.detail = 'файл std-модуля Vira';
              }
              it.sortText = '0_' + f.ipath;
              out.push(it);
            }
            const docPath = document.uri && document.uri.scheme === 'file' ? document.uri.fsPath : '';
            for (const lf of listLocalImports(docPath)) {
              const it = new vscode.CompletionItem(lf.name, moduleKind());
              it.detail = 'локальный файл Vira';
              it.sortText = '1_' + lf.name;
              out.push(it);
            }
            return out;
          }
          if (isImportLine && !/\bas\s+[A-Za-z0-9_]*$/.test(pref) && !pref.includes(';')) {
            const out = [];
            const seenMod = new Set();
            for (const vname of Object.keys(STD_VIRTUAL_IMPORTS)) {
              seenMod.add(vname);
              const info = stdModuleSummary(stdIdx, vname);
              const it = new vscode.CompletionItem(vname, moduleKind());
              it.detail = STD_VIRTUAL_IMPORTS[vname].desc + ' · ' + info.count + ' команд';
              if (info.sample) {
                it.documentation = new vscode.MarkdownString('Импорт `' + vname + '` (`import ' + vname + '`).\n\nДоступно: `' + info.sample + '`');
              }
              it.sortText = '00_' + vname;
              out.push(it);
            }
            for (const md of stdIdx.modules) {
              if (seenMod.has(md.name)) continue;
              seenMod.add(md.name);
              const info = stdModuleSummary(stdIdx, md.name);
              const it = new vscode.CompletionItem(md.name, moduleKind());
              it.detail = (md.ipath.startsWith('std/') ? 'std: ' + md.ipath : 'prelude') + ' · ' + info.count + ' команд';
              if (info.sample) {
                it.documentation = new vscode.MarkdownString('Импорт модуля `' + md.name + '` (`import ' + md.name + '`).\n\nДоступно: `' + info.sample + '`');
              }
              it.sortText = '01_' + md.name;
              out.push(it);
            }
            for (const sp of STD_SPECIAL_IMPORTS) {
              if (seenMod.has(sp)) continue;
              seenMod.add(sp);
              const it = new vscode.CompletionItem(sp, vscode.CompletionItemKind.Keyword);
              it.detail = 'спец-импорт / директива Vira';
              it.sortText = '02_' + sp;
              out.push(it);
            }
            return out;
          }
          const imports0 = scanStdImports(text0, stdIdx);
          const rmod0 = stdRealMod(imports0, q.mod);
          if (q.kind === 'member' && stdModKnown(stdIdx, rmod0)) {
            const mods0 = stdExpandMod(rmod0);
            const seen0 = new Set();
            const out0 = [];
            for (const m of stdIdx.members) {
              if (!m.pub || !mods0.includes(m.mod) || seen0.has(m.name)) continue;
              seen0.add(m.name);
              const it = new vscode.CompletionItem(m.name, m.kind === 'class' ? vscode.CompletionItemKind.Class : vscode.CompletionItemKind.Function);
              it.detail = m.sig;
              it.documentation = new vscode.MarkdownString("```vira\n" + m.sig + "\n```\n\nПубличный член модуля `" + m.mod + "` (`" + m.ipath + "`).");
              out0.push(it);
            }
            return out0;
          }
          if (q.kind === 'member') {
            const strMethods = [
              ['len', '() -> i64', 'Длина строки'],
              ['at', '(i) -> str', 'Символ по индексу (строка длины 1)'],
              ['sub', '(lo, hi) -> str', 'Подстрока [lo..hi)'],
              ['upper', '() -> str', 'В верхний регистр'],
              ['lower', '() -> str', 'В нижний регистр'],
              ['strip', '() -> str', 'Убрать пробелы по краям'],
              ['trim', '() -> str', 'Убрать пробелы по краям (алиас strip)'],
              ['split', '(sep) -> dyn str[]', 'Разделить строку по разделителю'],
              ['join', '(arr) -> str', 'Склеить массив строк через эту строку'],
              ['find', '(sub) -> i64', 'Индекс первого вхождения (-1 если нет)'],
              ['count', '(sub) -> i64', 'Количество вхождений подстроки'],
              ['replace', '(old, new) -> str', 'Заменить все вхождения old на new'],
              ['startswith', '(pfx) -> i64', 'Начинается ли строка с префикса'],
              ['endswith', '(sfx) -> i64', 'Заканчивается ли строка на суффикс'],
              ['reverse', '() -> str', 'Развернуть строку'],
              ['capitalize', '() -> str', 'Первая буква заглавная, остальные строчные'],
              ['swapcase', '() -> str', 'Поменять регистр букв'],
              ['isdigit', '() -> i64', 'Состоит ли строка только из цифр'],
              ['isalpha', '() -> i64', 'Состоит ли строка только из букв'],
              ['isalnum', '() -> i64', 'Состоит ли строка из букв и цифр'],
              ['zfill', '(w) -> str', 'Дополнить слева до ширины w'],
              ['pad_left', '(w) -> str', 'Выровнять по правому краю до ширины w'],
              ['pad_right', '(w) -> str', 'Выровнять по левому краю до ширины w'],
              ['repeat', '(n) -> str', 'Повторить строку n раз (или "ab" * 3)'],
            ];
            return strMethods.map(([name, sig, desc]) => {
              const it = new vscode.CompletionItem(name, vscode.CompletionItemKind.Method);
              it.detail = sig;
              it.documentation = new vscode.MarkdownString('Метод строки Vira: `' + name + sig + '`\n\n' + desc);
              it.sortText = '05_' + name;
              return it;
            });
          }
        }
        const items = [];

        for (const [kw, doc] of KEYWORDS) {
          const item = new vscode.CompletionItem(kw, vscode.CompletionItemKind.Keyword);
          item.detail = 'LANG CONC keyword';
          item.documentation = doc;
          items.push(item);
        }

        for (const [ty, doc] of TYPES) {
          const item = new vscode.CompletionItem(ty, vscode.CompletionItemKind.TypeParameter);
          item.detail = 'LANG CONC type';
          item.documentation = doc;
          items.push(item);
        }

        for (const [fn, snip, doc] of BUILTINS) {
          const item = new vscode.CompletionItem(fn, vscode.CompletionItemKind.Function);
          item.insertText = new vscode.SnippetString(snip);
          item.detail = 'LANG CONC builtin';
          item.documentation = doc;
          items.push(item);
        }

        // Только импортированные модули/алиасы — иначе список из всех
        // std-модулей шумит при каждом вводе (зеркало native LSP).
        const fullText = document.getText();
        const imports = scanStdImports(fullText, stdIdx);
        const importedReals = [...imports.values()];
        const importedSeen = new Set();
        for (const [alias, real] of imports) {
          const md = stdIdx.modules.find(m => m.name === real);
          const item = new vscode.CompletionItem(alias, moduleKind());
          item.detail = md ? 'модуль Vira (' + md.ipath + ')' : 'модуль Vira';
          item.sortText = '00_' + alias;
          items.push(item);
        }

        // Все публичные функции и типы из подключённых модулей (включая std/*.va, prelude и составной math)
        for (const rm of importedReals) {
          const mods = stdExpandMod(rm);
          for (const m of stdIdx.members) {
            if (!mods.includes(m.mod) || !m.pub) continue;
            if (importedSeen.has(m.name) || DOCS.has(m.name)) continue;
            importedSeen.add(m.name);
            const item = new vscode.CompletionItem(
              m.name,
              m.kind === 'class' ? vscode.CompletionItemKind.Class : vscode.CompletionItemKind.Function
            );
            item.detail = m.mod + ': ' + m.sig;
            item.documentation = new vscode.MarkdownString("```vira\n" + m.sig + "\n```\n\nИз подключённого модуля `" + m.mod + "` (`" + m.ipath + "`).");
            item.sortText = '01_' + m.name;
            items.push(item);
          }
        }

        // Функции прелюдии (1864): подпись — в detail, полный вид — в documentation.
        // В общий список попадают только упомянутые в документе или совпадающие
        // с текущим префиксом (>= 2 символов); импортированные уже добавлены выше.
        const curPrefix = position ? qualAt(fullText, position.line, position.character).mem : '';
        const sigs = loadPreludeSigs();
        for (const [name, sig] of sigs) {
          if (DOCS.has(name) || importedSeen.has(name)) continue;
          const mentioned = fullText.includes(name);
          const byPrefix = curPrefix.length >= 2 && name.startsWith(curPrefix);
          if (!mentioned && !byPrefix) continue;
          const item = new vscode.CompletionItem(name, vscode.CompletionItemKind.Function);
          item.detail = sig;
          item.documentation = new vscode.MarkdownString("```vira\n" + sig + "\n```\n\nФункция прелюдии Vira.");
          items.push(item);
        }

        // Символы из текущего файла (функции, структуры, классы)
        const text = document.getText();
        const seen = new Set(DOCS.keys());
        for (const name of sigs.keys()) seen.add(name);
        for (const name of importedSeen) seen.add(name);

        const structRe = /\b(?:struct|class)\s+([A-Za-z_][A-Za-z0-9_]*)/g;
        for (const m of text.matchAll(structRe)) {
          const name = m[1];
          if (!seen.has(name)) {
            seen.add(name);
            const item = new vscode.CompletionItem(name, vscode.CompletionItemKind.Class);
            item.detail = 'user struct/class';
            items.push(item);
          }
        }

        const fnRe = /\b([A-Za-z_][A-Za-z0-9_]*)\s*\([^)]*\)\s*\{/g;
        for (const m of text.matchAll(fnRe)) {
          const name = m[1];
          if (!seen.has(name)) {
            seen.add(name);
            const item = new vscode.CompletionItem(name, vscode.CompletionItemKind.Function);
            item.detail = 'user function';
            items.push(item);
          }
        }

        return items;
      }
    },
    '.',
    ':',
    ' ',
    '"',
    '/'
  );

  let apiDocsCache = null;
  let apiDocsMtime = -1;
  function loadModulesApiDocs() {
    const candidates = [path.resolve(__dirname, '..', '..', 'docs', 'MODULES_API.md')];
    for (const wf of (vscode.workspace.workspaceFolders || [])) {
      if (wf && wf.uri && wf.uri.fsPath) {
        candidates.push(path.join(wf.uri.fsPath, 'docs', 'MODULES_API.md'));
      }
    }
    let filePath = null;
    let mtime = -1;
    for (const c of candidates) {
      try {
        const st = fs.statSync(c);
        if (st.isFile()) {
          filePath = c;
          mtime = st.mtimeMs;
          break;
        }
      } catch (_) {}
    }
    if (!filePath) return { byMod: new Map(), byName: new Map() };
    if (apiDocsCache && apiDocsMtime === mtime) return apiDocsCache;
    const byMod = new Map();
    const byName = new Map();
    try {
      const txt = fs.readFileSync(filePath, 'utf8');
      const lines = txt.split(/\r?\n/);
      let curMod = '';
      let curFn = '';
      let cur = null;
      const flush = () => {
        if (!curMod || !curFn || !cur) return;
        const entry = cur;
        byMod.set(curMod + '.' + curFn, entry);
        if (!byName.has(curFn)) byName.set(curFn, entry);
      };
      for (const line of lines) {
        const mm = /^## `([^`]+)`/.exec(line);
        if (mm) {
          flush();
          curMod = mm[1];
          curFn = '';
          cur = null;
          continue;
        }
        const fm = /^### `([^`]+)`/.exec(line);
        if (fm) {
          flush();
          curFn = fm[1];
          cur = { mod: curMod, name: curFn, sig: '', behavior: '', err: '', desc: '' };
          continue;
        }
        if (!cur) continue;
        if (line.startsWith('- **Сигнатура:**')) {
          const sm = /`([^`]+)`/.exec(line);
          if (sm) cur.sig = sm[1];
        } else if (line.startsWith('- **Поведение:**')) {
          cur.behavior = line.replace(/^- \*\*Поведение:\*\*\s*/, '').trim();
        } else if (line.startsWith('- **Ошибки:**')) {
          cur.err = line.replace(/^- \*\*Ошибки:\*\*\s*/, '').trim();
        } else if (line.startsWith('- **Зачем:**')) {
          cur.desc = line.replace(/^- \*\*Зачем:\*\*\s*/, '').trim();
        }
      }
      flush();
    } catch (_) {}
    apiDocsCache = { byMod, byName };
    apiDocsMtime = mtime;
    return apiDocsCache;
  }
  function formatApiHover(entry, fallbackSig, footer) {
    const parts = [];
    const sig = (entry && entry.sig) || fallbackSig;
    if (sig) parts.push("```vira\n" + sig + "\n```");
    if (entry && entry.desc) parts.push(entry.desc);
    const meta = [];
    if (entry && entry.behavior) meta.push("**Поведение:** " + entry.behavior);
    if (entry && entry.err) meta.push("**Ошибки:** " + entry.err);
    if (meta.length) parts.push(meta.join("\n"));
    if (footer) parts.push(footer);
    return new vscode.MarkdownString(parts.join("\n\n"));
  }

  const hover = vscode.languages.registerHoverProvider('langconc', {
    provideHover(document, position) {
      const range = document.getWordRangeAtPosition(position);
      if (!range) return undefined;
      const word = document.getText(range);
      const stdIdx = loadStdIndex();
      const apiDocs = loadModulesApiDocs();
      const q = qualAt(document.getText(), position.line, position.character);
      const importsH = scanStdImports(document.getText(), stdIdx);
      const rmodH = stdRealMod(importsH, q.mod);
      if (q.kind === 'member' && stdModKnown(stdIdx, rmodH)) {
        const m = stdFind(stdIdx, rmodH, q.mem);
        const ad = apiDocs.byMod.get(rmodH + '.' + q.mem) || apiDocs.byName.get(q.mem);
        if (!m && !ad) return undefined;
        const mrange = new vscode.Range(position.line, q.memcol, position.line, q.memcol + q.mem.length);
        const footer = m
          ? "Публичный член модуля `" + rmodH + "` (`" + m.ipath + "`)."
          : "Член модуля `" + rmodH + "`.";
        return new vscode.Hover(formatApiHover(ad, m ? m.sig : '', footer), mrange);
      }
      if (q.kind === 'module') {
        const md = stdIdx.modules.find(x => x.name === rmodH);
        if (md) {
          const cnt = stdIdx.members.filter(x => x.mod === q.mod && x.pub).length;
          return new vscode.Hover(
            new vscode.MarkdownString("Модуль Vira: **" + q.mod + "** (`" + md.ipath + "`), публичных членов: " + cnt + "."),
            range
          );
        }
      }
      const sig = loadPreludeSigs().get(word);
      const adBare = apiDocs.byName.get(word);
      if (sig || adBare) {
        const footer = adBare && adBare.mod
          ? "Модуль `" + adBare.mod + "` (прелюдия / std)."
          : "Функция прелюдии Vira.";
        return new vscode.Hover(formatApiHover(adBare, sig || '', footer), range);
      }
      const doc = DOCS.get(word);
      if (doc) {
        return new vscode.Hover(
          new vscode.MarkdownString("**" + word + "** — " + doc),
          range
        );
      }
      // Пользовательское определение в текущем файле.
      const lines = document.getText().split('\n');
      const esc = word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      const declRe = new RegExp(
        '^\\s*(?:struct|class|interface|enum|union|record|module)\\s+(?:' + esc + ')\\b' +
        '|^\\s*(?:[A-Za-z_][A-Za-z0-9_<>, \\[\\]*&]*\\s+)?' + esc + '\\s*\\([^)]*\\)\\s*\\{'
      );
      for (let i = 0; i < lines.length; i++) {
        const t = lines[i].trim();
        if (!declRe.test(lines[i])) continue;
        if (/^(if|while|for|switch|catch|return|else|elif|also)\b/.test(t)) continue;
        const col = Math.max(0, lines[i].indexOf(word));
        return new vscode.Hover(
          new vscode.MarkdownString("```vira\n" + t + "\n```"),
          new vscode.Range(i, col, i, col + word.length)
        );
      }
      const bare = stdFindBare(stdIdx, word);
      if (bare) {
        const mpart = bare.mod ? ' модуля `' + bare.mod + '`' : '';
        return new vscode.Hover(
          new vscode.MarkdownString("```vira\n" + bare.sig + "\n```\n\nЧлен std" + mpart + " (`" + bare.ipath + "`)."),
          range
        );
      }
      return undefined;
    }
  });

  const diagnostics = vscode.languages.createDiagnosticCollection('langconc');
  const timers = new Map();

  function trace(msg) {
    if (channel) channel.appendLine('[vira-lsp] ' + msg);
  }

  const SPECIAL_IMPORTS = new Set(['slow', 'future', '__future__', 'gc', 'hyprland', 'pep8']);
  function importSpecOf(rawline) {
    const t = rawline.trim();
    if (t.startsWith('#include')) {
      const m = t.match(/"([^"]+)"/);
      return m ? m[1] : '';
    }
    if (t.startsWith('import ')) {
      const rest = t.slice(7).trim();
      if (rest.startsWith('"')) {
        const m = rest.match(/"([^"]+)"/);
        return m ? m[1] : '';
      }
      const wm = rest.match(/^[A-Za-z0-9_.\/]+/);
      const w = wm ? wm[0] : '';
      return SPECIAL_IMPORTS.has(w) ? '!' : w;
    }
    return '';
  }
  function blankImports(text) {
    return text.split('\n').map(l => {
      const sp = importSpecOf(l);
      return (sp && sp !== '!') ? '' : l;
    }).join('\n');
  }
  function resolveImportFile(spec, fromDir, cliDir, cwd) {
    const cands = [];
    const bn = path.basename(spec);
    const pushC = p => { if (p && !cands.includes(p)) cands.push(p); };
    pushC(path.resolve(fromDir, spec));
    pushC(path.resolve(cwd, spec));
    if (cliDir) {
      pushC(path.resolve(cliDir, spec));
      pushC(path.join(cliDir, 'std', bn));
      pushC(path.join(cliDir, 'std', spec.replace(/^std\//, '')));
    }
    pushC(path.join(__dirname, '..', '..', 'std', bn));
    if (!spec.endsWith('.va')) {
      pushC(path.resolve(fromDir, spec + '.va'));
      pushC(path.resolve(cwd, spec + '.va'));
      if (cliDir) pushC(path.join(cliDir, 'std', spec + '.va'));
    }
    for (const c of cands) { if (isFile(c)) return c; }
    return '';
  }
  function collectImports(text, fromDir, cliDir, cwd, seen, depth, acc) {
    if (depth > 16) return;
    for (const l of text.split('\n')) {
      const sp = importSpecOf(l);
      if (!sp || sp === '!') continue;
      const key = fromDir + '|' + sp;
      if (seen.has(key)) continue;
      seen.add(key);
      const fp = resolveImportFile(sp, fromDir, cliDir, cwd);
      if (!fp) continue;
      let body;
      try { body = fs.readFileSync(fp, 'utf8'); } catch (_) { continue; }
      acc.push(body);
      collectImports(body, path.dirname(fp), cliDir, cwd, seen, depth + 1, acc);
    }
  }
  function buildCheckText(document, cli, cwd) {
    const text = document.getText();
    // Если есть модульный импорт с алиасом (`import "..." as lg` / `import mod as m`),
    // не вырезаем его — компилятор сам подхватит модуль и алиас относительно cwd.
    if (/^\s*import\s+.*\bas\s+[A-Za-z_][A-Za-z0-9_]*/m.test(text)) {
      return text;
    }
    const blanked = blankImports(text);
    const acc = [];
    const cliDir = cli ? path.dirname(cli) : '';
    collectImports(text, path.dirname(document.uri.fsPath), cliDir, cwd, new Set(), 0, acc);
    return acc.length ? blanked + '\n' + acc.join('\n') : blanked;
  }

  function runCheck(document) {
    const ws = vscode.workspace.getWorkspaceFolder(document.uri);
    const cwd = ws ? ws.uri.fsPath : path.dirname(document.uri.fsPath);
    const docDir = path.dirname(document.uri.fsPath);
    const candidates = [
      path.join(cwd, 'vira'),
      path.join(cwd, 'ct'),
      path.join(cwd, 'lang'),
      path.join(docDir, 'vira'),
      path.join(docDir, 'ct'),
      path.join(docDir, 'lang'),
      path.join(process.env.HOME || '', '.local', 'bin', 'vira'),
      path.join(process.env.HOME || '', '.local', 'bin', 'ct'),
      path.join(process.env.HOME || '', '.local', 'bin', 'lang')
    ];
    const cli = findLang(document.uri.fsPath) || candidates.find(p => p && isFile(p));
    const version = document.version;
    if (!cli) {
      trace('check skipped for ' + document.uri.fsPath + ': ./lang not found');
      diagnostics.delete(document.uri);
      return;
    }
    if (!document || document.isClosed) return;
    // Файлы-фрагменты (части компилятора, прелюдии и модули std) не имеют main()
    // и используют контекст родительской единицы трансляции — одиночный check
    // даёт на них ложные красные ошибки VA201/VA411.
    const normFp = (document.uri.fsPath || '').replace(/\\/g, '/');
    const isCompilerPart = /\/compiler\/[^/]+\.lang$/.test(normFp) && !/\/compiler\/langc\.lang$/.test(normFp);
    const isPreludePart = /\/runtime\/prelude\/[^/]+\.lang$/.test(normFp);
    const isStdModule = /\/std\/[^/]+\.va$/.test(normFp);
    if (isCompilerPart || isPreludePart || isStdModule) {
      diagnostics.delete(document.uri);
      return;
    }
    // Проверяем трансформированный текст во временном файле: импорты
    // разворачиваются в конец (строки документа не сдвигаются),
    // диагностика из хвоста отбрасывается в обработчике ниже.
    const checkText = buildCheckText(document, cli, cwd);
    if (!checkText || checkText.trim().length === 0) {
      diagnostics.delete(document.uri);
      return;
    }
    const tmpPath = path.join(require('os').tmpdir(), `vira_chk_${process.pid}_${Date.now()}.va`);
    try {
      fs.writeFileSync(tmpPath, checkText, 'utf8');
    } catch (_) {
      return;
    }
    trace('check start: ' + cli + ' check ' + tmpPath);
    cp.execFile(cli, ['check', tmpPath], { cwd }, (err, stdout, stderr) => {
      try { fs.unlinkSync(tmpPath); } catch (_) {}
      if (document.version !== version) {
        trace('check result ignored for ' + document.uri.fsPath + ': document changed during check');
        return;
      }
      const combined = String(stdout || '') + String(stderr || '');
      const rawLines = combined.split('\n').map(s => s.trim()).filter(Boolean);
      for (const raw of rawLines) trace('compiler: ' + raw);
      if (!err) {
        trace('check ok: ' + document.uri.fsPath + ' (0 diagnostics)');
        diagnostics.delete(document.uri);
        return;
      }
      const textLines = document.getText().split('\n');
      const diags = [];
      for (const raw of rawLines) {
        const isErr = /^VA\d{3}:/.test(raw) ||
          raw.indexOf('Error:') >= 0 ||
          raw.indexOf('Syntax error') >= 0 ||
          (raw.indexOf('Ошибка') >= 0 && raw.indexOf('строка') >= 0);
        if (!isErr) continue;
        const m = raw.match(/(?:at\s+line|line|строка)\s*(\d+)/i);
        let lineIdx = m ? parseInt(m[1], 10) - 1 : 0;
        if (lineIdx < 0) lineIdx = 0;
        // Строки за пределами документа — это хвост с импортами/прелюдией
        // в проверочном тексте, пользователю их не показываем.
        if (m && lineIdx >= textLines.length) continue;
        const lineText = textLines[lineIdx] || '';
        let startCol = 0;
        while (startCol < lineText.length && (lineText[startCol] === ' ' || lineText[startCol] === '\t')) startCol++;
        let endCol = lineText.length;
        if (endCol < startCol) endCol = startCol;
        let code = 'vira-error';
        const cm = raw.match(/^VA\d{3}/);
        if (cm) code = cm[0];
        if (raw.indexOf('undefined variable') >= 0) {
          const vm = raw.match(/undefined variable\s+([A-Za-z_][A-Za-z0-9_]*)/);
          if (vm) {
            const col = lineText.indexOf(vm[1]);
            if (col >= 0) {
              startCol = col;
              endCol = col + vm[1].length;
            }
          }
        }
        const diag = new vscode.Diagnostic(
          new vscode.Range(lineIdx, startCol, lineIdx, endCol),
          raw,
          vscode.DiagnosticSeverity.Error
        );
        diag.source = 'vira';
        diag.code = code;
        diags.push(diag);
        if (diags.length >= 100) break;
      }
      if (diags.length === 0) {
        const msg = (rawLines[0] || err.message || 'Ошибка компиляции');
        const diag = new vscode.Diagnostic(
          new vscode.Range(0, 0, 0, Math.min(1, (textLines[0] || '').length)),
          msg,
          vscode.DiagnosticSeverity.Error
        );
        diag.source = 'vira';
        diag.code = 'vira-error';
        diags.push(diag);
      }
      trace('check done: ' + document.uri.fsPath + ': ' + diags.length + ' diagnostic(s)');
      diagnostics.set(document.uri, diags);
    });
  }

  function checkDocument(document) {
    if (document.languageId !== 'langconc' || document.uri.scheme !== 'file') return;
    runCheck(document);
  }

  function scheduleCheck(document) {
    if (document.languageId !== 'langconc' || document.uri.scheme !== 'file') return;
    const key = document.uri.toString();
    if (timers.has(key)) clearTimeout(timers.get(key));
    timers.set(key, setTimeout(() => {
      timers.delete(key);
      runCheck(document);
    }, 250));
  }

  for (const doc of vscode.workspace.textDocuments) {
    checkDocument(doc);
  }

  const defProvider = vscode.languages.registerDefinitionProvider('langconc', {
    provideDefinition(document, position) {
      const range = document.getWordRangeAtPosition(position, /[A-Za-z_][A-Za-z0-9_]*/);
      if (!range) return null;
      const word = document.getText(range);
      const text = document.getText();
      const stdIdx = loadStdIndex();
      const q = qualAt(text, position.line, position.character);
      const importsD = scanStdImports(text, stdIdx);
      const rmodD = stdRealMod(importsD, q.mod);
      if (q.kind === 'member' && stdModKnown(stdIdx, rmodD)) {
        const m = stdFind(stdIdx, rmodD, q.mem);
        if (m) {
          return new vscode.Location(vscode.Uri.file(m.fspath), new vscode.Position(m.line, m.col));
        }
        return null;
      }
      if (q.kind === 'module') {
        const md = stdIdx.modules.find(x => x.name === rmodD);
        if (md) return new vscode.Location(vscode.Uri.file(md.fspath), new vscode.Position(md.line, md.col));
      }
      const lines = text.split('\n');
      const declRe = new RegExp(`\\b(class|struct|record|module|enum|interface)\\s+${word}\\b|\\b${word}\\s*(<[^>]*>)?\\s*\\(`);
      for (let i = 0; i < lines.length; i++) {
        if (declRe.test(lines[i])) {
          const col = Math.max(0, lines[i].indexOf(word));
          return new vscode.Location(document.uri, new vscode.Position(i, col));
        }
      }
      if (q.kind !== 'member') {
        const bare = stdFindBare(stdIdx, word);
        if (bare) {
          return new vscode.Location(vscode.Uri.file(bare.fspath), new vscode.Position(bare.line, bare.col));
        }
      }
      return null;
    }
  });

  const renameProvider = vscode.languages.registerRenameProvider('langconc', {
    provideRenameEdits(document, position, newName) {
      const range = document.getWordRangeAtPosition(position, /[A-Za-z_][A-Za-z0-9_]*/);
      if (!range) return null;
      const word = document.getText(range);
      const edit = new vscode.WorkspaceEdit();
      const lines = document.getText().split('\n');
      const re = new RegExp(`\\b${word}\\b`, 'g');
      for (let i = 0; i < lines.length; i++) {
        let m;
        while ((m = re.exec(lines[i])) !== null) {
          edit.replace(document.uri, new vscode.Range(i, m.index, i, m.index + word.length), newName);
        }
      }
      return edit;
    }
  });

  const fmtProvider = vscode.languages.registerDocumentFormattingEditProvider('langconc', {
    provideDocumentFormattingEdits(document) {
      const formatted = runViraRuffFormat(document.getText());
      if (formatted === null || formatted === document.getText()) return [];
      const fullRange = new vscode.Range(0, 0, document.lineCount, 0);
      return [vscode.TextEdit.replace(fullRange, formatted)];
    }
  });

  context.subscriptions.push(
    provider,
    hover,
    defProvider,
    renameProvider,
    fmtProvider,
    diagnostics,
    vscode.workspace.onDidOpenTextDocument(checkDocument),
    vscode.workspace.onDidSaveTextDocument(checkDocument),
    vscode.workspace.onDidChangeTextDocument(e => scheduleCheck(e.document)),
    vscode.workspace.onDidCloseTextDocument(doc => diagnostics.delete(doc.uri))
  );
}

function findViraRuff() {
  const cfg = vscode.workspace.getConfiguration("vira").get("ruffPath") || "";
  if (cfg && fs.existsSync(cfg)) return cfg;
  const localRuff = path.join(process.env.HOME || "", ".local", "bin", "vira-ruff");
  if (fs.existsSync(localRuff)) return localRuff;
  return "vira-ruff";
}

function runViraRuffFormat(text) {
  const ruff = findViraRuff();
  const tmp = path.join(require("os").tmpdir(), `vira_ruff_${process.pid}_${Date.now()}.va`);
  try {
    fs.writeFileSync(tmp, text, "utf8");
    cp.execFileSync(ruff, ["format", tmp], { encoding: "utf8" });
    const out = fs.readFileSync(tmp, "utf8");
    fs.unlinkSync(tmp);
    return out;
  } catch (_) {
    try { fs.unlinkSync(tmp); } catch (__) {}
    return null;
  }
}

function runViraRuffCheck(doc, ruffDiags, fix) {
  if (!doc || doc.languageId !== "langconc") return;
  const ruff = findViraRuff();
  const tmp = path.join(require("os").tmpdir(), `vira_ruff_chk_${process.pid}_${Date.now()}.va`);
  let stdout = "";
  try {
    fs.writeFileSync(tmp, doc.getText(), "utf8");
    const args = fix ? ["check", "--fix", tmp] : ["check", tmp];
    try {
      stdout = cp.execFileSync(ruff, args, { encoding: "utf8" });
    } catch (err) {
      stdout = (err && err.stdout) ? String(err.stdout) : "";
    }
    if (fix) {
      const fixed = fs.readFileSync(tmp, "utf8");
      if (fixed !== doc.getText()) {
        const edit = new vscode.WorkspaceEdit();
        edit.replace(doc.uri, new vscode.Range(0, 0, doc.lineCount, 0), fixed);
        vscode.workspace.applyEdit(edit);
      }
    }
  } catch (_) {
    // ignore
  } finally {
    try { fs.unlinkSync(tmp); } catch (__) {}
  }

  const clean = stdout.replace(/\x1b\[[0-9;]*m/g, "");
  const diags = [];
  for (const line of clean.split("\n")) {
    const m = /^.*?:(\d+):(\d+):\s+(VEP\d+)\s+(.+)$/.exec(line.trim());
    if (!m) continue;
    const ln = Math.max(0, parseInt(m[1], 10) - 1);
    const col = Math.max(0, parseInt(m[2], 10) - 1);
    const code = m[3];
    const msg = m[4];
    const sev = code.startsWith("VEP2") ? vscode.DiagnosticSeverity.Warning : vscode.DiagnosticSeverity.Information;
    const range = new vscode.Range(ln, col, ln, col + 1);
    const d = new vscode.Diagnostic(range, `${code}: ${msg}`, sev);
    d.source = "vira-ruff";
    d.code = code;
    diags.push(d);
  }
  ruffDiags.set(doc.uri, diags);
  return diags.length;
}

function activate(context) {
  channel = vscode.window.createOutputChannel("Vira");
  context.subscriptions.push(channel);
  activateLangconc(context);

  const ruffDiags = vscode.languages.createDiagnosticCollection("vira-ruff");
  context.subscriptions.push(ruffDiags);
  context.subscriptions.push(
    vscode.workspace.onDidOpenTextDocument((doc) => runViraRuffCheck(doc, ruffDiags, false)),
    vscode.workspace.onDidSaveTextDocument((doc) => runViraRuffCheck(doc, ruffDiags, false)),
    vscode.workspace.onDidCloseTextDocument((doc) => ruffDiags.delete(doc.uri))
  );
  for (const doc of vscode.workspace.textDocuments) {
    runViraRuffCheck(doc, ruffDiags, false);
  }

  context.subscriptions.push(
    vscode.languages.registerCodeLensProvider({ language: "markdown" }, new ViraCodeLensProvider())
  );
  context.subscriptions.push(
    vscode.commands.registerCommand("vira.runBlock", async (arg) => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      const line = arg && arg.line ? arg.line : editor.selection.active.line + 1;
      await runBook(["--line", String(line)]);
    }),
    vscode.commands.registerCommand("vira.bookCheck", async () => { await runBook([]); }),
    vscode.commands.registerCommand("vira.bookWrite", async () => { await runBook(["--write"]); }),
    vscode.commands.registerCommand("viraRuff.formatDocument", async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      const formatted = runViraRuffFormat(editor.document.getText());
      if (formatted === null) {
        vscode.window.showErrorMessage("vira-ruff не найден (~/.local/bin/vira-ruff)");
        return;
      }
      if (formatted !== editor.document.getText()) {
        await editor.edit((eb) => {
          eb.replace(new vscode.Range(0, 0, editor.document.lineCount, 0), formatted);
        });
      }
      runViraRuffCheck(editor.document, ruffDiags, false);
      vscode.window.setStatusBarMessage("Vira Ruff: документ отформатирован", 2500);
    }),
    vscode.commands.registerCommand("viraRuff.fixDocument", async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      const left = runViraRuffCheck(editor.document, ruffDiags, true);
      vscode.window.setStatusBarMessage(`Vira Ruff: автофикс применён (осталось замечаний: ${left || 0})`, 3000);
    }),
    vscode.commands.registerCommand("viraRuff.checkDocument", async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) return;
      const cnt = runViraRuffCheck(editor.document, ruffDiags, false);
      vscode.window.setStatusBarMessage(`Vira Ruff: найдено замечаний — ${cnt || 0}`, 3000);
    })
  );

  // Native notebook kernel: a controller for the built-in
  // `jupyter-notebook` type. VSCode shows it in Select Kernel as
  // "Vira"; executing a cell runs ./lang, not a Jupyter kernel.
  if (vscode.notebooks && vscode.notebooks.createNotebookController) {
    const controller = vscode.notebooks.createNotebookController(
      "vira",
      "jupyter-notebook",
      "Vira",
      executeCells
    );
    controller.supportedLanguages = NB_LANGS;
    controller.description = "Run Vira cells with ./lang (no Python, no Jupyter kernel)";
    controller.detail = "Vira compiler (.lang/.va), executed natively";
    controller.supportsExecutionOrder = true;
    controller.interruptHandler = () => {
      if (activeChild) {
        try { activeChild.kill(); } catch (e) { /* ignore */ }
      }
    };
    context.subscriptions.push(controller);
    for (const nb of vscode.workspace.notebookDocuments || []) {
      applyAffinity(controller, nb);
    }
    context.subscriptions.push(
      vscode.workspace.onDidOpenNotebookDocument((nb) => { applyAffinity(controller, nb); })
    );
  }
}

function deactivate() {}

module.exports = { activate, deactivate, findLang, isViraNotebook };
