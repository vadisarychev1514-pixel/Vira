; Arena runtime: bump-allocator with chunk chain and generations.
;
; Arena layout (24 bytes):
;   +0  head: ptr   (current chunk, null if empty)
;   +8  gen:  i64   (generation, incremented on reset)
;   +16 id:   i64   (unique arena id)
;
; Chunk layout (32 bytes header + payload):
;   +0  base: ptr
;   +8  bump: ptr
;   +16 end:  ptr
;   +24 prev: ptr
;
; Handle layout (24 bytes):
;   +0  id:  i64
;   +8  ptr: ptr
;   +16 gen: i64

@__ar_id_counter = internal global i64 0

define dso_local ptr @__ar_new() {
entry:
  %a = call ptr @malloc(i64 24)
  store ptr null, ptr %a, align 8
  %gp = getelementptr inbounds i8, ptr %a, i64 8
  store i64 1, ptr %gp, align 8
  %ip = getelementptr inbounds i8, ptr %a, i64 16
  %id = load i64, ptr @__ar_id_counter
  %nid = add i64 %id, 1
  store i64 %nid, ptr @__ar_id_counter
  store i64 %nid, ptr %ip, align 8
  ret ptr %a
}

define internal ptr @__ar_chunk_new(i64 %size) {
entry:
  %min = icmp ult i64 %size, 65536
  %cs = select i1 %min, i64 65536, i64 %size
  %total = add i64 %cs, 32
  %c = call ptr @malloc(i64 %total)
  %base = getelementptr inbounds i8, ptr %c, i64 32
  store ptr %base, ptr %c, align 8
  %bp = getelementptr inbounds i8, ptr %c, i64 8
  store ptr %base, ptr %bp, align 8
  %ep = getelementptr inbounds i8, ptr %c, i64 16
  %end = getelementptr inbounds i8, ptr %base, i64 %cs
  store ptr %end, ptr %ep, align 8
  %pp = getelementptr inbounds i8, ptr %c, i64 24
  store ptr null, ptr %pp, align 8
  ret ptr %c
}

define dso_local ptr @__ar_alloc(ptr %a, i64 %size, i64 %align) alwaysinline {
entry:
  %head0 = load ptr, ptr %a, align 8
  %isnull = icmp eq ptr %head0, null
  br i1 %isnull, label %mk, label %fit

mk:
  %c0 = call ptr @__ar_chunk_new(i64 %size)
  store ptr %c0, ptr %a, align 8
  br label %fit

fit:
  %h = load ptr, ptr %a, align 8
  %bp = getelementptr inbounds i8, ptr %h, i64 8
  %bump = load ptr, ptr %bp, align 8
  %ep = getelementptr inbounds i8, ptr %h, i64 16
  %end = load ptr, ptr %ep, align 8
  %m = sub i64 %align, 1
  %sup = add i64 %size, %m
  %neg = sub i64 0, %align
  %al = and i64 %sup, %neg
  %ovf = icmp ult i64 %al, %size
  br i1 %ovf, label %fail, label %chk

chk:
  %np = getelementptr inbounds i8, ptr %bump, i64 %al
  %fits = icmp ule ptr %np, %end
  br i1 %fits, label %give, label %grow

grow:
  %cn = call ptr @__ar_chunk_new(i64 %size)
  %hpp = getelementptr inbounds i8, ptr %cn, i64 24
  store ptr %h, ptr %hpp, align 8
  store ptr %cn, ptr %a, align 8
  %bn = load ptr, ptr %cn, align 8
  %bnp = getelementptr inbounds i8, ptr %cn, i64 8
  %nnp = getelementptr inbounds i8, ptr %bn, i64 %al
  store ptr %nnp, ptr %bnp, align 8
  ret ptr %bn

give:
  store ptr %np, ptr %bp, align 8
  ret ptr %bump

fail:
  ret ptr null
}

define dso_local void @__ar_reset(ptr %a) {
entry:
  %gp = getelementptr inbounds i8, ptr %a, i64 8
  %g = load i64, ptr %gp, align 8
  %ng = add i64 %g, 1
  store i64 %ng, ptr %gp, align 8
  %head = load ptr, ptr %a, align 8
  br label %loop

loop:
  %c = phi ptr [ %head, %entry ], [ %pv, %body ]
  %done = icmp eq ptr %c, null
  br i1 %done, label %exit, label %body

body:
  %base = load ptr, ptr %c, align 8
  %bp = getelementptr inbounds i8, ptr %c, i64 8
  store ptr %base, ptr %bp, align 8
  %pp = getelementptr inbounds i8, ptr %c, i64 24
  %pv = load ptr, ptr %pp, align 8
  br label %loop

exit:
  ret void
}

define dso_local void @__ar_free(ptr %a) {
entry:
  %head = load ptr, ptr %a, align 8
  br label %loop

loop:
  %c = phi ptr [ %head, %entry ], [ %pv, %body ]
  %done = icmp eq ptr %c, null
  br i1 %done, label %exit, label %body

body:
  %pp = getelementptr inbounds i8, ptr %c, i64 24
  %pv = load ptr, ptr %pp, align 8
  call void @free(ptr %c)
  br label %loop

exit:
  call void @free(ptr %a)
  ret void
}

define dso_local i32 @__ar_contains(ptr %a, ptr %p) {
entry:
  %an = icmp eq ptr %a, null
  br i1 %an, label %no, label %ld
ld:
  %head = load ptr, ptr %a, align 8
  br label %loop

loop:
  %c = phi ptr [ %head, %ld ], [ %pv, %next ]
  %done = icmp eq ptr %c, null
  br i1 %done, label %no, label %body

body:
  %base = load ptr, ptr %c, align 8
  %ep = getelementptr inbounds i8, ptr %c, i64 16
  %end = load ptr, ptr %ep, align 8
  %ge = icmp uge ptr %p, %base
  %lt = icmp ult ptr %p, %end
  %in = and i1 %ge, %lt
  br i1 %in, label %yes, label %next

next:
  %pp = getelementptr inbounds i8, ptr %c, i64 24
  %pv = load ptr, ptr %pp, align 8
  br label %loop

yes:
  ret i32 1

no:
  ret i32 0
}

define dso_local ptr @__ar_handle(ptr %a, i64 %size, i64 %align) {
entry:
  %p = call ptr @__ar_alloc(ptr %a, i64 %size, i64 %align)
  %h = call ptr @malloc(i64 24)
  %ip = getelementptr inbounds i8, ptr %a, i64 16
  %id = load i64, ptr %ip, align 8
  store i64 %id, ptr %h, align 8
  %pp = getelementptr inbounds i8, ptr %h, i64 8
  store ptr %p, ptr %pp, align 8
  %gp = getelementptr inbounds i8, ptr %h, i64 16
  %gpa = getelementptr inbounds i8, ptr %a, i64 8
  %g = load i64, ptr %gpa, align 8
  store i64 %g, ptr %gp, align 8
  ret ptr %h
}

define dso_local ptr @__ar_at(ptr %a, ptr %h) {
entry:
  %hid = load i64, ptr %h, align 8
  %aidp = getelementptr inbounds i8, ptr %a, i64 16
  %aid = load i64, ptr %aidp, align 8
  %idok = icmp eq i64 %hid, %aid
  br i1 %idok, label %chkgen, label %bad

chkgen:
  %hgp = getelementptr inbounds i8, ptr %h, i64 16
  %hg = load i64, ptr %hgp, align 8
  %agp = getelementptr inbounds i8, ptr %a, i64 8
  %ag = load i64, ptr %agp, align 8
  %gok = icmp eq i64 %hg, %ag
  br i1 %gok, label %chkptr, label %bad

chkptr:
  %hp = getelementptr inbounds i8, ptr %h, i64 8
  %p = load ptr, ptr %hp, align 8
  %in = call i32 @__ar_contains(ptr %a, ptr %p)
  %inok = icmp ne i32 %in, 0
  br i1 %inok, label %ok, label %bad

ok:
  ret ptr %p

bad:
  ret ptr null
}
; StrBuf: { data: ptr, len: i64, cap: i64 }
define dso_local ptr @__sb_new() {
  %z = call ptr @malloc(i64 24)
  store ptr null, ptr %z, align 8
  %zp = getelementptr inbounds i8, ptr %z, i64 8
  store i64 0, ptr %zp, align 8
  %zcp = getelementptr inbounds i8, ptr %z, i64 16
  store i64 0, ptr %zcp, align 8
  ret ptr %z
}



define dso_local void @__sb_append(ptr %b, ptr %s) {
  %dp = getelementptr inbounds i8, ptr %b, i64 0
  %lp = getelementptr inbounds i8, ptr %b, i64 8
  %cp = getelementptr inbounds i8, ptr %b, i64 16
  %len = load i64, ptr %lp
  %cap = load i64, ptr %cp
  %sl = call i64 @strlen(ptr %s)
  %need = add i64 %len, %sl
  %need1 = add i64 %need, 1
  %fits = icmp ule i64 %need1, %cap
  br i1 %fits, label %copy, label %grow
grow:
  %nc = mul i64 %cap, 2
  %big = icmp ult i64 %nc, %need1
  %nc2 = select i1 %big, i64 %need1, i64 %nc
  %data = load ptr, ptr %dp
  %nd = call ptr @realloc(ptr %data, i64 %nc2)
  store ptr %nd, ptr %dp
  store i64 %nc2, ptr %cp
  br label %copy
copy:
  %d2 = load ptr, ptr %dp
  %off = getelementptr inbounds i8, ptr %d2, i64 %len
  call ptr @memcpy(ptr %off, ptr %s, i64 %sl)
  %nn = add i64 %len, %sl
  store i64 %nn, ptr %lp
  ret void
}

define dso_local ptr @__sb_str(ptr %b) {
  %lp = getelementptr inbounds i8, ptr %b, i64 8
  %len = load i64, ptr %lp
  %dp = getelementptr inbounds i8, ptr %b, i64 0
  %d = load ptr, ptr %dp
  %isn = icmp eq ptr %d, null
  br i1 %isn, label %empty, label %nonempty
empty:
  ret ptr @.str_empty
nonempty:
  %ep = getelementptr inbounds i8, ptr %d, i64 %len
  store i8 0, ptr %ep
  ret ptr %d
}
