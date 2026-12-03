const vscode = require('vscode');
const cp = require('child_process');
const fs = require('fs');
const path = require('path');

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
  ['import', 'Импорт модуля: import "module.lang";']
];

const TYPES = [
  ['void', 'Пустой тип возврата функции'],
  ['bool', 'Логический тип (true/false, i1)'],
  ['i1', '1-битное логическое значение'],
  ['int', 'Целый тип (32 бита)'],
  ['i8', 'Знаковое целое 8 бит'],
  ['i16', 'Знаковое целое 16 бит'],
  ['i24', 'Знаковое целое 24 бита'],
  ['i32', 'Знаковое целое 32 бита'],
  ['i48', 'Знаковое целое 48 бит'],
  ['i64', 'Знаковое целое 64 бита'],
  ['i96', 'Знаковое целое 96 бит'],
  ['i128', 'Знаковое целое 128 бит'],
  ['bi', 'Большое целое произвольной точности (BigInt)'],
  ['float', '32-битное число с плавающей точкой'],
  ['double', '64-битное число с плавающей точкой'],
  ['decimal', 'Десятичное число (i128-мантисса + scale)'],
  ['bdecimal', 'Повышенная точность (80-bit extended x86_fp80)'],
  ['char', 'Символ (i8)'],
  ['str', 'Строка (C-строка ptr)'],
  ['string', 'Строковый тип (эквивалент str)'],
  ['ptr', 'Нетипизированный указатель'],
  ['dyn', 'Динамический тегированный тип или массив dyn T[]'],
  ['list', 'Динамический список list<T> / list'],
  ['dict', 'Словарь dict<K, V>'],
  ['object', 'Универсальный тегированный тип (i32, str, f64, bool, bi)'],
  ['any', 'Универсальный тегированный тип (синоним object)'],
  ['Thread', 'Поток ОС (pthread): Thread(fn), .start(), .join()'],
  ['HttpClient', 'HTTP/HTTPS клиент в стиле C#: new HttpClient(), .set_header(), .get(), .post()'],
  ['HttpResponse', 'HTTP-ответ: .status, .ok, .body, .headers'],
  ['TcpListener', 'TCP-сервер: new TcpListener(port), .start(), .accept(), .stop()'],
  ['TcpClient', 'TCP-клиент: new TcpClient(host, port), .send(), .recv(), .close()'],
  ['UdpClient', 'UDP-клиент/сервер: new UdpClient(port?), .send_to(ip, port, msg), .recv(), .close()'],
  ['var_type', 'Одноразовый статический вывод типа по инициализатору'],
  ['var_int', 'Статический целочисленный вывод (var_type -> int)'],
  ['var_dyn_type', 'Динамически изменяемый тегированный тип'],
  ['var_dyn_int', 'Динамический тегированный целочисленный тип']
];

const BUILTINS = [
  ['print', 'print(${1:val})', 'Вывод значений в stdout (printf)'],
  ['read', 'read(${1:x})', 'Ввод значений из stdin (поддерживает i32, i64, bi, double, str)'],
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
  ['typeof', 'typeof(${1:val})', 'Тип значения как строка (или typeof(x).name)'],
  ['sizeof', 'sizeof(${1:type})', 'Размер типа в байтах'],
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
  ['target', 'target()', 'Получить значение слабой ссылки weak']
];

const DOCS = new Map([
  ...KEYWORDS,
  ...TYPES,
  ...BUILTINS.map(([name, , doc]) => [name, doc])
]);

function activate(context) {
  const provider = vscode.languages.registerCompletionItemProvider(
    'langconc',
    {
      provideCompletionItems(document) {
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

        // Символы из текущего файла (функции, структуры, классы)
        const text = document.getText();
        const seen = new Set(DOCS.keys());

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
    }
  );

  const hover = vscode.languages.registerHoverProvider('langconc', {
    provideHover(document, position) {
      const range = document.getWordRangeAtPosition(position);
      if (!range) return undefined;
      const word = document.getText(range);
      const doc = DOCS.get(word);
      if (!doc) return undefined;
      return new vscode.Hover(`**${word}** — ${doc}`);
    }
  });

  const diagnostics = vscode.languages.createDiagnosticCollection('langconc');
  const timers = new Map();

  function runCheck(document, targetPath) {
    const ws = vscode.workspace.getWorkspaceFolder(document.uri);
    const cwd = ws ? ws.uri.fsPath : path.dirname(document.uri.fsPath);
    const candidates = [
      path.join(cwd, 'vira'),
      path.join(cwd, 'ct'),
      path.join(cwd, 'lang'),
      path.join(path.dirname(document.uri.fsPath), 'vira'),
      path.join(path.dirname(document.uri.fsPath), 'ct'),
      path.join(path.dirname(document.uri.fsPath), 'lang'),
      path.join(process.env.HOME || '', '.local', 'bin', 'vira'),
      path.join(process.env.HOME || '', '.local', 'bin', 'ct'),
      path.join(process.env.HOME || '', '.local', 'bin', 'lang')
    ];
    const cli = candidates.find(p => p && fs.existsSync(p));
    if (!cli) {
      diagnostics.delete(document.uri);
      return;
    }
    cp.execFile(cli, ['check', targetPath], { cwd }, (err, stdout, stderr) => {
      if (targetPath !== document.uri.fsPath) {
        try { fs.unlinkSync(targetPath); } catch (_) {}
      }
      if (!err) {
        diagnostics.delete(document.uri);
        return;
      }
      const msg = (stderr || stdout || err.message || 'Ошибка компиляции').trim();
      const lines = msg.split('\n').filter(Boolean);
      const diags = [];
      for (const line of lines.slice(0, 5)) {
        const m = line.match(/строка\s+(\d+)/i) || line.match(/line\s+(\d+)/i);
        const lineIdx = m ? Math.max(0, parseInt(m[1], 10) - 1) : 0;
        const range = document.lineAt(Math.min(lineIdx, Math.max(0, document.lineCount - 1))).range;
        diags.push(new vscode.Diagnostic(range, line, vscode.DiagnosticSeverity.Error));
      }
      diagnostics.set(document.uri, diags);
    });
  }

  function checkDocument(document) {
    if (document.languageId !== 'langconc' || document.uri.scheme !== 'file') return;
    runCheck(document, document.uri.fsPath);
  }

  function scheduleCheck(document) {
    if (document.languageId !== 'langconc' || document.uri.scheme !== 'file') return;
    const key = document.uri.toString();
    if (timers.has(key)) clearTimeout(timers.get(key));
    timers.set(key, setTimeout(() => {
      timers.delete(key);
      const tmp = path.join(require('os').tmpdir(), `ct_chk_${process.pid}_${Date.now()}.ce`);
      try {
        fs.writeFileSync(tmp, document.getText(), 'utf8');
        runCheck(document, tmp);
      } catch (_) {
        checkDocument(document);
      }
    }, 250));
  }

  for (const doc of vscode.workspace.textDocuments) {
    checkDocument(doc);
  }

  context.subscriptions.push(
    provider,
    hover,
    diagnostics,
    vscode.workspace.onDidOpenTextDocument(checkDocument),
    vscode.workspace.onDidSaveTextDocument(checkDocument),
    vscode.workspace.onDidChangeTextDocument(e => scheduleCheck(e.document)),
    vscode.workspace.onDidCloseTextDocument(doc => diagnostics.delete(doc.uri))
  );
}

function deactivate() {}

module.exports = { activate, deactivate };
