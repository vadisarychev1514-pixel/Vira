#!/bin/bash
# bench/net/run.sh — HTTP keep-alive benchmark: reference server vs loadgen.
# Builds the reference server (C epoll; Go net/http if available) + loadgen,
# runs ~10s, prints req/s and p50/p99, kills the server.
#
# Parameters (env-overridable):
#   CONNS        concurrent keep-alive connections (default 50)
#   DURATION     loadgen run seconds                 (default 10)
#   PIPELINE     pipelined requests per conn         (default 10)
#   PORT         server port                         (default 8080)
#   SERVER       "go" | "c"  (default: go if available, else c)
#   VIRA_SERVER  path to a Vira server binary; when set, benchmark it instead
#                of the reference server. The binary is invoked as
#                "$VIRA_SERVER $PORT" and must speak HTTP/1.1 keep-alive.
set -u
cd "$(dirname "$0")"

CONNS="${CONNS:-50}"
DURATION="${DURATION:-10}"
PIPELINE="${PIPELINE:-10}"
PORT="${PORT:-8080}"

# locate go
GO_BIN=""
if command -v go >/dev/null 2>&1; then
    GO_BIN="$(command -v go)"
elif [ -x /tmp/kilo/go/bin/go ]; then
    GO_BIN=/tmp/kilo/go/bin/go
fi

SERVER="${SERVER:-}"
if [ -z "$SERVER" ]; then
    if [ -n "$GO_BIN" ]; then SERVER=go; else SERVER=c; fi
fi

SRV_PID=""
cleanup() {
    [ -n "$SRV_PID" ] && kill "$SRV_PID" 2>/dev/null
    wait "$SRV_PID" 2>/dev/null
}
trap cleanup EXIT

echo "=== build loadgen ==="
gcc -O3 -o loadgen loadgen.c || { echo "loadgen build FAIL"; exit 1; }
echo "loadgen ok"

# Resolve which server binary to run.
SRV_BIN=""
SRV_ADDR=""
if [ -n "${VIRA_SERVER:-}" ]; then
    echo "=== using VIRA_SERVER: $VIRA_SERVER ==="
    [ -x "$VIRA_SERVER" ] || { echo "VIRA_SERVER not executable: $VIRA_SERVER"; exit 1; }
    SRV_BIN="$VIRA_SERVER"
    SRV_ADDR="$PORT"
else
    echo "=== build reference server ($SERVER) ==="
    case "$SERVER" in
      go)
        [ -z "$GO_BIN" ] && { echo "go not found"; exit 1; }
        "$GO_BIN" build -o go_server go_server.go || { echo "go build FAIL"; exit 1; }
        SRV_BIN=./go_server
        SRV_ADDR=":${PORT}"
        ;;
      c)
        gcc -O3 -o ref_server ref_server.c || { echo "ref_server build FAIL"; exit 1; }
        SRV_BIN=./ref_server
        SRV_ADDR="$PORT"
        ;;
      *) echo "unknown SERVER=$SERVER"; exit 1 ;;
    esac
fi
echo "server ok ($SRV_BIN)"

echo
echo "=== start server on :${PORT} ==="
$SRV_BIN "$SRV_ADDR" >/tmp/net_server.log 2>&1 &
SRV_PID=$!

# wait for port to accept
for _ in $(seq 50); do
    if (exec 3<>/dev/tcp/127.0.0.1/"$PORT") 2>/dev/null; then exec 3>&-; break; fi
    sleep 0.1
done
if ! kill -0 "$SRV_PID" 2>/dev/null; then
    echo "server did not start:"; cat /tmp/net_server.log; exit 1
fi

echo
echo "=== loadgen: ${CONNS} conns, pipeline ${PIPELINE}, ${DURATION}s ==="
echo
./loadgen 127.0.0.1 "$PORT" "$CONNS" "$PIPELINE" "$DURATION"

echo
echo "=== done; server log ==="
cat /tmp/net_server.log