; LLVM-19 decimal: %Dec = {i128 mantissa, i32 scale}. value = m / 10^scale
%Dec = type { i128, i32 }
@.dfmt = private unnamed_addr constant [3 x i8] c"%s\00"
@.d0 = private unnamed_addr constant [2 x i8] c"0\00"

define internal ptr @dalloc(i128 %m, i32 %sc) {
entry:
  %p = call ptr @malloc(i64 16)
  %pm = getelementptr inbounds %Dec, ptr %p, i32 0, i32 0
  store i128 %m, ptr %pm
  %ps = getelementptr inbounds %Dec, ptr %p, i32 0, i32 1
  store i32 %sc, ptr %ps
  ret ptr %p
}

define internal i128 @pow10(i32 %k) {
entry:
  %acc = alloca i128
  store i128 1, ptr %acc
  %i = alloca i32
  store i32 0, ptr %i
  br label %loop
loop:
  %iv = load i32, ptr %i
  %lt = icmp slt i32 %iv, %k
  br i1 %lt, label %body, label %done
body:
  %a = load i128, ptr %acc
  %na = mul i128 %a, 10
  store i128 %na, ptr %acc
  %ni = add i32 %iv, 1
  store i32 %ni, ptr %i
  br label %loop
done:
  %r = load i128, ptr %acc
  ret i128 %r
}

define ptr @__dec_from_i128(i128 %v) {
entry:
  %p = call ptr @dalloc(i128 %v, i32 0)
  ret ptr %p
}

define ptr @__dec_from_f64(double %d) {
entry:
  %m = fptosi double %d to i128
  %p = call ptr @dalloc(i128 %m, i32 0)
  ret ptr %p
}

define i32 @__dec_cmp(ptr %a, ptr %b) {
entry:
  %ma = getelementptr inbounds %Dec, ptr %a, i32 0, i32 0
  %va = load i128, ptr %ma
  %sa = getelementptr inbounds %Dec, ptr %a, i32 0, i32 1
  %sca = load i32, ptr %sa
  %mb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 0
  %vb = load i128, ptr %mb
  %sb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 1
  %scb = load i32, ptr %sb
  %sgt = icmp sgt i32 %sca, %scb
  %sc = select i1 %sgt, i32 %sca, i32 %scb
  %da = sub i32 %sc, %sca
  %pa = call i128 @pow10(i32 %da)
  %va2 = mul i128 %va, %pa
  %db = sub i32 %sc, %scb
  %pb = call i128 @pow10(i32 %db)
  %vb2 = mul i128 %vb, %pb
  %l = icmp slt i128 %va2, %vb2
  %g = icmp sgt i128 %va2, %vb2
  %r1 = select i1 %l, i32 -1, i32 0
  %r2 = select i1 %g, i32 1, i32 %r1
  ret i32 %r2
}

define ptr @__dec_add(ptr %a, ptr %b) {
entry:
  %ma = getelementptr inbounds %Dec, ptr %a, i32 0, i32 0
  %va = load i128, ptr %ma
  %sa = getelementptr inbounds %Dec, ptr %a, i32 0, i32 1
  %sca = load i32, ptr %sa
  %mb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 0
  %vb = load i128, ptr %mb
  %sb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 1
  %scb = load i32, ptr %sb
  %gt = icmp sgt i32 %sca, %scb
  br i1 %gt, label %aUp, label %chk
aUp:
  ; sca > scb: приводим b (меньшая шкала) к шкале a
  %diff = sub i32 %sca, %scb
  %p10 = call i128 @pow10(i32 %diff)
  %vb2a = mul i128 %vb, %p10
  %sum = add i128 %va, %vb2a
  %r = call ptr @dalloc(i128 %sum, i32 %sca)
  ret ptr %r
chk:
  %gt2 = icmp sgt i32 %scb, %sca
  br i1 %gt2, label %bUp, label %same
bUp:
  ; scb > sca: приводим a (меньшая шкала) к шкале b
  %diff2 = sub i32 %scb, %sca
  %p10b = call i128 @pow10(i32 %diff2)
  %va2b = mul i128 %va, %p10b
  %sum2 = add i128 %va2b, %vb
  %r2 = call ptr @dalloc(i128 %sum2, i32 %scb)
  ret ptr %r2
same:
  %sum3 = add i128 %va, %vb
  %r3 = call ptr @dalloc(i128 %sum3, i32 %sca)
  ret ptr %r3
}

define ptr @__dec_sub(ptr %a, ptr %b) {
entry:
  %mb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 0
  %vb = load i128, ptr %mb
  %nb = sub i128 0, %vb
  %nbd = call ptr @dalloc(i128 %nb, i32 0)
  %sb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 1
  %scb = load i32, ptr %sb
  %ps = getelementptr inbounds %Dec, ptr %nbd, i32 0, i32 1
  store i32 %scb, ptr %ps
  %r = call ptr @__dec_add(ptr %a, ptr %nbd)
  ret ptr %r
}

define ptr @__dec_mul(ptr %a, ptr %b) {
entry:
  %ma = getelementptr inbounds %Dec, ptr %a, i32 0, i32 0
  %va = load i128, ptr %ma
  %sa = getelementptr inbounds %Dec, ptr %a, i32 0, i32 1
  %sca = load i32, ptr %sa
  %mb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 0
  %vb = load i128, ptr %mb
  %sb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 1
  %scb = load i32, ptr %sb
  %m = mul i128 %va, %vb
  %sc = add i32 %sca, %scb
  %r = call ptr @dalloc(i128 %m, i32 %sc)
  ret ptr %r
}

define ptr @__dec_div(ptr %a, ptr %b) {
entry:
  %ma = getelementptr inbounds %Dec, ptr %a, i32 0, i32 0
  %va = load i128, ptr %ma
  %sa = getelementptr inbounds %Dec, ptr %a, i32 0, i32 1
  %sca = load i32, ptr %sa
  %mb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 0
  %vb = load i128, ptr %mb
  %sb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 1
  %scb = load i32, ptr %sb
  ; num = va * 10^(scb+6) ; den = vb * 10^sca ; res = num/den, scale 6
  %e1 = add i32 %scb, 6
  %p1 = call i128 @pow10(i32 %e1)
  %num = mul i128 %va, %p1
  %p2 = call i128 @pow10(i32 %sca)
  %den = mul i128 %vb, %p2
  %q = sdiv i128 %num, %den
  %r = call ptr @dalloc(i128 %q, i32 6)
  ret ptr %r
}

define ptr @__dec_mod(ptr %a, ptr %b) {
entry:
  %ma = getelementptr inbounds %Dec, ptr %a, i32 0, i32 0
  %va = load i128, ptr %ma
  %sa = getelementptr inbounds %Dec, ptr %a, i32 0, i32 1
  %sca = load i32, ptr %sa
  %mb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 0
  %vb = load i128, ptr %mb
  %sb = getelementptr inbounds %Dec, ptr %b, i32 0, i32 1
  %scb = load i32, ptr %sb
  %sgt = icmp sgt i32 %sca, %scb
  %sc = select i1 %sgt, i32 %sca, i32 %scb
  %da = sub i32 %sc, %sca
  %pa = call i128 @pow10(i32 %da)
  %va2 = mul i128 %va, %pa
  %db = sub i32 %sc, %scb
  %pb = call i128 @pow10(i32 %db)
  %vb2 = mul i128 %vb, %pb
  %r = srem i128 %va2, %vb2
  %rr = call ptr @dalloc(i128 %r, i32 %sc)
  ret ptr %rr
}

define ptr @__dec_tostr(ptr %a) {
entry:
  %ma = getelementptr inbounds %Dec, ptr %a, i32 0, i32 0
  %v = load i128, ptr %ma
  %sa = getelementptr inbounds %Dec, ptr %a, i32 0, i32 1
  %sc = load i32, ptr %sa
  %isz = icmp eq i32 %sc, 0
  br i1 %isz, label %intonly, label %frac
intonly:
  %buf = call ptr @malloc(i64 64)
  call i32 (ptr, i64, ptr, ...) @snprintf(ptr %buf, i64 64, ptr @.sc_lld, i128 %v)
  ret ptr %buf
frac:
  %neg = icmp slt i128 %v, 0
  %av = sub i128 0, %v
  %m = select i1 %neg, i128 %av, i128 %v
  %p = call i128 @pow10(i32 %sc)
  %ip = sdiv i128 %m, %p
  %fp = srem i128 %m, %p
  %ip64 = trunc i128 %ip to i64
  %fp64 = trunc i128 %fp to i64
  %buf2 = call ptr @malloc(i64 160)
  %sign = select i1 %neg, ptr @.dminus, ptr @.dempty
  call i32 (ptr, i64, ptr, ...) @snprintf(ptr %buf2, i64 160, ptr @.dfmt2, ptr %sign, i64 %ip64, i32 %sc, i64 %fp64)
  ret ptr %buf2
}


@.dfmt2 = private unnamed_addr constant [14 x i8] c"%s%lld.%0*lld\00"
@.dminus = private unnamed_addr constant [2 x i8] c"-\00"
@.dempty = private unnamed_addr constant [1 x i8] c"\00"

define void @__dec_print(ptr %a) {
entry:
  %s = call ptr @__dec_tostr(ptr %a)
  call i32 (ptr, ...) @printf(ptr @.dfmt, ptr %s)
  ret void
}


define i128 @__dec_to_i128(ptr %a) {
entry:
  %m = getelementptr inbounds %Dec, ptr %a, i32 0, i32 0
  %v = load i128, ptr %m
  %s = getelementptr inbounds %Dec, ptr %a, i32 0, i32 1
  %sc = load i32, ptr %s
  %p = call i128 @pow10(i32 %sc)
  %r = sdiv i128 %v, %p
  ret i128 %r
}
