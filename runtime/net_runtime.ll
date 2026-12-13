define internal i32 @__net_tcp_connect(ptr %host, i32 %port) {
entry:
  %pbuf = alloca [16 x i8]
  call i32 (ptr, i64, ptr, ...) @snprintf(ptr %pbuf, i64 16, ptr @.sc_d, i32 %port)
  %hints = alloca [48 x i8]
  call void @llvm.memset.p0.i64(ptr %hints, i8 0, i64 48, i1 false)
  %hf = getelementptr inbounds i8, ptr %hints, i64 4
  store i32 2, ptr %hf
  %hs = getelementptr inbounds i8, ptr %hints, i64 8
  store i32 1, ptr %hs
  %res_ptr = alloca ptr
  store ptr null, ptr %res_ptr
  %gai = call i32 @getaddrinfo(ptr %host, ptr %pbuf, ptr %hints, ptr %res_ptr)
  %gok = icmp eq i32 %gai, 0
  br i1 %gok, label %try_conn, label %fail_ret
try_conn:
  %res = load ptr, ptr %res_ptr
  %isnull = icmp eq ptr %res, null
  br i1 %isnull, label %fail_ret, label %do_sock
do_sock:
  %fp = getelementptr inbounds i8, ptr %res, i64 4
  %fam = load i32, ptr %fp
  %sp = getelementptr inbounds i8, ptr %res, i64 8
  %st = load i32, ptr %sp
  %lp = getelementptr inbounds i8, ptr %res, i64 16
  %alen = load i32, ptr %lp
  %ap = getelementptr inbounds i8, ptr %res, i64 24
  %addr = load ptr, ptr %ap
  %fd = call i32 @socket(i32 %fam, i32 %st, i32 0)
  %sok = icmp sge i32 %fd, 0
  br i1 %sok, label %do_conn, label %fail_free
do_conn:
  %crc = call i32 @connect(i32 %fd, ptr %addr, i32 %alen)
  call void @freeaddrinfo(ptr %res)
  %cok = icmp eq i32 %crc, 0
  br i1 %cok, label %ok_ret, label %fail_close
ok_ret:
  ret i32 %fd
fail_close:
  call i32 @close(i32 %fd)
  ret i32 -1
fail_free:
  call void @freeaddrinfo(ptr %res)
  ret i32 -1
fail_ret:
  ret i32 -1
}

define internal i32 @__net_tcp_listen(i32 %port) {
entry:
  %fd = call i32 @socket(i32 2, i32 1, i32 0)
  %sok = icmp sge i32 %fd, 0
  br i1 %sok, label %do_opt, label %fail
do_opt:
  %opt = alloca i32
  store i32 1, ptr %opt
  call i32 @setsockopt(i32 %fd, i32 1, i32 2, ptr %opt, i32 4)
  %sa = alloca [16 x i8]
  call void @llvm.memset.p0.i64(ptr %sa, i8 0, i64 16, i1 false)
  store i16 2, ptr %sa
  %p16 = trunc i32 %port to i16
  %hp = call i16 @htons(i16 %p16)
  %sp = getelementptr inbounds i8, ptr %sa, i64 2
  store i16 %hp, ptr %sp
  %brc = call i32 @bind(i32 %fd, ptr %sa, i32 16)
  %bok = icmp eq i32 %brc, 0
  br i1 %bok, label %do_listen, label %fail_close
do_listen:
  %lrc = call i32 @listen(i32 %fd, i32 128)
  %lok = icmp eq i32 %lrc, 0
  br i1 %lok, label %ok, label %fail_close
ok:
  ret i32 %fd
fail_close:
  call i32 @close(i32 %fd)
  ret i32 -1
fail:
  ret i32 -1
}

define internal i32 @__net_tcp_listen_reuseport(i32 %port) {
entry:
  %fd = call i32 @socket(i32 2, i32 1, i32 0)
  %sok = icmp sge i32 %fd, 0
  br i1 %sok, label %do_opt, label %fail
do_opt:
  %opt = alloca i32
  store i32 1, ptr %opt
  call i32 @setsockopt(i32 %fd, i32 1, i32 2, ptr %opt, i32 4)
  call i32 @setsockopt(i32 %fd, i32 1, i32 15, ptr %opt, i32 4)
  %sa = alloca [16 x i8]
  call void @llvm.memset.p0.i64(ptr %sa, i8 0, i64 16, i1 false)
  store i16 2, ptr %sa
  %p16 = trunc i32 %port to i16
  %hp = call i16 @htons(i16 %p16)
  %sp = getelementptr inbounds i8, ptr %sa, i64 2
  store i16 %hp, ptr %sp
  %brc = call i32 @bind(i32 %fd, ptr %sa, i32 16)
  %bok = icmp eq i32 %brc, 0
  br i1 %bok, label %do_listen, label %fail_close
do_listen:
  %lrc = call i32 @listen(i32 %fd, i32 1024)
  %lok = icmp eq i32 %lrc, 0
  br i1 %lok, label %ok, label %fail_close
ok:
  ret i32 %fd
fail_close:
  call i32 @close(i32 %fd)
  ret i32 -1
fail:
  ret i32 -1
}

define internal i32 @__net_num_cores() {
entry:
  %n = call i64 @sysconf(i32 84)
  %ok = icmp sgt i64 %n, 0
  %v = select i1 %ok, i64 %n, i64 1
  %big = icmp sgt i64 %v, 1024
  %v2 = select i1 %big, i64 1024, i64 %v
  %r = trunc i64 %v2 to i32
  ret i32 %r
}

define internal i32 @__net_tcp_accept(i32 %sfd) {
  %cfd = call i32 @accept(i32 %sfd, ptr null, ptr null)
  ret i32 %cfd
}

define internal i64 @__net_tcp_send(i32 %fd, ptr %msg) {
  %ln = call i64 @strlen(ptr %msg)
  %sn = call i64 @send(i32 %fd, ptr %msg, i64 %ln, i32 0)
  ret i64 %sn
}

define internal ptr @__net_tcp_recv(i32 %fd, i64 %max_b) {
  %tot = add i64 %max_b, 1
  %buf = call ptr @malloc(i64 %tot)
  %n = call i64 @recv(i32 %fd, ptr %buf, i64 %max_b, i32 0)
  %ok = icmp sgt i64 %n, 0
  %rlen = select i1 %ok, i64 %n, i64 0
  %ep = getelementptr inbounds i8, ptr %buf, i64 %rlen
  store i8 0, ptr %ep
  ret ptr %buf
}

define internal void @__net_tcp_close(i32 %fd) {
  call void @__net_ka_drop(i32 %fd)
  call i32 @close(i32 %fd)
  ret void
}

define internal void @__net_ka_drop(i32 %fd) {
entry:
  %ge0 = icmp sge i32 %fd, 0
  %lt = icmp slt i32 %fd, 65536
  %inr = and i1 %ge0, %lt
  br i1 %inr, label %main, label %done
main:
  %f = sext i32 %fd to i64
  %slotp = getelementptr inbounds [65536 x ptr], ptr @__ka_ptr, i64 0, i64 %f
  %lenp = getelementptr inbounds [65536 x i64], ptr @__ka_len, i64 0, i64 %f
  %capp = getelementptr inbounds [65536 x i64], ptr @__ka_cap, i64 0, i64 %f
  %buf = load ptr, ptr %slotp
  %isnull = icmp eq ptr %buf, null
  br i1 %isnull, label %clear, label %freeit
freeit:
  call void @free(ptr %buf)
  br label %clear
clear:
  store ptr null, ptr %slotp
  store i64 0, ptr %lenp
  store i64 0, ptr %capp
  br label %done
done:
  ret void
}

define internal i32 @__net_set_nodelay(i32 %fd) {
entry:
  %opt = alloca i32
  store i32 1, ptr %opt
  %r = call i32 @setsockopt(i32 %fd, i32 6, i32 1, ptr %opt, i32 4)
  ret i32 %r
}

define internal i32 @__net_parse_url(ptr %url, ptr %host_out, ptr %port_out, ptr %path_out) {
entry:
  %c0 = load i8, ptr %url
  %c4 = getelementptr inbounds i8, ptr %url, i64 4
  %v4 = load i8, ptr %c4
  %c5 = getelementptr inbounds i8, ptr %url, i64 5
  %v5 = load i8, ptr %c5
  %c6 = getelementptr inbounds i8, ptr %url, i64 6
  %v6 = load i8, ptr %c6
  %c7 = getelementptr inbounds i8, ptr %url, i64 7
  %v7 = load i8, ptr %c7
  %ish = icmp eq i8 %c0, 104
  ; https:// (v4=='s' 115, v5==':' 58, v6=='/' 47, v7=='/' 47)
  %is_s = icmp eq i8 %v4, 115
  %is_c5 = icmp eq i8 %v5, 58
  %is_sl6 = icmp eq i8 %v6, 47
  %is_sl7 = icmp eq i8 %v7, 47
  %hs1 = and i1 %ish, %is_s
  %hs2 = and i1 %is_c5, %is_sl6
  %hs3 = and i1 %hs1, %hs2
  %is_https = and i1 %hs3, %is_sl7
  br i1 %is_https, label %set_https, label %chk_http
set_https:
  store i32 443, ptr %port_out
  br label %hloop_prep
chk_http:
  %is_c4 = icmp eq i8 %v4, 58
  %a0 = and i1 %ish, %is_c4
  %a1 = and i1 %is_sl6, %is_sl6
  %is_sl5 = icmp eq i8 %v5, 47
  %a2 = and i1 %is_sl5, %is_sl6
  %is_http = and i1 %a0, %a2
  %start_h = select i1 %is_http, i64 7, i64 0
  store i32 80, ptr %port_out
  br label %hloop_prep
hloop_prep:
  %start0 = phi i64 [ 8, %set_https ], [ %start_h, %chk_http ]
  %tls_flag = phi i32 [ 1, %set_https ], [ 0, %chk_http ]
  br label %hloop
hloop:
  %ui = phi i64 [ %start0, %hloop_prep ], [ %uni, %hnext ]
  %hi = phi i64 [ 0, %hloop_prep ], [ %hni, %hnext ]
  %up = getelementptr inbounds i8, ptr %url, i64 %ui
  %ch = load i8, ptr %up
  %is0 = icmp eq i8 %ch, 0
  %iscol = icmp eq i8 %ch, 58
  %issl = icmp eq i8 %ch, 47
  %e1 = or i1 %is0, %iscol
  %endh = or i1 %e1, %issl
  br i1 %endh, label %hend, label %hnext
hnext:
  %hp = getelementptr inbounds i8, ptr %host_out, i64 %hi
  store i8 %ch, ptr %hp
  %uni = add i64 %ui, 1
  %hni = add i64 %hi, 1
  br label %hloop
hend:
  %hp0 = getelementptr inbounds i8, ptr %host_out, i64 %hi
  store i8 0, ptr %hp0
  br i1 %iscol, label %pstart, label %chk_path
pstart:
  %ui_p = add i64 %ui, 1
  br label %ploop
ploop:
  %pi = phi i64 [ %ui_p, %pstart ], [ %pni, %pnext ]
  %pval = phi i32 [ 0, %pstart ], [ %npval, %pnext ]
  %pp = getelementptr inbounds i8, ptr %url, i64 %pi
  %pc = load i8, ptr %pp
  %ge0 = icmp uge i8 %pc, 48
  %le9 = icmp ule i8 %pc, 57
  %dig = and i1 %ge0, %le9
  br i1 %dig, label %pnext, label %pend
pnext:
  %d8 = sub i8 %pc, 48
  %d32 = zext i8 %d8 to i32
  %p10 = mul i32 %pval, 10
  %npval = add i32 %p10, %d32
  %pni = add i64 %pi, 1
  br label %ploop
pend:
  store i32 %pval, ptr %port_out
  br label %chk_path
chk_path:
  %cur_i = phi i64 [ %ui, %hend ], [ %pi, %pend ]
  %cp0 = getelementptr inbounds i8, ptr %url, i64 %cur_i
  %cc0 = load i8, ptr %cp0
  %has_sl = icmp eq i8 %cc0, 47
  br i1 %has_sl, label %cp_path, label %def_path
def_path:
  store i8 47, ptr %path_out
  %p1 = getelementptr inbounds i8, ptr %path_out, i64 1
  store i8 0, ptr %p1
  ret i32 %tls_flag
cp_path:
  %src_p = getelementptr inbounds i8, ptr %url, i64 %cur_i
  %plen = call i64 @strlen(ptr %src_p)
  %plen1 = add i64 %plen, 1
  call ptr @memcpy(ptr %path_out, ptr %src_p, i64 %plen1)
  ret i32 %tls_flag
}

define internal i32 @__net_ensure_ssl() {
entry:
  %cur = load ptr, ptr @__ssl_handle
  %ok = icmp ne ptr %cur, null
  br i1 %ok, label %ready, label %load_lib
load_lib:
  %h1 = call ptr @dlopen(ptr @.str_libssl3, i32 1)
  %ok1 = icmp ne ptr %h1, null
  br i1 %ok1, label %init_syms, label %try_alt
try_alt:
  %h2 = call ptr @dlopen(ptr @.str_libssl, i32 1)
  %ok2 = icmp ne ptr %h2, null
  br i1 %ok2, label %init_syms, label %fail
init_syms:
  %h = phi ptr [ %h1, %load_lib ], [ %h2, %try_alt ]
  store ptr %h, ptr @__ssl_handle
  %f1 = call ptr @dlsym(ptr %h, ptr @.str_tls_meth)
  store ptr %f1, ptr @__fn_tls_method
  %f2 = call ptr @dlsym(ptr %h, ptr @.str_ctx_new)
  store ptr %f2, ptr @__fn_ctx_new
  %f3 = call ptr @dlsym(ptr %h, ptr @.str_ssl_new)
  store ptr %f3, ptr @__fn_ssl_new
  %f4 = call ptr @dlsym(ptr %h, ptr @.str_ssl_fd)
  store ptr %f4, ptr @__fn_ssl_fd
  %f5 = call ptr @dlsym(ptr %h, ptr @.str_ssl_ctrl)
  store ptr %f5, ptr @__fn_ssl_ctrl
  %f6 = call ptr @dlsym(ptr %h, ptr @.str_ssl_conn)
  store ptr %f6, ptr @__fn_ssl_conn
  %f7 = call ptr @dlsym(ptr %h, ptr @.str_ssl_wr)
  store ptr %f7, ptr @__fn_ssl_wr
  %f8 = call ptr @dlsym(ptr %h, ptr @.str_ssl_rd)
  store ptr %f8, ptr @__fn_ssl_rd
  %f9 = call ptr @dlsym(ptr %h, ptr @.str_ssl_free)
  store ptr %f9, ptr @__fn_ssl_free
  %f10 = call ptr @dlsym(ptr %h, ptr @.str_ctx_free)
  store ptr %f10, ptr @__fn_ctx_free
  ret i32 1
ready:
  ret i32 1
fail:
  ; VA421: текст последней ошибки dlerror() — для диагностики HttpsTlsUnavailable.
  ; dlerror() может вернуть null (тогда допечатки не будет).
  %dle = call ptr @dlerror()
  store ptr %dle, ptr @__ssl_last_err
  ret i32 0
}

define internal i32 @__net_parse_status(ptr %resp) {
entry:
  br label %lp
lp:
  %i = phi i64 [ 0, %entry ], [ %ni, %next ]
  %p = getelementptr inbounds i8, ptr %resp, i64 %i
  %c = load i8, ptr %p
  %is0 = icmp eq i8 %c, 0
  %isnl = icmp eq i8 %c, 10
  %stop = or i1 %is0, %isnl
  br i1 %stop, label %fail, label %chk
chk:
  %issp = icmp eq i8 %c, 32
  br i1 %issp, label %num_start, label %next
next:
  %ni = add i64 %i, 1
  br label %lp
num_start:
  %si = add i64 %i, 1
  %sp = getelementptr inbounds i8, ptr %resp, i64 %si
  %code = call i32 @atoi(ptr %sp)
  ret i32 %code
fail:
  ret i32 0
}

define internal ptr @__net_strip_headers(ptr %resp) {
entry:
  br label %lp
lp:
  %i = phi i64 [ 0, %entry ], [ %ni, %next ]
  %p0 = getelementptr inbounds i8, ptr %resp, i64 %i
  %c0 = load i8, ptr %p0
  %is0 = icmp eq i8 %c0, 0
  br i1 %is0, label %not_found, label %chk
chk:
  %isr0 = icmp eq i8 %c0, 13
  br i1 %isr0, label %chk2, label %next
chk2:
  %i1 = add i64 %i, 1
  %p1 = getelementptr inbounds i8, ptr %resp, i64 %i1
  %c1 = load i8, ptr %p1
  %i2 = add i64 %i, 2
  %p2 = getelementptr inbounds i8, ptr %resp, i64 %i2
  %c2 = load i8, ptr %p2
  %i3 = add i64 %i, 3
  %p3 = getelementptr inbounds i8, ptr %resp, i64 %i3
  %c3 = load i8, ptr %p3
  %ok1 = icmp eq i8 %c1, 10
  %ok2 = icmp eq i8 %c2, 13
  %ok3 = icmp eq i8 %c3, 10
  %a12 = and i1 %ok1, %ok2
  %all = and i1 %a12, %ok3
  br i1 %all, label %found, label %next
next:
  %ni = add i64 %i, 1
  br label %lp
found:
  store i8 0, ptr %p0
  %bi = add i64 %i, 4
  %bp = getelementptr inbounds i8, ptr %resp, i64 %bi
  ret ptr %bp
not_found:
  ret ptr %resp
}

define internal void @__net_set_timeout(i32 %fd, i32 %ms) {
entry:
  %ok = icmp sgt i32 %ms, 0
  br i1 %ok, label %apply, label %done
apply:
  %tv = alloca [16 x i8]
  %ms64 = sext i32 %ms to i64
  %sec = sdiv i64 %ms64, 1000
  %rem = srem i64 %ms64, 1000
  %usec = mul i64 %rem, 1000
  store i64 %sec, ptr %tv
  %up = getelementptr inbounds i8, ptr %tv, i64 8
  store i64 %usec, ptr %up
  call i32 @setsockopt(i32 %fd, i32 1, i32 20, ptr %tv, i32 16)
  call i32 @setsockopt(i32 %fd, i32 1, i32 21, ptr %tv, i32 16)
  br label %done
done:
  ret void
}

define internal i32 @__net_is_chunked(ptr %hdrs) {
entry:
  br label %lp
lp:
  %i = phi i64 [ 0, %entry ], [ %ni, %next ]
  %p = getelementptr inbounds i8, ptr %hdrs, i64 %i
  %c0 = load i8, ptr %p
  %is0 = icmp eq i8 %c0, 0
  br i1 %is0, label %no, label %chk
chk:
  %isc = icmp eq i8 %c0, 99
  %isC = icmp eq i8 %c0, 67
  %ok0 = or i1 %isc, %isC
  br i1 %ok0, label %chk_rest, label %next
chk_rest:
  %p1 = getelementptr inbounds i8, ptr %p, i64 1
  %c1 = load i8, ptr %p1
  %p2 = getelementptr inbounds i8, ptr %p, i64 2
  %c2 = load i8, ptr %p2
  %p3 = getelementptr inbounds i8, ptr %p, i64 3
  %c3 = load i8, ptr %p3
  %p4 = getelementptr inbounds i8, ptr %p, i64 4
  %c4 = load i8, ptr %p4
  %p5 = getelementptr inbounds i8, ptr %p, i64 5
  %c5 = load i8, ptr %p5
  %p6 = getelementptr inbounds i8, ptr %p, i64 6
  %c6 = load i8, ptr %p6
  %ok1 = icmp eq i8 %c1, 104
  %ok2 = icmp eq i8 %c2, 117
  %ok3 = icmp eq i8 %c3, 110
  %ok4 = icmp eq i8 %c4, 107
  %ok5 = icmp eq i8 %c5, 101
  %ok6 = icmp eq i8 %c6, 100
  %a1 = and i1 %ok1, %ok2
  %a2 = and i1 %ok3, %ok4
  %a3 = and i1 %ok5, %ok6
  %a12 = and i1 %a1, %a2
  %all = and i1 %a12, %a3
  br i1 %all, label %yes, label %next
next:
  %ni = add i64 %i, 1
  br label %lp
yes:
  ret i32 1
no:
  ret i32 0
}

define internal ptr @__net_unchunk(ptr %src) {
entry:
  %slen = call i64 @strlen(ptr %src)
  %tot = add i64 %slen, 1
  %out = call ptr @malloc(i64 %tot)
  br label %chunk_lp
chunk_lp:
  %si = phi i64 [ 0, %entry ], [ %si_next, %chunk_done ]
  %di = phi i64 [ 0, %entry ], [ %di_next, %chunk_done ]
  br label %hex_lp
hex_lp:
  %hi = phi i64 [ %si, %chunk_lp ], [ %hni, %hex_adv ]
  %sz = phi i64 [ 0, %chunk_lp ], [ %nsz, %hex_adv ]
  %hp = getelementptr inbounds i8, ptr %src, i64 %hi
  %hc = load i8, ptr %hp
  %is0 = icmp eq i8 %hc, 0
  %iscr = icmp eq i8 %hc, 13
  %isnl = icmp eq i8 %hc, 10
  %issc = icmp eq i8 %hc, 59
  %e1 = or i1 %is0, %iscr
  %e2 = or i1 %isnl, %issc
  %hend = or i1 %e1, %e2
  br i1 %hend, label %hex_end, label %hex_dig
hex_dig:
  %ge0 = icmp uge i8 %hc, 48
  %le9 = icmp ule i8 %hc, 57
  %isd = and i1 %ge0, %le9
  br i1 %isd, label %d_09, label %chk_af
d_09:
  %d0 = sub i8 %hc, 48
  br label %hex_adv
chk_af:
  %gea = icmp uge i8 %hc, 97
  %lef = icmp ule i8 %hc, 102
  %isl = and i1 %gea, %lef
  br i1 %isl, label %d_af, label %chk_AF
d_af:
  %d1 = sub i8 %hc, 87
  br label %hex_adv
chk_AF:
  %geA = icmp uge i8 %hc, 65
  %leF = icmp ule i8 %hc, 70
  %isU = and i1 %geA, %leF
  br i1 %isU, label %d_AF, label %hex_end
d_AF:
  %d2 = sub i8 %hc, 55
  br label %hex_adv
hex_adv:
  %dv = phi i8 [ %d0, %d_09 ], [ %d1, %d_af ], [ %d2, %d_AF ]
  %dv64 = zext i8 %dv to i64
  %s16 = mul i64 %sz, 16
  %nsz = add i64 %s16, %dv64
  %hni = add i64 %hi, 1
  br label %hex_lp
hex_end:
  %is_zero_chunk = icmp eq i64 %sz, 0
  br i1 %is_zero_chunk, label %finish, label %skip_eol
skip_eol:
  %ei = phi i64 [ %hi, %hex_end ], [ %eni, %skip_eol_adv ]
  %ep = getelementptr inbounds i8, ptr %src, i64 %ei
  %ec = load i8, ptr %ep
  %e0 = icmp eq i8 %ec, 0
  br i1 %e0, label %finish, label %chk_lf
chk_lf:
  %is_lf = icmp eq i8 %ec, 10
  br i1 %is_lf, label %copy_data, label %skip_eol_adv
skip_eol_adv:
  %eni = add i64 %ei, 1
  br label %skip_eol
copy_data:
  %data_start = add i64 %ei, 1
  %src_d = getelementptr inbounds i8, ptr %src, i64 %data_start
  %dst_d = getelementptr inbounds i8, ptr %out, i64 %di
  call ptr @memcpy(ptr %dst_d, ptr %src_d, i64 %sz)
  %di_next = add i64 %di, %sz
  %after_d = add i64 %data_start, %sz
  ; skip trailing \r\n
  %ap0 = getelementptr inbounds i8, ptr %src, i64 %after_d
  %ac0 = load i8, ptr %ap0
  %iscr2 = icmp eq i8 %ac0, 13
  %a1 = select i1 %iscr2, i64 1, i64 0
  %p_a1 = add i64 %after_d, %a1
  %ap1 = getelementptr inbounds i8, ptr %src, i64 %p_a1
  %ac1 = load i8, ptr %ap1
  %isnl2 = icmp eq i8 %ac1, 10
  %a2 = select i1 %isnl2, i64 1, i64 0
  %si_next = add i64 %p_a1, %a2
  br label %chunk_done
chunk_done:
  br label %chunk_lp
finish:
  %fep = getelementptr inbounds i8, ptr %out, i64 %di
  store i8 0, ptr %fep
  ret ptr %out
}

define internal %__HttpResp @__net_http_request(ptr %method, ptr %url, ptr %hdrs, ptr %body, i32 %timeout_ms) {
entry:
  %host = alloca [256 x i8]
  %port = alloca i32
  %path = alloca [1024 x i8]
  %is_tls = call i32 @__net_parse_url(ptr %url, ptr %host, ptr %port, ptr %path)
  %pv = load i32, ptr %port
  %fd = call i32 @__net_tcp_connect(ptr %host, i32 %pv)
  %ok = icmp sge i32 %fd, 0
  br i1 %ok, label %build_req, label %fail
build_req:
  call void @__net_set_timeout(i32 %fd, i32 %timeout_ms)
  %blen = call i64 @strlen(ptr %body)
  %hlen = call i64 @strlen(ptr %hdrs)
  %rsize = add i64 %blen, %hlen
  %rtot = add i64 %rsize, 2048
  %req = call ptr @malloc(i64 %rtot)
  %has_body = icmp sgt i64 %blen, 0
  br i1 %has_body, label %fmt_with_body, label %fmt_no_body
fmt_with_body:
  call i32 (ptr, i64, ptr, ...) @snprintf(ptr %req, i64 %rtot, ptr @.fmt_http_req_b, ptr %method, ptr %path, ptr %host, ptr %hdrs, i64 %blen, ptr %body)
  br label %send_phase
fmt_no_body:
  call i32 (ptr, i64, ptr, ...) @snprintf(ptr %req, i64 %rtot, ptr @.fmt_http_req, ptr %method, ptr %path, ptr %host, ptr %hdrs)
  br label %send_phase
send_phase:
  %req_len = call i64 @strlen(ptr %req)
  %req_i32 = trunc i64 %req_len to i32
  %use_tls = icmp eq i32 %is_tls, 1
  br i1 %use_tls, label %tls_path, label %plain_path
tls_path:
  %ssl_ok = call i32 @__net_ensure_ssl()
  %s_ready = icmp eq i32 %ssl_ok, 1
  br i1 %s_ready, label %tls_conn, label %ssl_fail
ssl_fail:
  ; Без libssl больше не тихий пустой ответ: поднимаем HttpsTlsUnavailable
  ; (VA421) с текстом dlerror(). Незакрытый raise завершает процесс с exit 1,
  ; пользовательский try/catch получает "HttpsTlsUnavailable" штатно.
  call void @__vira_rt_raise(ptr @.rt_name_ssl)
  unreachable
tls_conn:
  %fm = load ptr, ptr @__fn_tls_method
  %meth = call ptr %fm()
  %fc = load ptr, ptr @__fn_ctx_new
  %ctx = call ptr %fc(ptr %meth)
  %fsn = load ptr, ptr @__fn_ssl_new
  %ssl = call ptr %fsn(ptr %ctx)
  %fsf = load ptr, ptr @__fn_ssl_fd
  call i32 %fsf(ptr %ssl, i32 %fd)
  %fsc = load ptr, ptr @__fn_ssl_ctrl
  call i64 %fsc(ptr %ssl, i32 55, i64 0, ptr %host)
  %fconn = load ptr, ptr @__fn_ssl_conn
  %crc = call i32 %fconn(ptr %ssl)
  %cok = icmp eq i32 %crc, 1
  br i1 %cok, label %tls_write, label %tls_fail
tls_write:
  %fwr = load ptr, ptr @__fn_ssl_wr
  call i32 %fwr(ptr %ssl, ptr %req, i32 %req_i32)
  call void @free(ptr %req)
  br label %recv_init
plain_path:
  call i64 @__net_tcp_send(i32 %fd, ptr %req)
  call void @free(ptr %req)
  br label %recv_init
recv_init:
  %ssl_phi = phi ptr [ %ssl, %tls_write ], [ null, %plain_path ]
  %ctx_phi = phi ptr [ %ctx, %tls_write ], [ null, %plain_path ]
  %cap = alloca i64
  store i64 65536, ptr %cap
  %len_p = alloca i64
  store i64 0, ptr %len_p
  %buf_p = alloca ptr
  %b0 = call ptr @malloc(i64 65536)
  store ptr %b0, ptr %buf_p
  br label %rd_loop
rd_loop:
  %cur_len = load i64, ptr %len_p
  %cur_cap = load i64, ptr %cap
  %rem = sub i64 %cur_cap, %cur_len
  %need_grow = icmp sle i64 %rem, 4096
  br i1 %need_grow, label %grow, label %do_recv
grow:
  %new_cap = mul i64 %cur_cap, 2
  %old_buf = load ptr, ptr %buf_p
  %new_buf = call ptr @realloc(ptr %old_buf, i64 %new_cap)
  store ptr %new_buf, ptr %buf_p
  store i64 %new_cap, ptr %cap
  br label %do_recv
do_recv:
  %cur_b = load ptr, ptr %buf_p
  %cur_l = load i64, ptr %len_p
  %cur_c = load i64, ptr %cap
  %avail = sub i64 %cur_c, %cur_l
  %avail1 = sub i64 %avail, 1
  %dst = getelementptr inbounds i8, ptr %cur_b, i64 %cur_l
  %is_ssl_r = icmp ne ptr %ssl_phi, null
  br i1 %is_ssl_r, label %rd_ssl, label %rd_plain
rd_ssl:
  %frd = load ptr, ptr @__fn_ssl_rd
  %av32 = trunc i64 %avail1 to i32
  %rn32 = call i32 %frd(ptr %ssl_phi, ptr %dst, i32 %av32)
  %rn_s = sext i32 %rn32 to i64
  br label %rd_chk
rd_plain:
  %rn_p = call i64 @recv(i32 %fd, ptr %dst, i64 %avail1, i32 0)
  br label %rd_chk
rd_chk:
  %rn = phi i64 [ %rn_s, %rd_ssl ], [ %rn_p, %rd_plain ]
  %got = icmp sgt i64 %rn, 0
  br i1 %got, label %adv, label %done
adv:
  %nl = add i64 %cur_l, %rn
  store i64 %nl, ptr %len_p
  br label %rd_loop
done:
  %is_ssl_d = icmp ne ptr %ssl_phi, null
  br i1 %is_ssl_d, label %cleanup_ssl, label %cleanup_fd
cleanup_ssl:
  %ffree = load ptr, ptr @__fn_ssl_free
  call void %ffree(ptr %ssl_phi)
  %fcfree = load ptr, ptr @__fn_ctx_free
  call void %fcfree(ptr %ctx_phi)
  br label %cleanup_fd
cleanup_fd:
  call i32 @close(i32 %fd)
  %fb = load ptr, ptr %buf_p
  %fl = load i64, ptr %len_p
  %ep = getelementptr inbounds i8, ptr %fb, i64 %fl
  store i8 0, ptr %ep
  %st_code = call i32 @__net_parse_status(ptr %fb)
  %b_ptr = call ptr @__net_strip_headers(ptr %fb)
  %is_chk = call i32 @__net_is_chunked(ptr %fb)
  %do_uc = icmp eq i32 %is_chk, 1
  br i1 %do_uc, label %unchunk_b, label %ret_resp
unchunk_b:
  %ub = call ptr @__net_unchunk(ptr %b_ptr)
  br label %ret_resp
ret_resp:
  %final_b = phi ptr [ %b_ptr, %cleanup_fd ], [ %ub, %unchunk_b ]
  %r0 = insertvalue %__HttpResp undef, i32 %st_code, 0
  %r1 = insertvalue %__HttpResp %r0, ptr %final_b, 1
  %r2 = insertvalue %__HttpResp %r1, ptr %fb, 2
  ret %__HttpResp %r2
tls_fail:
  %ff2 = load ptr, ptr @__fn_ssl_free
  call void %ff2(ptr %ssl)
  %fcf2 = load ptr, ptr @__fn_ctx_free
  call void %fcf2(ptr %ctx)
  call void @free(ptr %req)
  call i32 @close(i32 %fd)
  br label %fail
fail_close:
  call void @free(ptr %req)
  call i32 @close(i32 %fd)
  br label %fail
fail:
  %e0 = insertvalue %__HttpResp undef, i32 0, 0
  %e1 = insertvalue %__HttpResp %e0, ptr @.str_empty, 1
  %e2 = insertvalue %__HttpResp %e1, ptr @.str_empty, 2
  ret %__HttpResp %e2
}

define internal ptr @__net_http_get_url(ptr %url) {
  %r = call %__HttpResp @__net_http_request(ptr @.str_m_get, ptr %url, ptr @.str_empty, ptr @.str_empty, i32 30000)
  %b = extractvalue %__HttpResp %r, 1
  ret ptr %b
}

define internal ptr @__net_http_get(ptr %host, i32 %port, ptr %path) {
  %ubuf = alloca [1536 x i8]
  call i32 (ptr, i64, ptr, ...) @snprintf(ptr %ubuf, i64 1536, ptr @.fmt_make_url, ptr %host, i32 %port, ptr %path)
  %r = call %__HttpResp @__net_http_request(ptr @.str_m_get, ptr %ubuf, ptr @.str_empty, ptr @.str_empty, i32 30000)
  %b = extractvalue %__HttpResp %r, 1
  ret ptr %b
}

define internal ptr @__net_http_post_url(ptr %url, ptr %body) {
  %r = call %__HttpResp @__net_http_request(ptr @.str_m_post, ptr %url, ptr @.str_hdr_txt, ptr %body, i32 30000)
  %b = extractvalue %__HttpResp %r, 1
  ret ptr %b
}

define internal void @__net_http_reply(i32 %fd, ptr %body) {
entry:
  %blen = call i64 @strlen(ptr %body)
  %rsize = add i64 %blen, 512
  %resp = call ptr @malloc(i64 %rsize)
  call i32 (ptr, i64, ptr, ...) @snprintf(ptr %resp, i64 %rsize, ptr @.fmt_http_reply, i64 %blen, ptr %body)
  call i64 @__net_tcp_send(i32 %fd, ptr %resp)
  call void @free(ptr %resp)
  ret void
}

define internal void @__net_http_reply_ex(i32 %fd, i32 %code, ptr %ctype, ptr %body) {
entry:
  %blen = call i64 @strlen(ptr %body)
  %rsize = add i64 %blen, 512
  %resp = call ptr @malloc(i64 %rsize)
  call i32 (ptr, i64, ptr, ...) @snprintf(ptr %resp, i64 %rsize, ptr @.fmt_http_reply_ex, i32 %code, ptr %ctype, i64 %blen, ptr %body)
  call i64 @__net_tcp_send(i32 %fd, ptr %resp)
  call void @free(ptr %resp)
  ret void
}

@__ka_cl_hdr = private unnamed_addr constant [16 x i8] c"content-length:\00"
@__ka_ptr = private global [65536 x ptr] zeroinitializer
@__ka_len = private global [65536 x i64] zeroinitializer
@__ka_cap = private global [65536 x i64] zeroinitializer

define internal i8 @__net_lower(i8 %c) {
  %ge = icmp sge i8 %c, 65
  %le = icmp sle i8 %c, 90
  %isup = and i1 %ge, %le
  %lo = add i8 %c, 32
  %r = select i1 %isup, i8 %lo, i8 %c
  ret i8 %r
}

define internal i64 @__net_find_hdr_end(ptr %buf, i64 %len) {
entry:
  %lt4 = icmp slt i64 %len, 4
  br i1 %lt4, label %toosmall, label %loop
toosmall:
  ret i64 -1
loop:
  %i = phi i64 [ 0, %entry ], [ %ni, %adv ]
  %lim = sub i64 %len, 3
  %inb = icmp slt i64 %i, %lim
  br i1 %inb, label %chk, label %notfound
chk:
  %p0 = getelementptr inbounds i8, ptr %buf, i64 %i
  %c0 = load i8, ptr %p0
  %i1 = add i64 %i, 1
  %p1 = getelementptr inbounds i8, ptr %buf, i64 %i1
  %c1 = load i8, ptr %p1
  %i2 = add i64 %i, 2
  %p2 = getelementptr inbounds i8, ptr %buf, i64 %i2
  %c2v = load i8, ptr %p2
  %i3 = add i64 %i, 3
  %p3 = getelementptr inbounds i8, ptr %buf, i64 %i3
  %c3 = load i8, ptr %p3
  %m0 = icmp eq i8 %c0, 13
  %m1 = icmp eq i8 %c1, 10
  %m2 = icmp eq i8 %c2v, 13
  %m3 = icmp eq i8 %c3, 10
  %a01 = and i1 %m0, %m1
  %a23 = and i1 %m2, %m3
  %all = and i1 %a01, %a23
  br i1 %all, label %found, label %adv
adv:
  %ni = add i64 %i, 1
  br label %loop
found:
  ret i64 %i
notfound:
  ret i64 -1
}

define internal i64 @__net_hdr_content_length(ptr %buf, i64 %hdr_len) {
entry:
  br label %loop
loop:
  %i = phi i64 [ 0, %entry ], [ %ni, %adv ]
  %i15 = add i64 %i, 15
  %inb = icmp sle i64 %i15, %hdr_len
  br i1 %inb, label %inner_init, label %none
inner_init:
  br label %inner
inner:
  %j = phi i64 [ 0, %inner_init ], [ %nj, %inner_body ]
  %done15 = icmp sge i64 %j, 15
  br i1 %done15, label %parse, label %inner_body
inner_body:
  %ij = add i64 %i, %j
  %pb = getelementptr inbounds i8, ptr %buf, i64 %ij
  %cb = load i8, ptr %pb
  %lc = call i8 @__net_lower(i8 %cb)
  %pn = getelementptr inbounds i8, ptr @__ka_cl_hdr, i64 %j
  %cn = load i8, ptr %pn
  %eqv = icmp eq i8 %lc, %cn
  %nj = add i64 %j, 1
  br i1 %eqv, label %inner, label %adv
adv:
  %ni = add i64 %i, 1
  br label %loop
none:
  ret i64 0
parse:
  %p = add i64 %i, 15
  br label %skipws
skipws:
  %k = phi i64 [ %p, %parse ], [ %nk, %skip_body ]
  %inb2 = icmp slt i64 %k, %hdr_len
  br i1 %inb2, label %skip_chk, label %digits_init
skip_chk:
  %ps = getelementptr inbounds i8, ptr %buf, i64 %k
  %cs = load i8, ptr %ps
  %issp = icmp eq i8 %cs, 32
  %istab = icmp eq i8 %cs, 9
  %isws = or i1 %issp, %istab
  br i1 %isws, label %skip_body, label %digits_init
skip_body:
  %nk = add i64 %k, 1
  br label %skipws
digits_init:
  %k0 = phi i64 [ %k, %skipws ], [ %k, %skip_chk ]
  br label %digits
digits:
  %k2 = phi i64 [ %k0, %digits_init ], [ %nk2, %dig_body ]
  %val = phi i64 [ 0, %digits_init ], [ %nval, %dig_body ]
  %inb3 = icmp slt i64 %k2, %hdr_len
  br i1 %inb3, label %dig_chk, label %retv
dig_chk:
  %pd = getelementptr inbounds i8, ptr %buf, i64 %k2
  %cd = load i8, ptr %pd
  %ge48 = icmp sge i8 %cd, 48
  %le57 = icmp sle i8 %cd, 57
  %isdig = and i1 %ge48, %le57
  br i1 %isdig, label %dig_body, label %retv2
dig_body:
  %dsub = sub i8 %cd, 48
  %dv = sext i8 %dsub to i64
  %v10 = mul i64 %val, 10
  %nval = add i64 %v10, %dv
  %nk2 = add i64 %k2, 1
  br label %digits
retv:
  ret i64 %val
retv2:
  ret i64 %val
}

define internal i64 @__net_complete_len(ptr %buf, i64 %len) {
entry:
  %he = call i64 @__net_find_hdr_end(ptr %buf, i64 %len)
  %neg = icmp slt i64 %he, 0
  br i1 %neg, label %incomp, label %chk
incomp:
  ret i64 0
chk:
  %hl = add i64 %he, 4
  %cl = call i64 @__net_hdr_content_length(ptr %buf, i64 %hl)
  %tot = add i64 %hl, %cl
  %ok = icmp sge i64 %len, %tot
  %r = select i1 %ok, i64 %tot, i64 0
  ret i64 %r
}

define internal ptr @__net_ka_ensure(i32 %fd, i64 %need) {
entry:
  %needlt1 = icmp slt i64 %need, 1
  %nd = select i1 %needlt1, i64 1, i64 %need
  %f = sext i32 %fd to i64
  %slotp = getelementptr inbounds [65536 x ptr], ptr @__ka_ptr, i64 0, i64 %f
  %capp = getelementptr inbounds [65536 x i64], ptr @__ka_cap, i64 0, i64 %f
  %cur = load ptr, ptr %slotp
  %isnull = icmp eq ptr %cur, null
  br i1 %isnull, label %grow, label %chk
chk:
  %cap = load i64, ptr %capp
  %ok = icmp sge i64 %cap, %nd
  br i1 %ok, label %have, label %grow
have:
  ret ptr %cur
grow:
  %cap2 = load i64, ptr %capp
  %dbl = mul i64 %cap2, 2
  %is0 = icmp eq i64 %cap2, 0
  %nc1 = select i1 %is0, i64 %nd, i64 %dbl
  %ge = icmp sge i64 %nc1, %nd
  %newcap = select i1 %ge, i64 %nc1, i64 %nd
  %nb = call ptr @realloc(ptr %cur, i64 %newcap)
  store ptr %nb, ptr %slotp
  store i64 %newcap, ptr %capp
  ret ptr %nb
}

define internal i32 @__net_ka_fill_blk(i32 %fd, i64 %max_b) {
entry:
  %f = sext i32 %fd to i64
  %lenp = getelementptr inbounds [65536 x i64], ptr @__ka_len, i64 0, i64 %f
  %m1 = add i64 %max_b, 1
  %buf = call ptr @__net_ka_ensure(i32 %fd, i64 %m1)
  %len0 = load i64, ptr %lenp
  br label %loop
loop:
  %len = phi i64 [ %len0, %entry ], [ %nlen, %got ], [ %len, %retry ]
  %tot = call i64 @__net_complete_len(ptr %buf, i64 %len)
  %has = icmp sgt i64 %tot, 0
  br i1 %has, label %done1, label %chkcap
chkcap:
  %full = icmp sge i64 %len, %max_b
  br i1 %full, label %done0, label %dorecv
dorecv:
  %dst = getelementptr inbounds i8, ptr %buf, i64 %len
  %room = sub i64 %max_b, %len
  %n = call i64 @recv(i32 %fd, ptr %dst, i64 %room, i32 0)
  %pos = icmp sgt i64 %n, 0
  br i1 %pos, label %got, label %nonpos
got:
  %nlen = add i64 %len, %n
  br label %loop
nonpos:
  %is0 = icmp eq i64 %n, 0
  br i1 %is0, label %eof, label %errchk
eof:
  store i64 %len, ptr %lenp
  %hasd = icmp sgt i64 %len, 0
  %r1 = select i1 %hasd, i32 0, i32 -1
  ret i32 %r1
errchk:
  %ep = call ptr @__errno_location()
  %ev = load i32, ptr %ep
  %eintr = icmp eq i32 %ev, 4
  br i1 %eintr, label %retry, label %err
retry:
  br label %loop
err:
  store i64 %len, ptr %lenp
  %hasd2 = icmp sgt i64 %len, 0
  %r2 = select i1 %hasd2, i32 0, i32 -1
  ret i32 %r2
done1:
  store i64 %len, ptr %lenp
  ret i32 1
done0:
  store i64 %len, ptr %lenp
  ret i32 0
}

define internal ptr @__net_ka_take(i32 %fd) {
entry:
  %f = sext i32 %fd to i64
  %slotp = getelementptr inbounds [65536 x ptr], ptr @__ka_ptr, i64 0, i64 %f
  %lenp = getelementptr inbounds [65536 x i64], ptr @__ka_len, i64 0, i64 %f
  %buf = load ptr, ptr %slotp
  %len = load i64, ptr %lenp
  %tot0 = call i64 @__net_complete_len(ptr %buf, i64 %len)
  %has = icmp sgt i64 %tot0, 0
  %tot = select i1 %has, i64 %tot0, i64 %len
  %sz = add i64 %tot, 1
  %out = call ptr @malloc(i64 %sz)
  call ptr @memcpy(ptr %out, ptr %buf, i64 %tot)
  %zp = getelementptr inbounds i8, ptr %out, i64 %tot
  store i8 0, ptr %zp
  %left = sub i64 %len, %tot
  %hasleft = icmp sgt i64 %left, 0
  br i1 %hasleft, label %shift, label %fin
shift:
  %sp = getelementptr inbounds i8, ptr %buf, i64 %tot
  call ptr @memmove(ptr %buf, ptr %sp, i64 %left)
  br label %fin
fin:
  store i64 %left, ptr %lenp
  ret ptr %out
}

define internal ptr @__net_tcp_recv_request(i32 %fd, i64 %max_b) {
entry:
  %ge0 = icmp sge i32 %fd, 0
  %lt = icmp slt i32 %fd, 65536
  %inr = and i1 %ge0, %lt
  br i1 %inr, label %main, label %fallback
fallback:
  %p0 = call ptr @__net_tcp_recv(i32 %fd, i64 %max_b)
  ret ptr %p0
main:
  %st = call i32 @__net_ka_fill_blk(i32 %fd, i64 %max_b)
  %f = sext i32 %fd to i64
  %lenp = getelementptr inbounds [65536 x i64], ptr @__ka_len, i64 0, i64 %f
  %len = load i64, ptr %lenp
  %isempty = icmp eq i64 %len, 0
  br i1 %isempty, label %empty, label %takeit
empty:
  %e = call ptr @malloc(i64 1)
  store i8 0, ptr %e
  ret ptr %e
takeit:
  %p = call ptr @__net_ka_take(i32 %fd)
  ret ptr %p
}

define internal i32 @__net_ka_fill_nb(i32 %fd, i64 %max_b) {
entry:
  %f = sext i32 %fd to i64
  %lenp = getelementptr inbounds [65536 x i64], ptr @__ka_len, i64 0, i64 %f
  %m1 = add i64 %max_b, 1
  %buf = call ptr @__net_ka_ensure(i32 %fd, i64 %m1)
  %len = load i64, ptr %lenp
  %tot = call i64 @__net_complete_len(ptr %buf, i64 %len)
  %has = icmp sgt i64 %tot, 0
  br i1 %has, label %done1, label %chkcap
chkcap:
  %full = icmp sge i64 %len, %max_b
  br i1 %full, label %done0, label %dorecv
dorecv:
  %dst = getelementptr inbounds i8, ptr %buf, i64 %len
  %room = sub i64 %max_b, %len
  %n = call i64 @recv(i32 %fd, ptr %dst, i64 %room, i32 0)
  %pos = icmp sgt i64 %n, 0
  br i1 %pos, label %got, label %nonpos
got:
  %nlen = add i64 %len, %n
  store i64 %nlen, ptr %lenp
  %tot2 = call i64 @__net_complete_len(ptr %buf, i64 %nlen)
  %has2 = icmp sgt i64 %tot2, 0
  %r = select i1 %has2, i32 1, i32 0
  ret i32 %r
nonpos:
  %is0 = icmp eq i64 %n, 0
  br i1 %is0, label %closed, label %errchk
closed:
  ret i32 -1
errchk:
  %ep = call ptr @__errno_location()
  %ev = load i32, ptr %ep
  %eagain = icmp eq i32 %ev, 11
  %eintr = icmp eq i32 %ev, 4
  %retry = or i1 %eagain, %eintr
  %r2 = select i1 %retry, i32 0, i32 -1
  ret i32 %r2
done1:
  ret i32 1
done0:
  ret i32 0
}

define internal i32 @__net_tcp_recv_request_i(i32 %fd, i64 %max_b) {
entry:
  %ge0 = icmp sge i32 %fd, 0
  %lt = icmp slt i32 %fd, 65536
  %inr = and i1 %ge0, %lt
  br i1 %inr, label %main, label %fallback
fallback:
  %p0 = call ptr @__net_tcp_recv(i32 %fd, i64 %max_b)
  %b0 = load i8, ptr %p0
  %is0 = icmp eq i8 %b0, 0
  %r0 = select i1 %is0, i32 -1, i32 1
  call void @free(ptr %p0)
  ret i32 %r0
main:
  %st = call i32 @__net_ka_fill_nb(i32 %fd, i64 %max_b)
  %done = icmp eq i32 %st, 1
  br i1 %done, label %takeit, label %retst
retst:
  ret i32 %st
takeit:
  %p = call ptr @__net_ka_take(i32 %fd)
  call void @free(ptr %p)
  ret i32 1
}

define internal i32 @__net_http_reply_keepalive(i32 %fd, i32 %code, ptr %ctype, ptr %body) {
entry:
  %blen = call i64 @strlen(ptr %body)
  %rsize = add i64 %blen, 512
  %resp = call ptr @malloc(i64 %rsize)
  call i32 (ptr, i64, ptr, ...) @snprintf(ptr %resp, i64 %rsize, ptr @.fmt_http_reply_ka, i32 %code, ptr %ctype, i64 %blen, ptr %body)
  %rlen = call i64 @strlen(ptr %resp)
  br label %loop
loop:
  %off = phi i64 [ 0, %entry ], [ %noff, %sent ]
  %more = icmp slt i64 %off, %rlen
  br i1 %more, label %dowrite, label %fin
dowrite:
  %p = getelementptr inbounds i8, ptr %resp, i64 %off
  %rem = sub i64 %rlen, %off
  %n = call i64 @send(i32 %fd, ptr %p, i64 %rem, i32 16384)
  %pos = icmp sgt i64 %n, 0
  br i1 %pos, label %sent, label %fin
sent:
  %noff = add i64 %off, %n
  br label %loop
fin:
  %off2 = phi i64 [ %off, %loop ], [ %off, %dowrite ]
  call void @free(ptr %resp)
  %full = icmp sge i64 %off2, %rlen
  %offi = trunc i64 %off2 to i32
  %r = select i1 %full, i32 %offi, i32 -1
  ret i32 %r
}

define internal ptr @__net_http_method(ptr %req) {
entry:
  %out = call ptr @malloc(i64 16)
  br label %lp
lp:
  %i = phi i64 [ 0, %entry ], [ %ni, %adv ]
  %lt15 = icmp slt i64 %i, 15
  br i1 %lt15, label %chk, label %done
chk:
  %p = getelementptr inbounds i8, ptr %req, i64 %i
  %c = load i8, ptr %p
  %is0 = icmp eq i8 %c, 0
  %issp = icmp eq i8 %c, 32
  %stop = or i1 %is0, %issp
  br i1 %stop, label %done, label %adv
adv:
  %op = getelementptr inbounds i8, ptr %out, i64 %i
  store i8 %c, ptr %op
  %ni = add i64 %i, 1
  br label %lp
done:
  %ep = getelementptr inbounds i8, ptr %out, i64 %i
  store i8 0, ptr %ep
  ret ptr %out
}

define internal ptr @__net_http_path(ptr %req) {
entry:
  %out = call ptr @malloc(i64 1024)
  br label %s1
s1:
  %i = phi i64 [ 0, %entry ], [ %ni, %s1_adv ]
  %p = getelementptr inbounds i8, ptr %req, i64 %i
  %c = load i8, ptr %p
  %is0 = icmp eq i8 %c, 0
  br i1 %is0, label %empty_ret, label %s1_chk
s1_chk:
  %issp = icmp eq i8 %c, 32
  br i1 %issp, label %s2_start, label %s1_adv
s1_adv:
  %ni = add i64 %i, 1
  br label %s1
s2_start:
  %st = add i64 %i, 1
  br label %s2
s2:
  %j = phi i64 [ %st, %s2_start ], [ %nj, %s2_adv ]
  %k = phi i64 [ 0, %s2_start ], [ %nk, %s2_adv ]
  %lt = icmp slt i64 %k, 1023
  br i1 %lt, label %s2_chk, label %done
s2_chk:
  %p2 = getelementptr inbounds i8, ptr %req, i64 %j
  %c2 = load i8, ptr %p2
  %z2 = icmp eq i8 %c2, 0
  %sp2 = icmp eq i8 %c2, 32
  %stop2 = or i1 %z2, %sp2
  br i1 %stop2, label %done, label %s2_adv
s2_adv:
  %op = getelementptr inbounds i8, ptr %out, i64 %k
  store i8 %c2, ptr %op
  %nj = add i64 %j, 1
  %nk = add i64 %k, 1
  br label %s2
done:
  %ep = getelementptr inbounds i8, ptr %out, i64 %k
  store i8 0, ptr %ep
  ret ptr %out
empty_ret:
  store i8 0, ptr %out
  ret ptr %out
}

define internal ptr @__net_http_body(ptr %req) {
  %b = call ptr @__net_strip_headers(ptr %req)
  ret ptr %b
}

define internal ptr @__net_client_new() {
  %c = call ptr @malloc(i64 16)
  %h = call ptr @malloc(i64 1)
  store i8 0, ptr %h
  store ptr %h, ptr %c
  %tp = getelementptr inbounds i8, ptr %c, i64 8
  store i32 30000, ptr %tp
  ret ptr %c
}

define internal void @__net_client_set_timeout(ptr %c, i32 %ms) {
  %tp = getelementptr inbounds i8, ptr %c, i64 8
  store i32 %ms, ptr %tp
  ret void
}

define internal void @__net_client_set_header(ptr %c, ptr %k, ptr %v) {
  %old = load ptr, ptr %c
  %ol = call i64 @strlen(ptr %old)
  %kl = call i64 @strlen(ptr %k)
  %vl = call i64 @strlen(ptr %v)
  %s1 = add i64 %ol, %kl
  %s2 = add i64 %s1, %vl
  %tot = add i64 %s2, 16
  %nb = call ptr @malloc(i64 %tot)
  call i32 (ptr, i64, ptr, ...) @snprintf(ptr %nb, i64 %tot, ptr @.fmt_add_hdr, ptr %old, ptr %k, ptr %v)
  call void @free(ptr %old)
  store ptr %nb, ptr %c
  ret void
}

define internal void @__net_client_bearer(ptr %c, ptr %tok) {
  %b = call ptr @malloc(i64 1024)
  call i32 (ptr, i64, ptr, ...) @snprintf(ptr %b, i64 1024, ptr @.fmt_bearer, ptr %tok)
  call void @__net_client_set_header(ptr %c, ptr @.str_auth_hdr, ptr %b)
  call void @__net_client_set_header(ptr %c, ptr @.str_ct_hdr, ptr @.str_app_json)
  call void @free(ptr %b)
  ret void
}

define internal %__HttpResp @__net_client_req(ptr %c, ptr %method, ptr %url, ptr %body) {
  %hdrs = load ptr, ptr %c
  %tp = getelementptr inbounds i8, ptr %c, i64 8
  %tms = load i32, ptr %tp
  %r = call %__HttpResp @__net_http_request(ptr %method, ptr %url, ptr %hdrs, ptr %body, i32 %tms)
  ret %__HttpResp %r
}

define internal i32 @__net_udp_open(i32 %port) {
entry:
  %fd = call i32 @socket(i32 2, i32 2, i32 0)
  %ok = icmp sge i32 %fd, 0
  br i1 %ok, label %chk_bind, label %fail
chk_bind:
  %do_b = icmp sgt i32 %port, 0
  br i1 %do_b, label %do_bind, label %ret_ok
do_bind:
  %sa = alloca [16 x i8]
  call void @llvm.memset.p0.i64(ptr %sa, i8 0, i64 16, i1 false)
  store i16 2, ptr %sa
  %p16 = trunc i32 %port to i16
  %hp = call i16 @htons(i16 %p16)
  %sp = getelementptr inbounds i8, ptr %sa, i64 2
  store i16 %hp, ptr %sp
  %brc = call i32 @bind(i32 %fd, ptr %sa, i32 16)
  %bok = icmp eq i32 %brc, 0
  br i1 %bok, label %ret_ok, label %fail_close
ret_ok:
  ret i32 %fd
fail_close:
  call i32 @close(i32 %fd)
  ret i32 -1
fail:
  ret i32 -1
}

define internal i64 @__net_udp_send(i32 %fd, ptr %ip, i32 %port, ptr %msg) {
entry:
  %sa = alloca [16 x i8]
  call void @llvm.memset.p0.i64(ptr %sa, i8 0, i64 16, i1 false)
  store i16 2, ptr %sa
  %p16 = trunc i32 %port to i16
  %hp = call i16 @htons(i16 %p16)
  %sp = getelementptr inbounds i8, ptr %sa, i64 2
  store i16 %hp, ptr %sp
  %addr = call i32 @inet_addr(ptr %ip)
  %ap = getelementptr inbounds i8, ptr %sa, i64 4
  store i32 %addr, ptr %ap
  %ln = call i64 @strlen(ptr %msg)
  %sn = call i64 @sendto(i32 %fd, ptr %msg, i64 %ln, i32 0, ptr %sa, i32 16)
  ret i64 %sn
}

define internal ptr @__net_udp_recv(i32 %fd, i64 %max_b) {
  %tot = add i64 %max_b, 1
  %buf = call ptr @malloc(i64 %tot)
  %n = call i64 @recvfrom(i32 %fd, ptr %buf, i64 %max_b, i32 0, ptr null, ptr null)
  %ok = icmp sgt i64 %n, 0
  %rlen = select i1 %ok, i64 %n, i64 0
  %ep = getelementptr inbounds i8, ptr %buf, i64 %rlen
  store i8 0, ptr %ep
  ret ptr %buf
}

define internal ptr @__json_skip_ws(ptr %p) {
entry:
  br label %lp
lp:
  %cur = phi ptr [ %p, %entry ], [ %nxt, %adv ]
  %c = load i8, ptr %cur
  %s1 = icmp eq i8 %c, 32
  %s2 = icmp eq i8 %c, 9
  %s3 = icmp eq i8 %c, 10
  %s4 = icmp eq i8 %c, 13
  %o1 = or i1 %s1, %s2
  %o2 = or i1 %s3, %s4
  %ws = or i1 %o1, %o2
  br i1 %ws, label %adv, label %done
adv:
  %nxt = getelementptr inbounds i8, ptr %cur, i64 1
  br label %lp
done:
  ret ptr %cur
}

define internal ptr @__json_skip_val(ptr %p) {
entry:
  %p0 = call ptr @__json_skip_ws(ptr %p)
  %c0 = load i8, ptr %p0
  %isq = icmp eq i8 %c0, 34
  br i1 %isq, label %in_str, label %chk_comp
in_str:
  %sp0 = getelementptr inbounds i8, ptr %p0, i64 1
  br label %slp
slp:
  %sc = phi ptr [ %sp0, %in_str ], [ %snxt, %s_adv ]
  %ch = load i8, ptr %sc
  %z = icmp eq i8 %ch, 0
  br i1 %z, label %done_p, label %schk
schk:
  %isesc = icmp eq i8 %ch, 92
  br i1 %isesc, label %s_esc, label %s_q
s_esc:
  %sn2 = getelementptr inbounds i8, ptr %sc, i64 2
  br label %s_adv2
s_q:
  %isq2 = icmp eq i8 %ch, 34
  br i1 %isq2, label %s_end, label %s_one
s_one:
  %sn1 = getelementptr inbounds i8, ptr %sc, i64 1
  br label %s_adv2
s_adv2:
  %snxt = phi ptr [ %sn2, %s_esc ], [ %sn1, %s_one ]
  br label %s_adv
s_adv:
  br label %slp
s_end:
  %after_q = getelementptr inbounds i8, ptr %sc, i64 1
  ret ptr %after_q
chk_comp:
  %iso = icmp eq i8 %c0, 123
  %isb = icmp eq i8 %c0, 91
  %isc = or i1 %iso, %isb
  br i1 %isc, label %comp_lp, label %prim_lp
comp_lp:
  %cp = phi ptr [ %p0, %chk_comp ], [ %cnxt, %c_adv ]
  %dep = phi i32 [ 0, %chk_comp ], [ %ndep, %c_adv ]
  %ins = phi i32 [ 0, %chk_comp ], [ %nins, %c_adv ]
  %cc = load i8, ptr %cp
  %cz = icmp eq i8 %cc, 0
  br i1 %cz, label %done_p, label %c_step
c_step:
  %in_s = icmp eq i32 %ins, 1
  br i1 %in_s, label %c_in_str, label %c_no_str
c_in_str:
  %ce = icmp eq i8 %cc, 92
  br i1 %ce, label %c_esc, label %c_q
c_esc:
  %cp2 = getelementptr inbounds i8, ptr %cp, i64 2
  br label %c_adv_set
c_q:
  %cq = icmp eq i8 %cc, 34
  %nins_q = select i1 %cq, i32 0, i32 1
  %cp1 = getelementptr inbounds i8, ptr %cp, i64 1
  br label %c_adv_set
c_no_str:
  %cq2 = icmp eq i8 %cc, 34
  br i1 %cq2, label %c_enter_str, label %c_braces
c_enter_str:
  %cp_es = getelementptr inbounds i8, ptr %cp, i64 1
  br label %c_adv_set
c_braces:
  %bo = icmp eq i8 %cc, 123
  %ba = icmp eq i8 %cc, 91
  %open = or i1 %bo, %ba
  %bc = icmp eq i8 %cc, 125
  %bd = icmp eq i8 %cc, 93
  %close = or i1 %bc, %bd
  %d_inc = add i32 %dep, 1
  %d_dec = sub i32 %dep, 1
  %d1 = select i1 %open, i32 %d_inc, i32 %dep
  %d2 = select i1 %close, i32 %d_dec, i32 %d1
  %cp_b = getelementptr inbounds i8, ptr %cp, i64 1
  %fin = icmp eq i32 %d2, 0
  br i1 %fin, label %c_fin, label %c_adv_set
c_fin:
  ret ptr %cp_b
c_adv_set:
  %cnxt = phi ptr [ %cp2, %c_esc ], [ %cp1, %c_q ], [ %cp_es, %c_enter_str ], [ %cp_b, %c_braces ]
  %ndep = phi i32 [ %dep, %c_esc ], [ %dep, %c_q ], [ %dep, %c_enter_str ], [ %d2, %c_braces ]
  %nins = phi i32 [ 1, %c_esc ], [ %nins_q, %c_q ], [ 1, %c_enter_str ], [ 0, %c_braces ]
  br label %c_adv
c_adv:
  br label %comp_lp
prim_lp:
  %pp = phi ptr [ %p0, %chk_comp ], [ %pnxt, %p_adv ]
  %pc = load i8, ptr %pp
  %pz = icmp eq i8 %pc, 0
  %pcom = icmp eq i8 %pc, 44
  %pbr = icmp eq i8 %pc, 125
  %pba = icmp eq i8 %pc, 93
  %p1 = or i1 %pz, %pcom
  %p2 = or i1 %pbr, %pba
  %pend = or i1 %p1, %p2
  br i1 %pend, label %p_ret, label %p_adv
p_adv:
  %pnxt = getelementptr inbounds i8, ptr %pp, i64 1
  br label %prim_lp
p_ret:
  ret ptr %pp
done_p:
  ret ptr %p0
}

define internal ptr @__json_find_key(ptr %obj, ptr %key, i64 %klen) {
entry:
  %p0 = call ptr @__json_skip_ws(ptr %obj)
  %c0 = load i8, ptr %p0
  %iso = icmp eq i8 %c0, 123
  br i1 %iso, label %start, label %fail
start:
  %p1 = getelementptr inbounds i8, ptr %p0, i64 1
  br label %lp
lp:
  %cur = phi ptr [ %p1, %start ], [ %after_val, %next_pair ]
  %pw = call ptr @__json_skip_ws(ptr %cur)
  %cw = load i8, ptr %pw
  %isend = icmp eq i8 %cw, 125
  %isz = icmp eq i8 %cw, 0
  %stop = or i1 %isend, %isz
  br i1 %stop, label %fail, label %chk_com
chk_com:
  %iscom = icmp eq i8 %cw, 44
  br i1 %iscom, label %skip_com, label %expect_q
skip_com:
  %pc2 = getelementptr inbounds i8, ptr %pw, i64 1
  %pw2 = call ptr @__json_skip_ws(ptr %pc2)
  br label %expect_q
expect_q:
  %kq = phi ptr [ %pw, %chk_com ], [ %pw2, %skip_com ]
  %ck = load i8, ptr %kq
  %isq = icmp eq i8 %ck, 34
  br i1 %isq, label %cmp_key, label %fail
cmp_key:
  %kstart = getelementptr inbounds i8, ptr %kq, i64 1
  br label %klp
klp:
  %ki = phi i64 [ 0, %cmp_key ], [ %kni, %knext ]
  %kp = getelementptr inbounds i8, ptr %kstart, i64 %ki
  %kc = load i8, ptr %kp
  %done_len = icmp eq i64 %ki, %klen
  br i1 %done_len, label %chk_q_end, label %kcmp
kcmp:
  %ukp = getelementptr inbounds i8, ptr %key, i64 %ki
  %ukc = load i8, ptr %ukp
  %keq = icmp eq i8 %kc, %ukc
  br i1 %keq, label %knext, label %key_miss
knext:
  %kni = add i64 %ki, 1
  br label %klp
chk_q_end:
  %is_qe = icmp eq i8 %kc, 34
  br i1 %is_qe, label %find_col_hit, label %key_miss
key_miss:
  %after_k = call ptr @__json_skip_val(ptr %kq)
  %ac = call ptr @__json_skip_ws(ptr %after_k)
  %col_c = load i8, ptr %ac
  %is_c = icmp eq i8 %col_c, 58
  br i1 %is_c, label %skip_v, label %fail
skip_v:
  %vs = getelementptr inbounds i8, ptr %ac, i64 1
  %after_val = call ptr @__json_skip_val(ptr %vs)
  br label %next_pair
next_pair:
  br label %lp
find_col_hit:
  %after_kq = getelementptr inbounds i8, ptr %kp, i64 1
  %ac2 = call ptr @__json_skip_ws(ptr %after_kq)
  %col2 = load i8, ptr %ac2
  %is_c2 = icmp eq i8 %col2, 58
  br i1 %is_c2, label %ret_val, label %fail
ret_val:
  %vs2 = getelementptr inbounds i8, ptr %ac2, i64 1
  %vr = call ptr @__json_skip_ws(ptr %vs2)
  ret ptr %vr
fail:
  ret ptr null
}

define internal ptr @__json_arr_idx(ptr %arr, i64 %idx) {
entry:
  %p0 = call ptr @__json_skip_ws(ptr %arr)
  %c0 = load i8, ptr %p0
  %isb = icmp eq i8 %c0, 91
  br i1 %isb, label %start, label %fail
start:
  %p1 = getelementptr inbounds i8, ptr %p0, i64 1
  br label %lp
lp:
  %cur = phi ptr [ %p1, %start ], [ %nxt_elem, %next ]
  %ci = phi i64 [ 0, %start ], [ %ni, %next ]
  %pw = call ptr @__json_skip_ws(ptr %cur)
  %cw = load i8, ptr %pw
  %isend = icmp eq i8 %cw, 93
  %isz = icmp eq i8 %cw, 0
  %stop = or i1 %isend, %isz
  br i1 %stop, label %fail, label %chk_idx
chk_idx:
  %hit = icmp eq i64 %ci, %idx
  br i1 %hit, label %found, label %skip
found:
  ret ptr %pw
skip:
  %av = call ptr @__json_skip_val(ptr %pw)
  %aw = call ptr @__json_skip_ws(ptr %av)
  %ac = load i8, ptr %aw
  %iscom = icmp eq i8 %ac, 44
  br i1 %iscom, label %adv_com, label %fail
adv_com:
  %nxt_elem = getelementptr inbounds i8, ptr %aw, i64 1
  %ni = add i64 %ci, 1
  br label %next
next:
  br label %lp
fail:
  ret ptr null
}

define internal ptr @__json_extract(ptr %val) {
entry:
  %isnull = icmp eq ptr %val, null
  br i1 %isnull, label %empty, label %go
go:
  %p0 = call ptr @__json_skip_ws(ptr %val)
  %c0 = load i8, ptr %p0
  %isq = icmp eq i8 %c0, 34
  br i1 %isq, label %do_str, label %do_raw
do_str:
  %end_q = call ptr @__json_skip_val(ptr %p0)
  %p0i = ptrtoint ptr %p0 to i64
  %eqi = ptrtoint ptr %end_q to i64
  %rlen = sub i64 %eqi, %p0i
  %tot = add i64 %rlen, 4
  %out = call ptr @malloc(i64 %tot)
  %sp = getelementptr inbounds i8, ptr %p0, i64 1
  br label %slp
slp:
  %si = phi ptr [ %sp, %do_str ], [ %si_n, %s_adv ]
  %di = phi i64 [ 0, %do_str ], [ %di_n, %s_adv ]
  %sc = load i8, ptr %si
  %sz = icmp eq i8 %sc, 0
  %sq = icmp eq i8 %sc, 34
  %send = or i1 %sz, %sq
  br i1 %send, label %sdone, label %schk
schk:
  %se = icmp eq i8 %sc, 92
  br i1 %se, label %sesc, label %snormal
sesc:
  %si1 = getelementptr inbounds i8, ptr %si, i64 1
  %ec = load i8, ptr %si1
  %isn = icmp eq i8 %ec, 110
  %ist = icmp eq i8 %ec, 116
  %isr = icmp eq i8 %ec, 114
  %c1 = select i1 %isn, i8 10, i8 %ec
  %c2 = select i1 %ist, i8 9, i8 %c1
  %c3 = select i1 %isr, i8 13, i8 %c2
  %dp1 = getelementptr inbounds i8, ptr %out, i64 %di
  store i8 %c3, ptr %dp1
  %si_e = getelementptr inbounds i8, ptr %si, i64 2
  %di_e = add i64 %di, 1
  br label %s_adv
snormal:
  %dp2 = getelementptr inbounds i8, ptr %out, i64 %di
  store i8 %sc, ptr %dp2
  %si_1 = getelementptr inbounds i8, ptr %si, i64 1
  %di_1 = add i64 %di, 1
  br label %s_adv
s_adv:
  %si_n = phi ptr [ %si_e, %sesc ], [ %si_1, %snormal ]
  %di_n = phi i64 [ %di_e, %sesc ], [ %di_1, %snormal ]
  br label %slp
sdone:
  %fep = getelementptr inbounds i8, ptr %out, i64 %di
  store i8 0, ptr %fep
  ret ptr %out
do_raw:
  %end_r = call ptr @__json_skip_val(ptr %p0)
  %ri0 = ptrtoint ptr %p0 to i64
  %ri1 = ptrtoint ptr %end_r to i64
  %rl = sub i64 %ri1, %ri0
  %rtot = add i64 %rl, 1
  %rout = call ptr @malloc(i64 %rtot)
  call ptr @memcpy(ptr %rout, ptr %p0, i64 %rl)
  %rep = getelementptr inbounds i8, ptr %rout, i64 %rl
  store i8 0, ptr %rep
  ret ptr %rout
empty:
  ret ptr @.str_empty
}

define internal ptr @__json_get(ptr %json, ptr %path) {
entry:
  br label %seg_lp
seg_lp:
  %cur = phi ptr [ %json, %entry ], [ %nxt_cur, %seg_next ]
  %pp = phi ptr [ %path, %entry ], [ %nxt_pp, %seg_next ]
  %isnull = icmp eq ptr %cur, null
  br i1 %isnull, label %empty_ret, label %chk_p
chk_p:
  %pc = load i8, ptr %pp
  %pz = icmp eq i8 %pc, 0
  br i1 %pz, label %done_extract, label %scan_seg
scan_seg:
  br label %len_lp
len_lp:
  %si = phi i64 [ 0, %scan_seg ], [ %sni, %len_adv ]
  %sp = getelementptr inbounds i8, ptr %pp, i64 %si
  %sc = load i8, ptr %sp
  %sz = icmp eq i8 %sc, 0
  %sdot = icmp eq i8 %sc, 46
  %send = or i1 %sz, %sdot
  br i1 %send, label %seg_ready, label %len_adv
len_adv:
  %sni = add i64 %si, 1
  br label %len_lp
seg_ready:
  %is_num = icmp uge i8 %pc, 48
  %is_num2 = icmp ule i8 %pc, 57
  %digit = and i1 %is_num, %is_num2
  br i1 %digit, label %do_idx, label %do_key
do_idx:
  %idx64 = call i32 @atoi(ptr %pp)
  %idx_ext = sext i32 %idx64 to i64
  %arr_res = call ptr @__json_arr_idx(ptr %cur, i64 %idx_ext)
  br label %seg_adv
do_key:
  %key_res = call ptr @__json_find_key(ptr %cur, ptr %pp, i64 %si)
  br label %seg_adv
seg_adv:
  %nxt_cur = phi ptr [ %arr_res, %do_idx ], [ %key_res, %do_key ]
  %has_dot = icmp eq i8 %sc, 46
  %adv_off = select i1 %has_dot, i64 1, i64 0
  %tot_off = add i64 %si, %adv_off
  %nxt_pp = getelementptr inbounds i8, ptr %pp, i64 %tot_off
  br label %seg_next
seg_next:
  br label %seg_lp
done_extract:
  %res = call ptr @__json_extract(ptr %cur)
  ret ptr %res
empty_ret:
  ret ptr @.str_empty
}
