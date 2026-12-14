#!/usr/bin/env bash
# tools/build_site.sh — сборка статического сайта документации (учебник + олимпиадник + вики): bash + awk + pandoc.
# Вход:  BOOK_SRC (каталог docs/ репозитория, по умолчанию ../docs относительно скрипта),
#        WIKI_DIR (чекаут вики, по умолчанию ./wiki; нет каталога — вики пропускается),
#        OUT (по умолчанию _site), PANDOC (по умолчанию pandoc из PATH).
# Выход: _site/ с главной, главами книги, приложениями, olymp/ и wiki/.
set -eu

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SITE_TEMPLATES="$SCRIPT_DIR/site"
BOOK_SRC="${BOOK_SRC:-$SCRIPT_DIR/../docs}"
WIKI_DIR="${WIKI_DIR:-wiki}"
OUT="${OUT:-_site}"
PANDOC_BIN="${PANDOC:-pandoc}"
PLAY_API_URL="${PLAY_API_URL:-/api/run}"
GH_BLOB='https://github.com/vadisarychev1514-pixel/Vira/blob/main/docs/'

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT/book" "$OUT/olymp"
[ -d "$WIKI_DIR" ] && mkdir -p "$OUT/wiki"

# ---------- утилиты ----------

# Процент-кодирование строки для URL (побайтово, UTF-8).
urlquote() {
    local s="$1" out="" c h
    while [ -n "$s" ]; do
        c="${s:0:1}"
        case "$c" in
            [A-Za-z0-9._~-]) out="$out$c" ;;
            *)
                printf -v h '%%%02X' "'$c"
                out="$out$h"
                ;;
        esac
        s="${s:1}"
    done
    printf '%s' "$out"
}

# Первый заголовок H1 в markdown-файле (без "# "), или запасное имя.
title_of() {
    local f="$1" t
    t="$(grep -m1 '^# ' "$f" 2>/dev/null | sed 's/^# //; s/[[:space:]]*$//' || true)"
    [ -n "$t" ] && printf '%s' "$t" || basename "$f" .md
}

# Разбить markdown по заголовкам-маркерам (как split_sections в старом билдере):
# split_sections <in> <marker('^# '|'^## ')> <outdir>
# Пишет <outdir>/secNN.md (тела секций без строки заголовка) и <outdir>/titles.tsv.
split_sections() {
    local infile="$1" marker="$2" outdir="$3"
    mkdir -p "$outdir"
    awk -v marker="$marker" -v outdir="$outdir" '
        function flush(   fn) {
            if (nsec > 0) {
                fn = sprintf("%s/sec%02d.md", outdir, nsec)
                printf "%s", buf > fn
                close(fn)
                printf "%s\t%s\n", title, fn >> (outdir "/titles.tsv")
            }
        }
        function lstrip(s,   t, c) { t = s; while (length(t) > 0) { c = substr(t, 1, 1); if (c == " " || c == "\t") t = substr(t, 2); else break } return t }
        BEGIN { fence = 0; nsec = 0; buf = ""; title = ""; have = 0 }
        {
            line = $0
            is_head = 0
            if (!fence) {
                if (marker == "^# " && line ~ /^# /) is_head = 1
                if (marker == "^## " && line ~ /^## /) is_head = 1
            }
            if (is_head) {
                if (have) { nsec++; flush() }
                title = substr(line, ((marker == "^# ") ? 2 : 3) + 1)
                buf = ""
                have = 1
            } else {
                buf = buf line "\n"
            }
            if (substr(lstrip(line), 1, 3) == "```") fence = !fence
        }
        END { if (have) { nsec++; flush() } }
    ' "$infile"
}

render_md() { # <in.md> <out.html>
    "$PANDOC_BIN" -f markdown-tex_math_dollars-tex_math_single_backslash-smart-raw_tex -t html5 "$1" > "$2"
}

# Литеральная замена всех вхождений плейсхолдера содержимым файла-замены
# (bash ${var//pat/rep} трактует '&' в rep особым образом — заменять только так).
subph() { # <template> <placeholder> <replacement-file> <out>
    awk -v ph="$2" -v repfile="$3" -v infile="$1" -v outfile="$4" '
        BEGIN {
            rep = ""
            while ((getline l < repfile) > 0) rep = rep l "\n"
            close(repfile)
            if (length(rep) > 0 && substr(rep, length(rep), 1) == "\n") rep = substr(rep, 1, length(rep) - 1)
            buf = ""
            while ((getline l < infile) > 0) buf = buf l "\n"
            close(infile)
            out = ""
            while (length(buf) > 0) {
                i = index(buf, ph)
                if (i == 0) { out = out buf; break }
                out = out substr(buf, 1, i - 1) rep
                buf = substr(buf, i + length(ph))
            }
            printf "%s", out > outfile
            close(outfile)
        }'
}


# Переписать href="X.md[.#..]" в href="PREFIXX.html[.#..]" (fix_links).
fix_links() { # <in.html> <out.html> <prefix>
    awk -v infile="$1" -v outfile="$2" -v prefix="$3" '
        BEGIN {
            buf = ""
            while ((getline line < infile) > 0) buf = buf line "\n"
            close(infile)
            rest = buf; out = ""
            while (length(rest) > 0) {
                i1 = index(rest, "href=\"")
                if (i1 == 0) { out = out rest; break }
                out = out substr(rest, 1, i1 + 5)
                rest = substr(rest, i1 + 6)
                q = index(rest, "\"")
                if (q == 0) { out = out rest; break }
                val = substr(rest, 1, q - 1)
                rest = substr(rest, q)
                newval = val
                # имя без / " # в начале, затем .md и необязательный #фрагмент
                if (match(val, /^[^"#\/]+\.md(#.*)?$/)) {
                    s = val
                    sub(/\.md(#.*)?$/, "", s)
                    frag = substr(val, length(s) + 4)
                    newval = prefix s ".html" frag
                }
                out = out newval
            }
            printf "%s", out > outfile
            close(outfile)
        }
    '
}

# Списки-ссылки → карточки (mark_cards), как в старом билдере (для вики).
mark_cards() { # <in.html> <out.html>
    awk -v infile="$1" -v outfile="$2" '
        function trim(s,   c) {
            while (length(s) > 0) { c = substr(s, 1, 1); if (c == " " || c == "\t" || c == "\n" || c == "\r") s = substr(s, 2); else break }
            while (length(s) > 0) { c = substr(s, length(s), 1); if (c == " " || c == "\t" || c == "\n" || c == "\r") s = substr(s, 1, length(s) - 1); else break }
            return s
        }
        BEGIN {
            buf = ""
            while ((getline line < infile) > 0) buf = buf line "\n"
            close(infile)
            rest = buf; out = ""
            while (length(rest) > 0) {
                iu = index(rest, "<ul>"); io = index(rest, "<ol>")
                if (iu == 0) start = io; else if (io == 0) start = iu; else start = (iu < io ? iu : io)
                if (start == 0) { out = out rest; break }
                tag = (substr(rest, start, 4) == "<ul>") ? "ul" : "ol"
                openlen = 4
                after = substr(rest, start + openlen)
                close_tok = "</" tag ">"
                ci = index(after, close_tok)
                if (ci == 0) { out = out rest; break }
                inner = substr(after, 1, ci - 1)
                out = out substr(rest, 1, start - 1)
                done = 0
                if (!(inner ~ /<ul|<ol|<span/)) {
                    # разрезать на <li>...</li>
                    items = ""
                    tmp = inner; ok = 1; count = 0
                    while (length(tmp) > 0) {
                        li1 = index(tmp, "<li>")
                        if (li1 == 0) { if (trim(tmp) != "") ok = 0; break }
                        if (trim(substr(tmp, 1, li1 - 1)) != "") ok = 0
                        tmp = substr(tmp, li1 + 4)
                        li2 = index(tmp, "</li>")
                        if (li2 == 0) { ok = 0; break }
                        item = trim(substr(tmp, 1, li2 - 1))
                        tmp = substr(tmp, li2 + 5)
                        count++
                        # <a href="H">LABEL</a>
                        if (substr(item, 1, 9) != "<a href=\"") { ok = 0; break }
                        q = index(item, "\"")
                        href = substr(item, 10, q - 10)
                        labrest = substr(item, q + 1)
                        if (substr(labrest, 1, 1) != ">") { ok = 0; break }
                        labrest = substr(labrest, 2)
                        if (substr(labrest, length(labrest) - 3) != "</a>") { ok = 0; break }
                        label = substr(labrest, 1, length(labrest) - 4)
                        num = ""
                        if (match(href, /^[0-9]+/)) num = sprintf("%02d", substr(href, RSTART, RLENGTH) + 0)
                        card = "<a href=\"" href "\">"
                        if (num != "") card = card "<span class=\"num\">" num "</span>"
                        card = card "<span class=\"tt\">" label "</span></a>"
                        items = items "<li>" card "</li>"
                    }
                    if (ok && count > 0) {
                        out = out "<" tag " class=\"cards\">" items "</" tag ">"
                        done = 1
                    }
                }
                if (!done) out = out "<" tag ">" inner close_tok
                rest = substr(after, ci + length(close_tok))
            }
            printf "%s", out > outfile
            close(outfile)
        }
    '
}

# Спец-ссылки книги (ДОКУМЕНТАЦИЯ/ПРЕЛЮДИЯ) на GitHub-blob — до общего fix_links.
fix_book_special() { # <in.html> <out.html>
    local f="$1" name q
    cp "$f" "$2"
    sed -i 's|href="УЧЕБНИК\.md|href="index.html|g' "$2"
    for name in 'ДОКУМЕНТАЦИЯ' 'ПРЕЛЮДИЯ_1864'; do
        q="$(urlquote "$name")"
        sed -i "s|href=\"${name}\.md|href=\"${GH_BLOB}${q}.md|g" "$2"
    done
    sed -i 's|href="\.\./|href="https://github.com/vadisarychev1514-pixel/Vira/blob/main/|g' "$2"
}

add_runners() { # <in.html> <out.html>
    awk -v infile="$1" -v outfile="$2" '
        function is_vira_lang(l,   x) {
            x = tolower(l)
            return (x == "va" || x == "vira" || x == "lang")
        }
        function wrap(code) {
            return "<div class=\"code-run\" data-kind=\"vira\">" \
                   "<div class=\"code-bar\"><span class=\"code-lang\">Vira</span>" \
                   "<button class=\"run-btn\" type=\"button\">▶ Запустить</button></div>" \
                   "<pre><code>" code "</code></pre>" \
                   "<pre class=\"code-src\">" code "</pre></div>"
        }
        BEGIN {
            buf = ""
            while ((getline line < infile) > 0) buf = buf line "\n"
            close(infile)
            rest = buf; out = ""
            while (length(rest) > 0) {
                i1 = index(rest, "<pre")
                if (i1 == 0) { out = out rest; break }
                out = out substr(rest, 1, i1 - 1)
                rest = substr(rest, i1)
                # конец открывающего тега <pre ...>
                gt = index(rest, ">")
                if (gt == 0) { out = out rest; break }
                pretag = substr(rest, 1, gt)
                after = substr(rest, gt + 1)
                lang = ""
                codestart = 0
                if (substr(after, 1, 6) == "<code>") {
                    codestart = gt + 7
                    if (pretag ~ /class="[^"]*"/) {
                        q1 = index(pretag, "class=\"") + 7
                        q2 = index(substr(pretag, q1), "\"")
                        lang = substr(pretag, q1, q2 - 1)
                    }
                } else if (substr(after, 1, 6) == "<code ") {
                    # <pre><code class="language-X"> (формат python-markdown, на всякий случай)
                    q1 = index(after, "class=\"language-") + 16
                    q2 = index(substr(after, q1), "\"")
                    lang = substr(after, q1, q2 - 1)
                    codestart = gt + index(after, ">") + 1
                }
                if (codestart == 0) { out = out pretag; rest = after; continue }
                tail = substr(rest, codestart)
                ci = index(tail, "</code></pre>")
                if (ci == 0) { out = out rest; break }
                code = substr(tail, 1, ci - 1)
                chunk = substr(rest, 1, codestart + ci + 12 - 1)
                use = 0
                if (is_vira_lang(lang)) use = 1
                else if (lang == "" && code ~ /(^|[^A-Za-z0-9_])(int|i32|i64|void)[ \t]+main[ \t]*\(/) use = 1
                out = out (use ? wrap(code) : chunk)
                rest = substr(rest, codestart + ci + 12)
            }
            printf "%s", out > outfile
            close(outfile)
        }
    '
}

# Относительные ссылки от корня сайта (book/, olymp/, wiki/, index.html) -> от каталога страницы.
fix_relative() { # <in.html> <out.html> <depth>
    if [ "$3" -eq 0 ]; then cp "$1" "$2"; return; fi
    awk -v infile="$1" -v outfile="$2" -v depth="$3" '
        BEGIN {
            pref = ""
            for (d = 0; d < depth; d++) pref = pref "../"
            buf = ""
            while ((getline line < infile) > 0) buf = buf line "\n"
            close(infile)
            rest = buf; out = ""
            while (length(rest) > 0) {
                i1 = index(rest, "href=\"")
                if (i1 == 0) { out = out rest; break }
                out = out substr(rest, 1, i1 + 5)
                rest = substr(rest, i1 + 6)
                q = index(rest, "\"")
                if (q == 0) { out = out rest; break }
                val = substr(rest, 1, q - 1)
                rest = substr(rest, q)
                if (val ~ /^(book\/|olymp\/|wiki\/|index\.html)/) val = pref val
                out = out val
            }
            printf "%s", out > outfile
            close(outfile)
        }'
}

# Вики-ссылки [[Заголовок|Страница]] и [[Заголовок]] -> markdown [текст](страница.md) по карте заголовков.
wiki_convert() { # <in.md> <out.md>
    awk -v mapfile="$TMP/wiki_map.tsv" -v infile="$1" -v outfile="$2" '
        BEGIN {
            while ((getline l < mapfile) > 0) {
                t = index(l, "\t")
                if (t > 0) map[substr(l, 1, t - 1)] = substr(l, t + 1)
            }
            close(mapfile)
            out = ""
            while ((getline line < infile) > 0) {
                rest = line; buf = ""
                while (length(rest) > 0) {
                    i1 = index(rest, "[[")
                    if (i1 == 0) { buf = buf rest; break }
                    j = index(substr(rest, i1 + 2), "]]")
                    if (j == 0) { buf = buf rest; break }
                    inner = substr(rest, i1 + 2, j - 1)
                    buf = buf substr(rest, 1, i1 - 1)
                    p = index(inner, "|")
                    if (p > 0) {
                        text = substr(inner, 1, p - 1); dest = substr(inner, p + 1)
                    } else {
                        text = inner; dest = (inner in map) ? map[inner] : inner
                    }
                    buf = buf "[" text "](" dest ".md)"
                    rest = substr(rest, i1 + 2 + j + 1)
                }
                out = out buf "\n"
            }
            printf "%s", out > outfile
            close(outfile)
        }'
}

cards_html() { # строки <li>... уже готовы вперемешку — собирает <ul class="cards">
    printf '<ul class="cards">%s</ul>' "$1"
}

# ---------- книга: разбор на части/главы/приложения ----------
split_sections "$BOOK_SRC/УЧЕБНИК.md" '^# ' "$TMP/tops"
CHAP_SLUGS=(); CHAP_TITLES=(); CHAP_FILES=(); CHAP_KICKERS=()
APP_SLUGS=(); APP_TITLES=(); APP_FILES=()
TOC=""
FRONT_FRAG=""
PARTS_COUNT=0; CHAPTERS_COUNT=0

# первая секция (не «Содержание») => фронтиспис
FIRST=1
while IFS="$(printf '\t')" read -r stitle sfile; do
    [ "$stitle" = 'Содержание' ] && continue
    if [ $FIRST -eq 1 ]; then
        FIRST=0
        render_md "$sfile" "$TMP/front.html"
        FRONT_FRAG="$TMP/front.html"
        continue
    fi
    case "$stitle" in
        'Часть'*)
            PARTS_COUNT=$((PARTS_COUNT+1))
            roman='?'
            rest="${stitle#Часть}"
            rest="$(printf '%s' "$rest" | sed 's/^[[:space:]]*//')"
            case "$rest" in
                III*) roman='III' ;;
                II*) roman='II' ;;
                IV*) roman='IV' ;;
                I*) roman='I' ;;
                V*) roman='V' ;;
            esac
            mkdir -p "$TMP/partbody"
            split_sections "$sfile" '^## ' "$TMP/partbody/p$PARTS_COUNT"
            TOC="${TOC}<h2 id=\"book\">${stitle}</h2><ul class=\"cards\">"
            while IFS="$(printf '\t')" read -r ctitle cfile; do
                case "$ctitle" in
                    'Глава'*)
                        crest="${ctitle#Глава}"
                        crest="$(printf '%s' "$crest" | sed 's/^[[:space:]]*//')"
                        numstr="$(printf '%s' "$crest" | sed 's/[^0-9].*$//')"
                        [ -n "$numstr" ] || continue
                        num=$((10#$numstr))
                        slug="$(printf 'c%02d' "$num")"
                        render_md "$cfile" "$TMP/chap_${slug}.html"
                        CHAP_SLUGS+=("book/${slug}.html")
                        CHAP_TITLES+=("$ctitle")
                        CHAP_FILES+=("$TMP/chap_${slug}.html")
                        CHAP_KICKERS+=("Учебник · Часть $roman")
                        CHAPTERS_COUNT=$((CHAPTERS_COUNT+1))
                        lab="${ctitle#*. }"
                        TOC="${TOC}<li><a href=\"book/${slug}.html\"><span class=\"num\">Глава $(printf '%02d' "$num")</span><span class=\"tt\">${lab}</span></a></li>"
                        ;;
                esac
            done < "$TMP/partbody/p$PARTS_COUNT/titles.tsv"
            TOC="${TOC}</ul>"
            ;;
        'Приложение'*)
            arest="${stitle#Приложение}"
            arest="$(printf '%s' "$arest" | sed 's/^[[:space:]]*//')"
            b2="$(LC_ALL=C printf '%s' "$arest" | head -c 2)"
            case "$b2" in
                $'\xd0\x90') s='a' ;; $'\xd0\x91') s='b' ;; $'\xd0\x92') s='v' ;;
                $'\xd0\x93') s='g' ;; $'\xd0\x94') s='d' ;; $'\xd0\x95') s='e' ;;
                $'\xd0\x96') s='zh' ;; *) s='x' ;;
            esac
            render_md "$sfile" "$TMP/app_${s}.html"
            APP_SLUGS+=("book/app-${s}.html")
            APP_TITLES+=("$stitle")
            APP_FILES+=("$TMP/app_${s}.html")
            ;;
    esac
done < "$TMP/tops/titles.tsv"

if [ ${#APP_SLUGS[@]} -gt 0 ]; then
    TOC="${TOC}<h2>Приложения</h2><ul class=\"cards\">"
    ai=0
    while [ $ai -lt ${#APP_SLUGS[@]} ]; do
        lab="${APP_TITLES[$ai]#*. }"
        TOC="${TOC}<li><a href=\"${APP_SLUGS[$ai]}\"><span class=\"num\">Приложение</span><span class=\"tt\">${lab}</span></a></li>"
        ai=$((ai+1))
    done
    TOC="${TOC}</ul>"
fi

# ---------- олимпиадник ----------
OLYMP_SLUGS=(); OLYMP_TITLES=(); OLYMP_FILES=()
for f in "$BOOK_SRC"/olymp/*.md; do
    [ -e "$f" ] || continue
    stem="$(basename "$f" .md)"
    title="$(title_of "$f")"
    sed '1{/^# /d}' "$f" > "$TMP/olymp_body.md"
    render_md "$TMP/olymp_body.md" "$TMP/olymp_raw.html"
    fix_links "$TMP/olymp_raw.html" "$TMP/olymp_fix.html" 'olymp/'
    add_runners "$TMP/olymp_fix.html" "$TMP/olymp_${stem}.html" 
    OLYMP_SLUGS+=("olymp/${stem}.html")
    OLYMP_TITLES+=("$title")
    OLYMP_FILES+=("$TMP/olymp_${stem}.html")
done

# ---------- вики ----------
WIKI_SLUGS=(); WIKI_TITLES=(); WIKI_FILES=()
if [ -d "$WIKI_DIR" ]; then
    : > "$TMP/wiki_map.tsv"
    for f in "$WIKI_DIR"/*.md; do
        [ -e "$f" ] || continue
        base="$(basename "$f")"
        case "$base" in _*) continue ;; esac
        stem="${base%.md}"
        [ "$base" = 'Home.md' ] && stem='index'
        printf '%s\t%s\n' "$(title_of "$f")" "$stem" >> "$TMP/wiki_map.tsv"
    done
    for f in "$WIKI_DIR"/*.md; do
        [ -e "$f" ] || continue
        base="$(basename "$f")"
        case "$base" in _*) continue ;; esac
        stem="${base%.md}"
        [ "$base" = 'Home.md' ] && stem='index'
        title="$(title_of "$f")"
        wiki_convert "$f" "$TMP/wiki_body.md"
        render_md "$TMP/wiki_body.md" "$TMP/wiki_raw.html"
        mark_cards "$TMP/wiki_raw.html" "$TMP/wiki_cards.html"
        fix_links "$TMP/wiki_cards.html" "$TMP/wiki_fix.html" 'wiki/'
        add_runners "$TMP/wiki_fix.html" "$TMP/wiki_${stem}.html" 
        WIKI_SLUGS+=("wiki/${stem}.html")
        WIKI_TITLES+=("$title")
        WIKI_FILES+=("$TMP/wiki_${stem}.html")
    done
fi

# ---------- главная страница ----------
HOME_BODY="$TMP/home.html"
{
    printf '%s\n' '<p class="lede">Быстрый компилируемый язык системного и прикладного уровня: 100&nbsp;% self-hosted компилятор (<code>langc.lang</code>), бэкенд LLVM&nbsp;19&nbsp;+&nbsp;LLD, честные измерения.</p>'
    [ -n "$FRONT_FRAG" ] && cat "$FRONT_FRAG"
    printf '%s\n' "$TOC"
    if [ ${#OLYMP_SLUGS[@]} -gt 0 ]; then
        printf '%s\n' '<h2 id="olymp">Олимпиадный сборник</h2>'
        printf '%s\n' '<p class="lede">Классические концепции олимпиадной информатики с рабочими реализациями на Vira — каждая программа проверена компилятором.</p>'
        cards='<ul class="cards">'
        i=0
        while [ $i -lt ${#OLYMP_SLUGS[@]} ]; do
            cards="${cards}<li><a href=\"${OLYMP_SLUGS[$i]}\"><span class=\"num\">$(printf '%02d' $((i+1)))</span><span class=\"tt\">${OLYMP_TITLES[$i]}</span></a></li>"
            i=$((i+1))
        done
        cards="${cards}</ul>"
        printf '%s\n' "$cards"
    fi
    printf '%s\n' '<h2 id="playground">Плейграунд — код исполняется прямо на странице</h2>'
    printf '%s\n' '<p class="lede">Кнопка «Запустить» у каждого примера в учебнике и сборнике компилирует и выполняет программу на сервере с настоящим компилятором Vira — как ячейка в notebook.</p>'
    cat <<'DEMO' > "$TMP/demo.html"
<div class="code-run" data-kind="vira"><div class="code-bar"><span class="code-lang">Vira</span><button class="run-btn" type="button">▶ Запустить</button></div><pre><code>i32 main() {
    print("Привет, Vira!")
    i64 s = 0
    for i in 1..=100 { s = s + i }
    print("сумма 1..100 =", s)
    return 0
}</code></pre><pre class="code-src">i32 main() {
    print("Привет, Vira!")
    i64 s = 0
    for i in 1..=100 { s = s + i }
    print("сумма 1..100 =", s)
    return 0
}</pre></div>
DEMO
    printf '%s\n' '@DEMO@'
    if [ ${#WIKI_SLUGS[@]} -gt 0 ]; then
        printf '%s\n' '<h2 id="wiki">Справочник вики</h2>'
        printf '%s\n' '<p class="lede">Компактная карта языка: главы-справочники, коды ошибок VA и справочник прелюдии (1866 функций).</p>'
        cards='<ul class="cards">'
        i=0
        while [ $i -lt ${#WIKI_SLUGS[@]} ]; do
            if [ "${WIKI_SLUGS[$i]}" != 'wiki/index.html' ]; then
                t="${WIKI_TITLES[$i]}"
                case "$t" in
                    [0-9]*) d="$(printf '%s' "$t" | sed 's/[^0-9].*$//')"; num="$(printf '%02d' $((10#$d)))" ;;
                    *) num='·' ;;
                esac
                cards="${cards}<li><a href=\"${WIKI_SLUGS[$i]}\"><span class=\"num\">${num}</span><span class=\"tt\">${t}</span></a></li>"
            fi
            i=$((i+1))
        done
        cards="${cards}</ul>"
        printf '%s\n' "$cards"
    fi
} > "$HOME_BODY"

# ---------- записи в порядке чтения ----------
E_SLUGS=('index.html'); E_TITLES=('Vira: учебник по инженерной разработке'); E_KICKERS=(''); E_FILES=("$HOME_BODY")
i=0
while [ $i -lt ${#CHAP_SLUGS[@]} ]; do
    E_SLUGS+=("${CHAP_SLUGS[$i]}"); E_TITLES+=("${CHAP_TITLES[$i]}")
    E_KICKERS+=("${CHAP_KICKERS[$i]}")
    E_FILES+=("${CHAP_FILES[$i]}")
    i=$((i+1))
done
i=0
while [ $i -lt ${#APP_SLUGS[@]} ]; do
    E_SLUGS+=("${APP_SLUGS[$i]}"); E_TITLES+=("${APP_TITLES[$i]}"); E_KICKERS+=('Учебник · Приложение'); E_FILES+=("${APP_FILES[$i]}")
    i=$((i+1))
done
i=0
while [ $i -lt ${#OLYMP_SLUGS[@]} ]; do
    E_SLUGS+=("${OLYMP_SLUGS[$i]}"); E_TITLES+=("${OLYMP_TITLES[$i]}"); E_KICKERS+=('Олимпиадный сборник'); E_FILES+=("${OLYMP_FILES[$i]}")
    i=$((i+1))
done
i=0
while [ $i -lt ${#WIKI_SLUGS[@]} ]; do
    E_SLUGS+=("${WIKI_SLUGS[$i]}"); E_TITLES+=("${WIKI_TITLES[$i]}"); E_KICKERS+=('Справочник вики'); E_FILES+=("${WIKI_FILES[$i]}")
    i=$((i+1))
done

# ---------- сборка страниц ----------
OLYMP_NAV=''
[ ${#OLYMP_SLUGS[@]} -gt 0 ] && OLYMP_NAV="<a href=\"${OLYMP_SLUGS[0]}\">Олимпиадник</a>"
# Фон «Сотворение»: ASCII-рука из кода Vira — статический фрагмент, вшивается в шапку один раз.
subph "$SITE_TEMPLATES/header.tmpl" '__ASCII__' "$SITE_TEMPLATES/ascii_art.html" "$TMP/header_ascii.html"
printf '%s' "$PLAY_API_URL" > "$TMP/playapi.txt"

total=${#E_SLUGS[@]}
i=0
while [ $i -lt $total ]; do
    slug="${E_SLUGS[$i]}"; title="${E_TITLES[$i]}"; kicker="${E_KICKERS[$i]}"; body_in="${E_FILES[$i]}"
    body="$TMP/page_body_$i.html"
    case "$slug" in
        book/*)
            fix_book_special "$body_in" "$TMP/page_fix_$i.html"
            fix_links "$TMP/page_fix_$i.html" "$TMP/page_fix2_$i.html" 'book/'
            add_runners "$TMP/page_fix2_$i.html" "$body" 
            ;;
        index.html)
            fix_book_special "$body_in" "$TMP/page_fix_$i.html"
            fix_links "$TMP/page_fix_$i.html" "$TMP/page_fix2_$i.html" ''
            add_runners "$TMP/page_fix2_$i.html" "$TMP/page_ran_$i.html"
            subph "$TMP/page_ran_$i.html" '@DEMO@' "$TMP/demo.html" "$body"
            ;;
        *)
            cp "$body_in" "$body"
            ;;
    esac

    pager=''
    if [ $i -gt 0 ]; then
        pager="${pager}<a class=\"pg prev\" href=\"${E_SLUGS[$((i-1))]}\">←  ${E_TITLES[$((i-1))]}</a>"
    fi
    if [ $i -lt $((total-1)) ]; then
        pager="${pager}<a class=\"pg next\" href=\"${E_SLUGS[$((i+1))]}\">${E_TITLES[$((i+1))]}  →</a>"
    fi
    [ -n "$pager" ] && pager="<nav class=\"pager\">${pager}</nav>"

    is_home=0; [ "$slug" = 'index.html' ] && is_home=1
    if [ $is_home -eq 1 ]; then bodyclass='class="home"'; else bodyclass=''; fi

    printf '%s' "$title" > "$TMP/title.txt"
    printf '%s' "$bodyclass" > "$TMP/bodyclass.txt"
    printf '%s' "$OLYMP_NAV" > "$TMP/olympnav.txt"
    subph "$SITE_TEMPLATES/head.tmpl" '__TITLE__' "$TMP/title.txt" "$TMP/head1.html"
    subph "$TMP/head1.html" '__PLAY_API__' "$TMP/playapi.txt" "$TMP/head1b.html"
    subph "$TMP/head1b.html" '__CSS__' "$SITE_TEMPLATES/style.css" "$TMP/head2.html"
    subph "$TMP/header_ascii.html" '__BODYCLASS__' "$TMP/bodyclass.txt" "$TMP/hdr1.html"
    subph "$TMP/hdr1.html" '__OLYMP_NAV__' "$TMP/olympnav.txt" "$TMP/hdr2.html"
    subph "$SITE_TEMPLATES/footer.tmpl" '__RUNJS__' "$SITE_TEMPLATES/site.js" "$TMP/foot.html"

    dest="$OUT/$slug"
    mkdir -p "$(dirname "$dest")"
    {
        cat "$TMP/head2.html"
        cat "$TMP/hdr2.html"
        [ $is_home -eq 1 ] && cat "$SITE_TEMPLATES/stats.html"
        printf '<main>\n'
        if [ $is_home -eq 0 ]; then
            case "$slug" in
                book/*|olymp/*)
                    printf '<p class="kicker">%s</p>\n' "$kicker"
                    printf '<h1>%s</h1>\n' "$title"
                    ;;
                *)
                    [ -n "$kicker" ] && printf '<p class="kicker">%s</p>\n' "$kicker"
                    ;;
            esac
        else
            [ -n "$kicker" ] && printf '<p class="kicker">%s</p>\n' "$kicker"
            printf '<h1>%s</h1>\n' "$title"
        fi
        cat "$body"
        [ -n "$pager" ] && printf '%s\n' "$pager"
        printf '</main>\n'
        cat "$TMP/foot.html"
    } > "$dest"
    depth=0
    case "$slug" in */*) depth=1 ;; esac
    fix_relative "$dest" "$TMP/page_rel.html" "$depth"
    mv "$TMP/page_rel.html" "$dest"
    i=$((i+1))
done

# не-md ассеты вики
if [ -d "$WIKI_DIR" ]; then
    case "$OUT" in
        /*) OUT_ABS="$OUT" ;;
        *) OUT_ABS="$PWD/$OUT" ;;
    esac
    (cd "$WIKI_DIR" && find . -type f ! -name '*.md' -exec cp --parents {} "$OUT_ABS/wiki/" \;)
fi

echo "generated $total pages (book: $CHAPTERS_COUNT главы, ${#APP_SLUGS[@]} приложений, olymp: ${#OLYMP_SLUGS[@]}, wiki: ${#WIKI_SLUGS[@]})"
