/* loadgen.c — keep-alive HTTP load generator for bench/net (no wrk/hey).
 * Opens C concurrent keep-alive connections, pipelines P requests each,
 * measures req/s and p50/p99 per-request latency for a fixed duration.
 * Full-duplex, non-blocking, poll()-based.
 *
 * Build: gcc -O3 -o loadgen loadgen.c
 * Usage: ./loadgen [host] [port] [conns] [pipeline] [duration_sec]
 *   defaults: 127.0.0.1 8080 50 10 10
 */
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

#define OUTBUF 65536
#define INBUF 65536

static const char REQ[] =
    "GET / HTTP/1.1\r\n"
    "Host: 127.0.0.1\r\n"
    "Connection: keep-alive\r\n"
    "\r\n";
static const size_t REQ_LEN = sizeof(REQ) - 1;

typedef struct {
    int fd;
    char out[OUTBUF];
    size_t out_len, out_off;
    char in[INBUF];
    size_t in_len;
    double *ts;   /* ring of send timestamps, size = pipeline */
    int head;     /* oldest in-flight index */
    int inflight;
    int dead;
} conn_t;

static double now_sec(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (double)t.tv_sec + (double)t.tv_nsec / 1e9;
}

static int set_nonblock(int fd) {
    int fl = fcntl(fd, F_GETFL, 0);
    return fcntl(fd, F_SETFL, fl | O_NONBLOCK);
}

/* queue one request: append bytes + record send timestamp */
static void queue_req(conn_t *c, double now, int pipeline) {
    if (c->out_len + REQ_LEN > OUTBUF) return; /* backpressure: skip */
    memcpy(c->out + c->out_len, REQ, REQ_LEN);
    c->out_len += REQ_LEN;
    int slot = (c->head + c->inflight) % pipeline;
    c->ts[slot] = now;
    c->inflight++;
}

/* parse one complete response from c->in. returns bytes consumed, 0 if incomplete */
static size_t parse_resp(conn_t *c) {
    char *hdr_end = memmem(c->in, c->in_len, "\r\n\r\n", 4);
    if (!hdr_end) return 0;
    size_t hdr_len = (size_t)(hdr_end - c->in) + 4;
    /* find Content-Length (case-insensitive-ish; server sends exact case) */
    long clen = 0;
    char *cl = memmem(c->in, hdr_len, "Content-Length:", 15);
    if (cl) {
        cl += 15;
        while (*cl == ' ') cl++;
        clen = strtol(cl, NULL, 10);
    }
    size_t total = hdr_len + (size_t)clen;
    if (c->in_len < total) return 0;
    return total;
}

static int cmp_double(const void *a, const void *b) {
    double x = *(const double *)a, y = *(const double *)b;
    return (x > y) - (x < y);
}

int main(int argc, char **argv) {
    const char *host = argc > 1 ? argv[1] : "127.0.0.1";
    int port = argc > 2 ? atoi(argv[2]) : 8080;
    int C = argc > 3 ? atoi(argv[3]) : 50;
    int P = argc > 4 ? atoi(argv[4]) : 10;
    double dur = argc > 5 ? atof(argv[5]) : 10.0;
    if (C <= 0) C = 50;
    if (P <= 0) P = 10;

    conn_t *conns = calloc(C, sizeof(conn_t));
    struct pollfd *pfds = calloc(C, sizeof(struct pollfd));
    double *lat = NULL;
    size_t lat_n = 0, lat_cap = 0;
    long long completed = 0;

    for (int i = 0; i < C; i++) {
        int fd = socket(AF_INET, SOCK_STREAM, 0);
        if (fd < 0) { perror("socket"); return 1; }
        set_nonblock(fd);
        int one = 1;
        setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof(one));
        struct sockaddr_in a;
        memset(&a, 0, sizeof(a));
        a.sin_family = AF_INET;
        a.sin_port = htons((unsigned short)port);
        inet_pton(AF_INET, host, &a.sin_addr);
        /* non-blocking connect */
        int r = connect(fd, (struct sockaddr *)&a, sizeof(a));
        if (r < 0 && errno != EINPROGRESS) { perror("connect"); return 1; }
        conns[i].fd = fd;
        conns[i].ts = calloc(P, sizeof(double));
        conns[i].head = 0;
        conns[i].inflight = 0;
    }

    double start = now_sec();
    double deadline = start + dur;

    /* wait for connects to complete, then start pipeline */
    /* main event loop */
    int active = C;
    while (active > 0) {
        double now = now_sec();
        if (now >= deadline) break;

        /* build pollfd set + refill pipelines */
        int n = 0;
        for (int i = 0; i < C; i++) {
            conn_t *c = &conns[i];
            if (c->dead) continue;
            /* keep pipeline full */
            while (c->inflight < P && c->out_len + REQ_LEN <= OUTBUF) {
                queue_req(c, now, P);
            }
            pfds[n].fd = c->fd;
            pfds[n].events = 0;
            if (c->out_off < c->out_len) pfds[n].events |= POLLOUT;
            if (c->inflight > 0) pfds[n].events |= POLLIN;
            pfds[n].revents = 0;
            /* stash index in a parallel array via .revents? no; map by order */
            n++;
        }
        if (n == 0) break;

        int pr = poll(pfds, n, 1);
        if (pr < 0) { if (errno == EINTR) continue; perror("poll"); return 1; }

        int pi = 0;
        for (int i = 0; i < C; i++) {
            conn_t *c = &conns[i];
            if (c->dead) continue;
            struct pollfd *p = &pfds[pi++];
            if (p->revents == 0) continue;

            if (p->revents & (POLLERR | POLLHUP | POLLNVAL)) {
                /* connection closed before deadline: treat as dead */
                close(c->fd);
                c->dead = 1;
                active--;
                continue;
            }
            if ((p->revents & POLLOUT) && c->out_off < c->out_len) {
                while (c->out_off < c->out_len) {
                    ssize_t w = write(c->fd, c->out + c->out_off, c->out_len - c->out_off);
                    if (w > 0) c->out_off += (size_t)w;
                    else if (w < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) break;
                    else if (w < 0 && errno == EINTR) continue;
                    else { close(c->fd); c->dead = 1; active--; break; }
                }
                if (c->dead) continue;
                if (c->out_off >= c->out_len) { c->out_off = 0; c->out_len = 0; }
            }
            if (p->revents & POLLIN) {
                for (;;) {
                    if (c->in_len >= INBUF) break; /* shouldn't happen with tiny responses */
                    ssize_t r = read(c->fd, c->in + c->in_len, INBUF - c->in_len);
                    if (r > 0) c->in_len += (size_t)r;
                    else if (r == 0) { close(c->fd); c->dead = 1; active--; break; }
                    else { if (errno == EAGAIN || errno == EWOULDBLOCK) break; if (errno == EINTR) continue; close(c->fd); c->dead = 1; active--; break; }
                    /* parse all complete responses currently buffered */
                    for (;;) {
                        size_t used = parse_resp(c);
                        if (used == 0) break;
                        double latv = now_sec() - c->ts[c->head];
                        c->head = (c->head + 1) % P;
                        c->inflight--;
                        completed++;
                        if (lat_n >= lat_cap) {
                            lat_cap = lat_cap ? lat_cap * 2 : 1 << 20;
                            lat = realloc(lat, lat_cap * sizeof(double));
                        }
                        lat[lat_n++] = latv;
                        memmove(c->in, c->in + used, c->in_len - used);
                        c->in_len -= used;
                    }
                }
            }
        }
    }

    double end = now_sec();
    double elapsed = end - start;
    if (elapsed <= 0) elapsed = 1e-9;

    /* stats */
    double rps = (double)completed / elapsed;
    double p50 = 0, p99 = 0, p999 = 0;
    if (lat_n > 0) {
        qsort(lat, lat_n, sizeof(double), cmp_double);
        p50 = lat[(size_t)(lat_n * 50 / 100)];
        p99 = lat[(size_t)(lat_n * 99 / 100)];
        p999 = lat[(size_t)(lat_n * 999 / 1000)];
    }

    printf("connections:   %d\n", C);
    printf("pipeline:      %d\n", P);
    printf("duration:      %.2f s\n", elapsed);
    printf("completed:     %lld\n", completed);
    printf("req/s:         %.0f\n", rps);
    printf("p50:           %.3f ms\n", p50 * 1e3);
    printf("p99:           %.3f ms\n", p99 * 1e3);
    printf("p99.9:         %.3f ms\n", p999 * 1e3);

    for (int i = 0; i < C; i++) {
        if (!conns[i].dead) close(conns[i].fd);
        free(conns[i].ts);
    }
    free(conns);
    free(pfds);
    free(lat);
    return 0;
}