/* ref_server.c — HTTP/1.1 keep-alive reference server (C fallback for bench/net).
 * epoll-based, single event loop, non-blocking sockets, Content-Length responses.
 * Correctly handles pipelined requests: one response is queued per request
 * terminator found in the read buffer.
 *
 * Build: gcc -O3 -o ref_server ref_server.c
 * Usage: ./ref_server [port]      (default 8080)
 */
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/epoll.h>
#include <sys/socket.h>
#include <unistd.h>

#define MAX_CONNS 65536
#define READ_CHUNK 65536
#define MAX_EVENTS 256
#define OUT_INIT 65536

static const char RESP[] =
    "HTTP/1.1 200 OK\r\n"
    "Content-Type: application/json\r\n"
    "Content-Length: 11\r\n"
    "\r\n"
    "{\"ok\":true}";
static const size_t RESP_LEN = sizeof(RESP) - 1;

typedef struct {
    int fd;
    char *out;                   /* pending response bytes (pipelined) */
    size_t out_len;              /* bytes queued in out */
    size_t out_off;              /* bytes of out already written */
    int want_write;              /* EPOLLOUT currently armed */
    size_t in_len;               /* bytes buffered in in_buf */
    char in_buf[READ_CHUNK];
} conn_t;

static conn_t *conns[MAX_CONNS];

static int set_nonblock(int fd) {
    int fl = fcntl(fd, F_GETFL, 0);
    return fcntl(fd, F_SETFL, fl | O_NONBLOCK);
}

static void close_conn(int ep, int idx) {
    if (idx < 0 || !conns[idx]) return;
    epoll_ctl(ep, EPOLL_CTL_DEL, conns[idx]->fd, NULL);
    close(conns[idx]->fd);
    free(conns[idx]->out);
    free(conns[idx]);
    conns[idx] = NULL;
}

/* arm/disarm EPOLLOUT to reflect whether a response is pending */
static void update_events(int ep, conn_t *c) {
    int want = (c->out_off < c->out_len) ? 1 : 0;
    if (want == c->want_write) return;
    c->want_write = want;
    struct epoll_event ev;
    ev.events = EPOLLIN | EPOLLRDHUP | (want ? EPOLLOUT : 0);
    ev.data.fd = c->fd;
    epoll_ctl(ep, EPOLL_CTL_MOD, c->fd, &ev);
}

/* Try to write pending response bytes. Returns 0 to keep, -1 to close. */
static int flush_response(conn_t *c) {
    while (c->out_off < c->out_len) {
        ssize_t n = write(c->fd, c->out + c->out_off, c->out_len - c->out_off);
        if (n > 0) {
            c->out_off += (size_t)n;
        } else if (n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
            return 0; /* wait for EPOLLOUT */
        } else if (n < 0 && errno == EINTR) {
            continue;
        } else {
            return -1;
        }
    }
    /* all queued bytes sent; reset buffer */
    c->out_off = 0;
    c->out_len = 0;
    return 0;
}

/* Append one response to the pending output buffer. */
static int queue_response(conn_t *c) {
    if (c->out_len + RESP_LEN > OUT_INIT && c->out_off > 0) {
        /* compact already-written prefix */
        memmove(c->out, c->out + c->out_off, c->out_len - c->out_off);
        c->out_len -= c->out_off;
        c->out_off = 0;
    }
    if (c->out_len + RESP_LEN > OUT_INIT) {
        size_t need = c->out_len + RESP_LEN;
        char *nb = realloc(c->out, need);
        if (!nb) return -1;
        c->out = nb;
    }
    memcpy(c->out + c->out_len, RESP, RESP_LEN);
    c->out_len += RESP_LEN;
    return 0;
}

/* Queue one response per complete request found in in_buf. */
static int process_requests(conn_t *c) {
    for (;;) {
        char *p = memmem(c->in_buf, c->in_len, "\r\n\r\n", 4);
        if (!p) break;
        size_t consumed = (size_t)(p - c->in_buf) + 4;
        if (queue_response(c) < 0) return -1;
        /* keep any pipelined remainder */
        memmove(c->in_buf, c->in_buf + consumed, c->in_len - consumed);
        c->in_len -= consumed;
    }
    return 0;
}

int main(int argc, char **argv) {
    int port = argc > 1 ? atoi(argv[1]) : 8080;

    int srv = socket(AF_INET, SOCK_STREAM, 0);
    if (srv < 0) { perror("socket"); return 1; }
    int one = 1;
    setsockopt(srv, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    set_nonblock(srv);

    struct sockaddr_in addr;
    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_ANY);
    addr.sin_port = htons((unsigned short)port);
    if (bind(srv, (struct sockaddr *)&addr, sizeof(addr)) < 0) { perror("bind"); return 1; }
    if (listen(srv, 8192) < 0) { perror("listen"); return 1; }

    int ep = epoll_create1(0);
    struct epoll_event ev, evs[MAX_EVENTS];
    ev.events = EPOLLIN;
    ev.data.fd = srv;
    epoll_ctl(ep, EPOLL_CTL_ADD, srv, &ev);

    printf("ref_server listening on :%d\n", port);
    fflush(stdout);

    for (;;) {
        int n = epoll_wait(ep, evs, MAX_EVENTS, -1);
        if (n < 0) { if (errno == EINTR) continue; perror("epoll_wait"); return 1; }
        for (int i = 0; i < n; i++) {
            int fd = evs[i].data.fd;
            if (fd == srv) {
                for (;;) {
                    int cfd = accept4(srv, NULL, NULL, SOCK_NONBLOCK);
                    if (cfd < 0) {
                        if (errno == EAGAIN || errno == EWOULDBLOCK) break;
                        if (errno == EINTR) continue;
                        break;
                    }
                    int idx = -1;
                    for (int k = 0; k < MAX_CONNS; k++) if (!conns[k]) { idx = k; break; }
                    if (idx < 0) { close(cfd); continue; }
                    conn_t *c = calloc(1, sizeof(conn_t));
                    c->fd = cfd;
                    c->out = malloc(OUT_INIT);
                    if (!c->out) { close(cfd); free(c); continue; }
                    conns[idx] = c;
                    struct epoll_event cev;
                    cev.events = EPOLLIN | EPOLLRDHUP;
                    cev.data.fd = cfd;
                    epoll_ctl(ep, EPOLL_CTL_ADD, cfd, &cev);
                }
                continue;
            }
            /* find connection index for fd */
            int idx = -1;
            for (int k = 0; k < MAX_CONNS; k++) if (conns[k] && conns[k]->fd == fd) { idx = k; break; }
            if (idx < 0) continue;
            conn_t *c = conns[idx];
            uint32_t e = evs[i].events;

            if (e & (EPOLLERR | EPOLLRDHUP | EPOLLHUP)) {
                close_conn(ep, idx);
                continue;
            }
            if (e & EPOLLOUT) {
                if (flush_response(c) < 0) { close_conn(ep, idx); continue; }
            }
            if (e & EPOLLIN) {
                for (;;) {
                    if (c->in_len >= READ_CHUNK) break; /* backpressure */
                    ssize_t r = read(fd, c->in_buf + c->in_len, READ_CHUNK - c->in_len);
                    if (r > 0) {
                        c->in_len += (size_t)r;
                    } else if (r == 0) {
                        close_conn(ep, idx);
                        goto next;
                    } else {
                        if (errno == EAGAIN || errno == EWOULDBLOCK) break;
                        if (errno == EINTR) continue;
                        close_conn(ep, idx);
                        goto next;
                    }
                }
                if (process_requests(c) < 0) { close_conn(ep, idx); continue; }
                if (c->out_off < c->out_len) {
                    if (flush_response(c) < 0) { close_conn(ep, idx); continue; }
                }
                update_events(ep, c);
            }
        next:;
        }
    }
    return 0;
}