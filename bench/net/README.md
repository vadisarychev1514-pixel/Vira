# bench/net — HTTP keep-alive benchmark

Self-contained HTTP/1.1 keep-alive benchmark comparing a **Vira** server against a
**reference server**, per `docs/network.md` §5. No `wrk`/`hey` required — the load
generator is a small C program (`loadgen.c`).

## Contents

| File | Purpose |
|---|---|
| `ref_server.c` | Reference server: epoll, single event loop, non-blocking sockets, `Content-Length`, pipelining-aware. C fallback when Go is unavailable. |
| `go_server.go` | Reference server using Go `net/http` (used only if a `go` toolchain is present). |
| `loadgen.c` | Load generator: `C` concurrent keep-alive connections, `P` pipelined requests each, fixed duration, measures req/s + p50/p99/p99.9. |
| `run.sh` | Builds server + loadgen, starts server, runs loadgen, prints results, kills server. |

## Build

```sh
cd bench/net
gcc -O3 -o ref_server ref_server.c
gcc -O3 -o loadgen   loadgen.c
```

## Run

```sh
# Reference server (C epoll), 50 conns, 10s:
SERVER=c ./run.sh

# Benchmark a Vira server binary instead of the reference:
VIRA_SERVER=/path/to/vira ./run.sh
```

### Parameters (environment variables)

| Var | Default | Meaning |
|---|---|---|
| `CONNS` | `50` | concurrent keep-alive connections |
| `DURATION` | `10` | loadgen run seconds |
| `PIPELINE` | `10` | pipelined requests per connection |
| `PORT` | `8080` | server port |
| `SERVER` | `go` if available else `c` | reference server implementation |
| `VIRA_SERVER` | _(unset)_ | path to a Vira server binary; when set it is benchmarked instead of the reference. Invoked as `"$VIRA_SERVER $PORT"`. |

The load generator speaks plain HTTP/1.1 with `Connection: keep-alive` and parses
`Content-Length` responses, so any keep-alive HTTP/1.1 server works as a target.

## Measured reference numbers

Environment: local loopback, `gcc -O3`, C epoll reference server, loadgen
`50 conns × pipeline 10`, 10 s runs (median of 3).

| Metric | Value |
|---|---|
| **req/s** | **~2.27 – 2.31 M** (median ≈ 2.29 M) |
| **p50** | 0.155 – 0.157 ms |
| **p99** | 0.360 – 0.387 ms |
| **p99.9** | 0.608 ms |

Sample run:

```
connections:   50
pipeline:      10
duration:      10.00 s
completed:     22724500
req/s:         2272443
p50:           0.157 ms
p99:           0.387 ms
p99.9:         0.608 ms
```

## Measured Vira numbers (same machine as the C reference below)

Environment: local loopback, Vira epoll server (`vira_server.lang`,
SO_REUSEPORT × N workers, `TCP_NODELAY`), loadgen `50 conns × pipeline 10`,
10 s runs, 2026-12-09 on the development machine.

| Metric | Vira | C reference (same machine) |
|---|---|---|
| **req/s** | **~1.45 – 1.47 M** | ~3.16 M |
| **p50** | ~0.25 – 0.30 ms | 0.115 ms |
| **p99** | ~0.54 – 0.76 ms | 0.231 ms |

Sample Vira run:

```
connections:   50
pipeline:      10
duration:      10.00 s
completed:     14743676
req/s:         1474349
p50:           0.246 ms
p99:           0.539 ms
p99.9:         0.681 ms
```

The Vira server is functional and keep-alive-correct at ~46% of the C
reference throughput on this machine; closing the gap (per-request
malloc/snprintf in `http_reply_keepalive`, arena reuse) is future tuning work.

## Notes on honest measurement (docs/network.md §5)

- Same hardware, same loadgen scenario for Vira and the reference.
- `GOMAXPROCS` (if using the Go reference) should equal the Vira worker count.
- keep-alive is mandatory; warm up before measuring; take the median of 3–5 runs.
- RSS should be sampled after a 100-cycle stress run, not only at peak.

Target criteria: HTTP keep-alive **req/s ≥ Go**, **p99 ≤ Go**.