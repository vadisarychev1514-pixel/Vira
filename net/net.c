/*
 * net.c - Vira network layer
 *
 * C-ABI module: epoll wrappers, HTTP/1.1 request parser, socket utilities.
 * No main(). Depends only on libc.
 *
 * Build: gcc -O2 -Wall -c net/net.c -o /tmp/net.o
 */

#include <sys/epoll.h>
#include <sys/socket.h>
#include <sys/types.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <string.h>
#include <ctype.h>
#include <stdlib.h>

/* ------------------------------------------------------------------ */
/* epoll wrappers                                                      */
/* ------------------------------------------------------------------ */

int v_epoll_create(void)
{
    int ep = epoll_create1(0);
    return ep;
}

int v_epoll_add(int ep, int fd, int events)
{
    struct epoll_event ev;
    memset(&ev, 0, sizeof(ev));
    ev.events = (uint32_t)events;
    ev.data.fd = fd;
    return epoll_ctl(ep, EPOLL_CTL_ADD, fd, &ev);
}

int v_epoll_del(int ep, int fd)
{
    struct epoll_event ev;
    memset(&ev, 0, sizeof(ev));
    return epoll_ctl(ep, EPOLL_CTL_DEL, fd, &ev);
}

int v_epoll_wait(int ep, int *out_fds, int max, int ms)
{
    struct epoll_event evs[64];
    int n, i, cap;

    if (max <= 0)
        return 0;
    cap = max < 64 ? max : 64;

    n = epoll_wait(ep, evs, cap, ms);
    if (n <= 0)
        return n;

    if (n > max)
        n = max;
    for (i = 0; i < n; i++)
        out_fds[i] = evs[i].data.fd;
    return n;
}

int v_set_nonblock(int fd)
{
    int flags = fcntl(fd, F_GETFL, 0);
    if (flags < 0)
        return -1;
    return fcntl(fd, F_SETFL, flags | O_NONBLOCK);
}

/* ------------------------------------------------------------------ */
/* HTTP/1.1 parser                                                     */
/* ------------------------------------------------------------------ */

enum {
    V_METHOD_GET = 0,
    V_METHOD_POST,
    V_METHOD_PUT,
    V_METHOD_DELETE,
    V_METHOD_HEAD,
    V_METHOD_OPTIONS,
    V_METHOD_PATCH,
    V_METHOD_OTHER
};

typedef struct {
    int method;
    char path[256];
    char host[128];
    int content_length;
    int chunked;
    int keep_alive;
} v_request;

static int v_method_from(const char *m, int len)
{
    if (len == 3 && memcmp(m, "GET", 3) == 0)   return V_METHOD_GET;
    if (len == 4 && memcmp(m, "POST", 4) == 0)  return V_METHOD_POST;
    if (len == 3 && memcmp(m, "PUT", 3) == 0)   return V_METHOD_PUT;
    if (len == 6 && memcmp(m, "DELETE", 6) == 0) return V_METHOD_DELETE;
    if (len == 4 && memcmp(m, "HEAD", 4) == 0)  return V_METHOD_HEAD;
    if (len == 7 && memcmp(m, "OPTIONS", 7) == 0) return V_METHOD_OPTIONS;
    if (len == 5 && memcmp(m, "PATCH", 5) == 0) return V_METHOD_PATCH;
    return V_METHOD_OTHER;
}

static int v_ascii_lower(int c)
{
    if (c >= 'A' && c <= 'Z')
        return c - 'A' + 'a';
    return c;
}

/* case-insensitive compare of a token against a lowercase literal */
static int v_token_eq(const char *tok, int tlen, const char *lit)
{
    int i;
    for (i = 0; i < tlen; i++) {
        if (lit[i] == '\0')
            return 0;
        if (v_ascii_lower((unsigned char)tok[i]) != lit[i])
            return 0;
    }
    return lit[tlen] == '\0';
}

/* parse a decimal field, advance *pp to end of digits; returns -1 on overflow */
static int v_parse_int(const char *buf, int len, int *pp, int *out)
{
    int p = *pp;
    int val = 0;
    int any = 0;

    while (p < len && buf[p] >= '0' && buf[p] <= '9') {
        val = val * 10 + (buf[p] - '0');
        if (val > 1000000000)
            return -1;
        any = 1;
        p++;
    }
    if (!any)
        return -1;
    *pp = p;
    *out = val;
    return 0;
}

/*
 * v_http_parse_request
 *   buf/len : accumulated input bytes
 *   out     : filled request structure
 * returns:
 *   >0 : number of bytes consumed (full header block incl. final CRLFCRLF)
 *    0 : incomplete request (need more data)
 *   -1 : malformed request
 */
int v_http_parse_request(const char *buf, int len, v_request *out)
{
    int p;
    int i;
    int line_end;
    int hdr_end;
    int method_len;
    int path_len;
    int content_length = 0;
    int chunked = 0;
    int keep_alive = 0;
    int have_host = 0;
    int is_http11 = 0;

    if (!buf || !out || len <= 0)
        return -1;

    /* find end of request line */
    line_end = -1;
    for (i = 0; i + 1 < len; i++) {
        if (buf[i] == '\r' && buf[i + 1] == '\n') {
            line_end = i;
            break;
        }
    }
    if (line_end < 0)
        return 0; /* request line incomplete */

    /* method SP */
    p = 0;
    while (p < line_end && buf[p] != ' ')
        p++;
    if (p >= line_end)
        return -1;
    method_len = p;
    p++; /* skip space */

    /* path SP */
    {
        int path_start = p;
        while (p < line_end && buf[p] != ' ')
            p++;
        if (p >= line_end)
            return -1;
        path_len = p - path_start;
        p++; /* skip space */
        if (path_len <= 0)
            return -1;
        if (path_len > (int)sizeof(out->path) - 1)
            path_len = (int)sizeof(out->path) - 1;
        memcpy(out->path, buf + path_start, (size_t)path_len);
        out->path[path_len] = '\0';
    }

    /* version token up to line_end */
    {
        int ver_start = p;
        int ver_len;
        while (p < line_end && buf[p] != ' ')
            p++;
        ver_len = p - ver_start;
        if (ver_len == 8 && memcmp(buf + ver_start, "HTTP/1.1", 8) == 0)
            is_http11 = 1;
        else if (ver_len == 8 && memcmp(buf + ver_start, "HTTP/1.0", 8) == 0)
            is_http11 = 0;
        else if (ver_len > 0)
            is_http11 = 0;
        else
            return -1;
    }

    out->method = v_method_from(buf, method_len);
    out->host[0] = '\0';

    /* scan header block for final empty line */
    hdr_end = -1;
    p = line_end + 2;
    while (p + 1 < len) {
        if (buf[p] == '\r' && buf[p + 1] == '\n') {
            hdr_end = p;
            break;
        }
        /* advance to next CRLF */
        while (p + 1 < len && !(buf[p] == '\r' && buf[p + 1] == '\n'))
            p++;
        if (p + 1 >= len)
            return 0; /* headers incomplete */
        p += 2;
    }
    if (hdr_end < 0)
        return 0;

    /* parse individual header lines */
    p = line_end + 2;
    while (p < hdr_end) {
        int name_start = p;
        int name_len;
        int value_start;
        int value_len;

        while (p < hdr_end && buf[p] != ':')
            p++;
        if (p >= hdr_end)
            return -1;
        name_len = p - name_start;
        p++; /* skip ':' */
        while (p < hdr_end && (buf[p] == ' ' || buf[p] == '\t'))
            p++;
        value_start = p;
        while (p < hdr_end && buf[p] != '\r')
            p++;
        value_len = p - value_start;
        /* skip CRLF */
        p += 2;

        if (v_token_eq(buf + name_start, name_len, "host")) {
            int n = value_len;
            if (n > (int)sizeof(out->host) - 1)
                n = (int)sizeof(out->host) - 1;
            memcpy(out->host, buf + value_start, (size_t)n);
            out->host[n] = '\0';
            have_host = 1;
        } else if (v_token_eq(buf + name_start, name_len, "content-length")) {
            int q = value_start;
            int v;
            if (v_parse_int(buf, value_start + value_len, &q, &v) < 0)
                return -1;
            content_length = v;
        } else if (v_token_eq(buf + name_start, name_len, "transfer-encoding")) {
            if (value_len >= 7 &&
                v_token_eq(buf + value_start, 7, "chunked"))
                chunked = 1;
        } else if (v_token_eq(buf + name_start, name_len, "connection")) {
            if (value_len >= 5 &&
                v_token_eq(buf + value_start, 5, "close"))
                keep_alive = 0;
            else if (value_len >= 10 &&
                     v_token_eq(buf + value_start, 10, "keep-alive"))
                keep_alive = 1;
            else
                keep_alive = is_http11 ? 1 : 0;
        }
    }

    if (!have_host)
        return -1;

    out->content_length = content_length;
    out->chunked = chunked;
    out->keep_alive = keep_alive;

    return hdr_end + 4; /* include final CRLFCRLF */
}

/*
 * v_http_parse_headers
 *   copies the raw header block (without terminating empty line) into out.
 * returns:
 *   >0 : number of header bytes copied (excluding final CRLFCRLF)
 *    0 : incomplete
 *   -1 : error
 */
int v_http_parse_headers(const char *buf, int len, char *out, int outsz)
{
    int line_end;
    int hdr_end;
    int p;
    int i;
    int copy_len;

    if (!buf || !out || outsz <= 0 || len <= 0)
        return -1;

    line_end = -1;
    for (i = 0; i + 1 < len; i++) {
        if (buf[i] == '\r' && buf[i + 1] == '\n') {
            line_end = i;
            break;
        }
    }
    if (line_end < 0)
        return 0;

    hdr_end = -1;
    p = line_end + 2;
    while (p + 1 < len) {
        if (buf[p] == '\r' && buf[p + 1] == '\n') {
            hdr_end = p;
            break;
        }
        while (p + 1 < len && !(buf[p] == '\r' && buf[p + 1] == '\n'))
            p++;
        if (p + 1 >= len)
            return 0;
        p += 2;
    }
    if (hdr_end < 0)
        return 0;

    copy_len = hdr_end - (line_end + 2);
    if (copy_len > outsz - 1)
        copy_len = outsz - 1;
    if (copy_len > 0)
        memcpy(out, buf + line_end + 2, (size_t)copy_len);
    out[copy_len] = '\0';
    return copy_len;
}

/* ------------------------------------------------------------------ */
/* socket utilities                                                    */
/* ------------------------------------------------------------------ */

int v_write_all(int fd, const char *buf, int len)
{
    int sent = 0;

    if (!buf || len < 0 || fd < 0)
        return -1;

    while (sent < len) {
        ssize_t n = write(fd, buf + sent, (size_t)(len - sent));
        if (n < 0) {
            if (errno == EINTR)
                continue;
            return -1;
        }
        if (n == 0)
            return -1;
        sent += (int)n;
    }
    return sent;
}

int v_read_line(int fd, char *buf, int max)
{
    int got = 0;

    if (!buf || max <= 0 || fd < 0)
        return -1;

    while (got < max - 1) {
        char c;
        ssize_t n = read(fd, &c, 1);
        if (n < 0) {
            if (errno == EINTR)
                continue;
            return -1;
        }
        if (n == 0)
            break;
        if (c == '\n') {
            buf[got++] = '\n';
            break;
        }
        buf[got++] = c;
    }
    buf[got] = '\0';
    return got;
}