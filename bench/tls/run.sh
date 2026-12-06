#!/bin/bash
# bench/tls/run.sh — TLS-бенчмарк HTTPS-сервера (Go net/http) через wrk.
# Самоподписанный сертификат генерируется сервером в коде.
set -u
cd "$(dirname "$0")"

# Настройки (можно переопределить переменными окружения):
RUNS="${RUNS:-3}"          # сколько прогонов wrk, берём лучший req/s
DURATION="${DURATION:-10s}" # длительность одного прогона wrk
CONNS="${CONNS:-100}"      # число одновременных соединений wrk
PORT="${PORT:-8443}"
URL="https://127.0.0.1:${PORT}/"

SERVER="./server_go"
WRK="${WRK:-wrk}"

cleanup() {
    [ -n "${SRV_PID:-}" ] && kill "$SRV_PID" 2>/dev/null
    wait "$SRV_PID" 2>/dev/null
}
trap cleanup EXIT

echo "=== сборка ==="
if ! go build -o "$SERVER" server_go.go; then
    echo "go build FAIL"
    exit 1
fi
echo "go build ok"

echo
echo "=== запуск сервера на :${PORT} ==="
"$SERVER" >/tmp/tls_server.log 2>&1 &
SRV_PID=$!

# ждём, пока порт начнёт принимать соединения
for _ in $(seq 50); do
    if curl -sk "$URL" >/dev/null 2>&1; then
        break
    fi
    sleep 0.1
done
if ! kill -0 "$SRV_PID" 2>/dev/null; then
    echo "сервер не запустился:"
    cat /tmp/tls_server.log
    exit 1
fi

echo
echo "=== wrk: ${RUNS} прогон(а), ${DURATION}, ${CONNS} соединений ==="
echo "target: ${URL}"
echo

BEST=0
BEST_LINE=""
for i in $(seq "$RUNS"); do
    OUT=$("$WRK" -t4 -c"$CONNS" -d"$DURATION" --latency "$URL" 2>&1)
    RPS=$(awk '/Requests\/sec/{print $2}' <<<"$OUT")
    [ -z "$RPS" ] && RPS=0
    printf '  прогон %d: %s req/s\n' "$i" "$RPS"
    if awk -v a="$RPS" -v b="$BEST" 'BEGIN{exit !(a>b)}'; then
        BEST="$RPS"
        BEST_LINE="$OUT"
    fi
done

echo
echo "=== лучший результат ==="
echo "req/s: $BEST"
awk '/Latency/ && /Distribution/ {found=1} found' <<<"$BEST_LINE" | \
    awk '/p99/{print "p99:   " $2}'