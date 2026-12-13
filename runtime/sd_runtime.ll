
define dso_local noalias noundef ptr @__dict_new() local_unnamed_addr {
  %1 = tail call noalias dereferenceable_or_null(16) ptr @malloc(i64 noundef 16)
  %2 = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  %3 = tail call noalias dereferenceable_or_null(128) ptr @malloc(i64 noundef 128)
  store ptr %3, ptr %2, align 8
  %4 = getelementptr inbounds nuw i8, ptr %2, i64 8
  store i64 0, ptr %4, align 8
  %5 = getelementptr inbounds nuw i8, ptr %2, i64 16
  store i64 16, ptr %5, align 8
  %6 = getelementptr inbounds nuw i8, ptr %2, i64 24
  store i64 1, ptr %6, align 8
  store ptr %2, ptr %1, align 8
  %7 = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  %8 = tail call noalias dereferenceable_or_null(128) ptr @malloc(i64 noundef 128)
  store ptr %8, ptr %7, align 8
  %9 = getelementptr inbounds nuw i8, ptr %7, i64 8
  store i64 0, ptr %9, align 8
  %10 = getelementptr inbounds nuw i8, ptr %7, i64 16
  store i64 16, ptr %10, align 8
  %11 = getelementptr inbounds nuw i8, ptr %7, i64 24
  store i64 1, ptr %11, align 8
  %12 = getelementptr inbounds nuw i8, ptr %1, i64 8
  store ptr %7, ptr %12, align 8
  ret ptr %1
}


define dso_local void @__dict_set(ptr noundef readonly %0, ptr noundef readonly %1, i64 noundef %2) local_unnamed_addr {
  %4 = load ptr, ptr %0, align 8
  %5 = load ptr, ptr %4, align 8
  %6 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %7 = load ptr, ptr %6, align 8
  %8 = load ptr, ptr %7, align 8
  %9 = getelementptr inbounds nuw i8, ptr %4, i64 8
  %10 = load i64, ptr %9, align 8
  %11 = icmp sgt i64 %10, 0
  br i1 %11, label %12, label %23

12:                                               ; preds = %3, %20
  %13 = phi i64 [ %21, %20 ], [ 0, %3 ]
  %14 = getelementptr inbounds nuw ptr, ptr %5, i64 %13
  %15 = load ptr, ptr %14, align 8
  %16 = tail call i32 @strcmp(ptr noundef nonnull dereferenceable(1) %15, ptr noundef nonnull dereferenceable(1) %1)
  %17 = icmp eq i32 %16, 0
  br i1 %17, label %18, label %20

18:                                               ; preds = %12
  %19 = getelementptr inbounds nuw i64, ptr %8, i64 %13
  store i64 %2, ptr %19, align 8
  br label %57

20:                                               ; preds = %12
  %21 = add nuw nsw i64 %13, 1
  %22 = icmp eq i64 %21, %10
  br i1 %22, label %23, label %12

23:                                               ; preds = %20, %3
  %24 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %1)
  %25 = add i64 %24, 1
  %26 = tail call noalias ptr @malloc(i64 noundef %25)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %26, ptr nonnull align 1 %1, i64 %25, i1 false)
  %27 = getelementptr inbounds nuw i8, ptr %4, i64 16
  %28 = load i64, ptr %27, align 8
  %29 = icmp slt i64 %10, %28
  br i1 %29, label %35, label %30

30:                                               ; preds = %23
  %31 = shl nsw i64 %28, 1
  store i64 %31, ptr %27, align 8
  %32 = shl nsw i64 %28, 4
  %33 = tail call ptr @realloc(ptr noundef %5, i64 noundef %32)
  store ptr %33, ptr %4, align 8
  %34 = load i64, ptr %9, align 8
  br label %35

35:                                               ; preds = %23, %30
  %36 = phi i64 [ %34, %30 ], [ %10, %23 ]
  %37 = phi ptr [ %33, %30 ], [ %5, %23 ]
  %38 = add nsw i64 %36, 1
  store i64 %38, ptr %9, align 8
  %39 = getelementptr inbounds ptr, ptr %37, i64 %36
  store ptr %26, ptr %39, align 8
  %40 = load ptr, ptr %6, align 8
  %41 = getelementptr inbounds nuw i8, ptr %40, i64 8
  %42 = load i64, ptr %41, align 8
  %43 = getelementptr inbounds nuw i8, ptr %40, i64 16
  %44 = load i64, ptr %43, align 8
  %45 = icmp slt i64 %42, %44
  %46 = load ptr, ptr %40, align 8
  br i1 %45, label %52, label %47

47:                                               ; preds = %35
  %48 = shl nsw i64 %44, 1
  store i64 %48, ptr %43, align 8
  %49 = shl nsw i64 %44, 4
  %50 = tail call ptr @realloc(ptr noundef %46, i64 noundef %49)
  store ptr %50, ptr %40, align 8
  %51 = load i64, ptr %41, align 8
  br label %52

52:                                               ; preds = %35, %47
  %53 = phi i64 [ %51, %47 ], [ %42, %35 ]
  %54 = phi ptr [ %50, %47 ], [ %46, %35 ]
  %55 = add nsw i64 %53, 1
  store i64 %55, ptr %41, align 8
  %56 = getelementptr inbounds i64, ptr %54, i64 %53
  store i64 %2, ptr %56, align 8
  br label %57

57:                                               ; preds = %18, %52
  ret void
}




define dso_local i64 @__dict_get(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = load ptr, ptr %3, align 8
  %5 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %6 = load ptr, ptr %5, align 8
  %7 = load ptr, ptr %6, align 8
  %8 = getelementptr inbounds nuw i8, ptr %3, i64 8
  %9 = load i64, ptr %8, align 8
  %10 = icmp sgt i64 %9, 0
  br i1 %10, label %11, label %23

11:                                               ; preds = %2, %20
  %12 = phi i64 [ %21, %20 ], [ 0, %2 ]
  %13 = getelementptr inbounds nuw ptr, ptr %4, i64 %12
  %14 = load ptr, ptr %13, align 8
  %15 = tail call i32 @strcmp(ptr noundef nonnull dereferenceable(1) %14, ptr noundef nonnull dereferenceable(1) %1)
  %16 = icmp eq i32 %15, 0
  br i1 %16, label %17, label %20

17:                                               ; preds = %11
  %18 = getelementptr inbounds nuw i64, ptr %7, i64 %12
  %19 = load i64, ptr %18, align 8
  br label %23

20:                                               ; preds = %11
  %21 = add nuw nsw i64 %12, 1
  %22 = icmp eq i64 %21, %9
  br i1 %22, label %23, label %11

23:                                               ; preds = %20, %2, %17
  %24 = phi i64 [ %19, %17 ], [ 0, %2 ], [ 0, %20 ]
  ret i64 %24
}

define dso_local signext range(i8 0, 2) i8 @__dict_has(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = load ptr, ptr %3, align 8
  %5 = getelementptr inbounds nuw i8, ptr %3, i64 8
  %6 = load i64, ptr %5, align 8
  %7 = icmp sgt i64 %6, 0
  br i1 %7, label %11, label %17

8:                                                ; preds = %11
  %9 = add nuw nsw i64 %12, 1
  %10 = icmp eq i64 %9, %6
  br i1 %10, label %17, label %11

11:                                               ; preds = %2, %8
  %12 = phi i64 [ %9, %8 ], [ 0, %2 ]
  %13 = getelementptr inbounds nuw ptr, ptr %4, i64 %12
  %14 = load ptr, ptr %13, align 8
  %15 = tail call i32 @strcmp(ptr noundef nonnull dereferenceable(1) %14, ptr noundef nonnull dereferenceable(1) %1)
  %16 = icmp eq i32 %15, 0
  br i1 %16, label %17, label %8

17:                                               ; preds = %8, %11, %2
  %18 = phi i8 [ 0, %2 ], [ 1, %11 ], [ 0, %8 ]
  ret i8 %18
}

define dso_local i64 @__dict_len(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load ptr, ptr %0, align 8
  %3 = getelementptr inbounds nuw i8, ptr %2, i64 8
  %4 = load i64, ptr %3, align 8
  ret i64 %4
}

declare dso_local ptr @memchr(ptr noundef, i32 noundef, i64 noundef) local_unnamed_addr

define internal noalias noundef ptr @__str_split_fast(ptr noundef nonnull %s, ptr noundef nonnull readonly %sep, i64 noundef %seplen, i64 noundef %slen) local_unnamed_addr {
entry:
  %hdr = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  %an = add nuw nsw i64 %slen, 1
  %arena = tail call noalias noundef ptr @malloc(i64 noundef %an)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %arena, ptr nonnull align 1 %s, i64 %an, i1 false)
  %arr0 = tail call noalias noundef ptr @malloc(i64 noundef 64)
  %is1 = icmp eq i64 %seplen, 1
  br i1 %is1, label %chk1, label %fill
chk1:
  %ch = load i8, ptr %sep, align 1
  %chz = icmp eq i8 %ch, 0
  br i1 %chz, label %fill, label %fill1
fill:
  %fs = phi i64 [ 0, %entry ], [ 0, %chk1 ], [ %fnext, %nosep ]
  %fi = phi i64 [ 0, %entry ], [ 0, %chk1 ], [ %fi1, %nosep ]
  %cap = phi i64 [ 8, %entry ], [ 8, %chk1 ], [ %capn, %nosep ]
  %arr = phi ptr [ %arr0, %entry ], [ %arr0, %chk1 ], [ %arrn, %nosep ]
  %fsge = getelementptr i8, ptr %s, i64 %fs
  %fp = tail call ptr @strstr(ptr noundef nonnull %fsge, ptr noundef nonnull readonly %sep)
  %fnull = icmp eq ptr %fp, null
  br i1 %fnull, label %ftail, label %fsep
fsep:
  %fdst = ptrtoint ptr %fp to i64
  %fsrc = ptrtoint ptr %s to i64
  %foff = sub i64 %fdst, %fsrc
  %fi1 = add nuw nsw i64 %fi, 1
  %full = icmp uge i64 %fi1, %cap
  br i1 %full, label %grow, label %nosep
grow:
  %cap2 = shl i64 %cap, 1
  %as2 = shl i64 %cap2, 3
  %arr2 = tail call ptr @realloc(ptr %arr, i64 %as2)
  br label %nosep
nosep:
  %capn = phi i64 [ %cap, %fsep ], [ %cap2, %grow ]
  %arrn = phi ptr [ %arr, %fsep ], [ %arr2, %grow ]
  %fslot = getelementptr ptr, ptr %arrn, i64 %fi
  %fa = getelementptr i8, ptr %arena, i64 %fs
  store ptr %fa, ptr %fslot, align 8
  %fz = getelementptr i8, ptr %arena, i64 %foff
  store i8 0, ptr %fz, align 1
  %fnext = add i64 %foff, %seplen
  br label %fill
ftail:
  %tfa = getelementptr i8, ptr %arena, i64 %fs
  %fslot2 = getelementptr ptr, ptr %arr, i64 %fi
  store ptr %tfa, ptr %fslot2, align 8
  %cnt = add nuw nsw i64 %fi, 1
  store ptr %arr, ptr %hdr, align 8
  %h8 = getelementptr i8, ptr %hdr, i64 8
  store i64 %cnt, ptr %h8, align 8
  %h16 = getelementptr i8, ptr %hdr, i64 16
  store i64 %cnt, ptr %h16, align 8
  %h24 = getelementptr i8, ptr %hdr, i64 24
  store i64 1, ptr %h24, align 8
  ret ptr %hdr
fill1:
  %fs1 = phi i64 [ 0, %chk1 ], [ %fnext1, %nosep1 ]
  %fi1p = phi i64 [ 0, %chk1 ], [ %fi1n, %nosep1 ]
  %cap1 = phi i64 [ 8, %chk1 ], [ %capn1, %nosep1 ]
  %arr1 = phi ptr [ %arr0, %chk1 ], [ %arrn1, %nosep1 ]
  br label %scan
scan:
  %off = phi i64 [ 0, %fill1 ], [ %off1, %scanbody ]
  %idx = add i64 %fs1, %off
  %sp = getelementptr inbounds nuw i8, ptr %s, i64 %idx
  %cb = load i8, ptr %sp, align 1
  %eq = icmp eq i8 %cb, %ch
  br i1 %eq, label %fsep1, label %scanbody
scanbody:
  %off1 = add i64 %off, 1
  %rem = sub i64 %slen, %fs1
  %has = icmp ult i64 %off1, %rem
  br i1 %has, label %scan, label %ftail1
fsep1:
  %fi1n = add nuw nsw i64 %fi1p, 1
  %full1 = icmp uge i64 %fi1n, %cap1
  br i1 %full1, label %grow1, label %nosep1
grow1:
  %cap21 = shl i64 %cap1, 1
  %as21 = shl i64 %cap21, 3
  %arr21 = tail call ptr @realloc(ptr %arr1, i64 %as21)
  br label %nosep1
nosep1:
  %capn1 = phi i64 [ %cap1, %fsep1 ], [ %cap21, %grow1 ]
  %arrn1 = phi ptr [ %arr1, %fsep1 ], [ %arr21, %grow1 ]
  %fslot1 = getelementptr ptr, ptr %arrn1, i64 %fi1p
  %fa1 = getelementptr i8, ptr %arena, i64 %fs1
  store ptr %fa1, ptr %fslot1, align 8
  %fz1 = getelementptr i8, ptr %arena, i64 %idx
  store i8 0, ptr %fz1, align 1
  %fnext1 = add i64 %idx, 1
  br label %fill1
ftail1:
  %tfa1 = getelementptr i8, ptr %arena, i64 %fs1
  %fslot21 = getelementptr ptr, ptr %arr1, i64 %fi1p
  store ptr %tfa1, ptr %fslot21, align 8
  %cnt1 = add nuw nsw i64 %fi1p, 1
  store ptr %arr1, ptr %hdr, align 8
  %h81 = getelementptr i8, ptr %hdr, i64 8
  store i64 %cnt1, ptr %h81, align 8
  %h161 = getelementptr i8, ptr %hdr, i64 16
  store i64 %cnt1, ptr %h161, align 8
  %h241 = getelementptr i8, ptr %hdr, i64 24
  store i64 1, ptr %h241, align 8
  ret ptr %hdr
}


define dso_local noalias noundef ptr @__str_split(ptr noundef %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  %4 = tail call noalias dereferenceable_or_null(64) ptr @malloc(i64 noundef 64)
  store ptr %4, ptr %3, align 8
  %5 = getelementptr inbounds nuw i8, ptr %3, i64 8
  store i64 0, ptr %5, align 8
  %6 = getelementptr inbounds nuw i8, ptr %3, i64 16
  store i64 8, ptr %6, align 8
  %7 = getelementptr inbounds nuw i8, ptr %3, i64 24
  store i64 1, ptr %7, align 8
  %8 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %1)
  %9 = icmp eq i64 %8, 0
  br i1 %9, label %13, label %FAST

FAST:
  %fsn = tail call i64 @strlen(ptr noundef nonnull %0)
  %fsr = tail call noalias noundef ptr @__str_split_fast(ptr noundef nonnull %0, ptr noundef nonnull readonly %1, i64 noundef %8, i64 noundef %fsn)
  ret ptr %fsr

10:                                               ; preds = %2
  %11 = tail call ptr @strstr(ptr noundef nonnull dereferenceable(1) %0, ptr noundef nonnull dereferenceable(1) %1)
  %12 = icmp eq ptr %11, null
  br i1 %12, label %39, label %56

13:                                               ; preds = %2
  %14 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %15 = icmp eq i64 %14, 0
  br i1 %15, label %82, label %16

16:                                               ; preds = %13, %30
  %17 = phi ptr [ %31, %30 ], [ %4, %13 ]
  %18 = phi i64 [ %32, %30 ], [ 8, %13 ]
  %19 = phi i64 [ %33, %30 ], [ 0, %13 ]
  %20 = phi i64 [ %35, %30 ], [ 0, %13 ]
  %21 = tail call noalias dereferenceable_or_null(2) ptr @malloc(i64 noundef 2)
  %22 = getelementptr inbounds nuw i8, ptr %0, i64 %20
  %23 = load i8, ptr %22, align 1
  store i8 %23, ptr %21, align 1
  %24 = getelementptr inbounds nuw i8, ptr %21, i64 1
  store i8 0, ptr %24, align 1
  %25 = icmp slt i64 %19, %18
  br i1 %25, label %30, label %26

26:                                               ; preds = %16
  %27 = shl nsw i64 %18, 1
  %28 = shl nsw i64 %18, 4
  %29 = tail call ptr @realloc(ptr noundef %17, i64 noundef %28)
  br label %30

30:                                               ; preds = %16, %26
  %31 = phi ptr [ %29, %26 ], [ %17, %16 ]
  %32 = phi i64 [ %27, %26 ], [ %18, %16 ]
  %33 = add nuw nsw i64 %19, 1
  %34 = getelementptr inbounds nuw ptr, ptr %31, i64 %19
  store ptr %21, ptr %34, align 8
  %35 = add nuw i64 %20, 1
  %36 = icmp eq i64 %35, %14
  br i1 %36, label %81, label %16

37:                                               ; preds = %73
  store i64 %75, ptr %6, align 8
  %38 = load ptr, ptr %3, align 8
  br label %39

39:                                               ; preds = %37, %10
  %40 = phi ptr [ %38, %37 ], [ %4, %10 ]
  %41 = phi i64 [ %75, %37 ], [ 8, %10 ]
  %42 = phi i64 [ %76, %37 ], [ 0, %10 ]
  %43 = phi ptr [ %78, %37 ], [ %0, %10 ]
  %44 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %43)
  %45 = add i64 %44, 1
  %46 = tail call noalias ptr @malloc(i64 noundef %45)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %46, ptr nonnull align 1 %43, i64 %45, i1 false)
  %47 = icmp slt i64 %42, %41
  br i1 %47, label %52, label %48

48:                                               ; preds = %39
  %49 = shl nsw i64 %41, 1
  store i64 %49, ptr %6, align 8
  %50 = shl nsw i64 %41, 4
  %51 = tail call ptr @realloc(ptr noundef %40, i64 noundef %50)
  store ptr %51, ptr %3, align 8
  br label %52

52:                                               ; preds = %48, %39
  %53 = phi ptr [ %51, %48 ], [ %40, %39 ]
  %54 = add nsw i64 %42, 1
  store i64 %54, ptr %5, align 8
  %55 = getelementptr inbounds ptr, ptr %53, i64 %42
  store ptr %46, ptr %55, align 8
  br label %82

56:                                               ; preds = %10, %73
  %57 = phi ptr [ %74, %73 ], [ %4, %10 ]
  %58 = phi i64 [ %75, %73 ], [ 8, %10 ]
  %59 = phi i64 [ %76, %73 ], [ 0, %10 ]
  %60 = phi ptr [ %79, %73 ], [ %11, %10 ]
  %61 = phi ptr [ %78, %73 ], [ %0, %10 ]
  %62 = ptrtoint ptr %60 to i64
  %63 = ptrtoint ptr %61 to i64
  %64 = sub i64 %62, %63
  %65 = add i64 %64, 1
  %66 = tail call noalias ptr @malloc(i64 noundef %65)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %66, ptr nonnull align 1 %61, i64 %64, i1 false)
  %67 = getelementptr inbounds nuw i8, ptr %66, i64 %64
  store i8 0, ptr %67, align 1
  %68 = icmp slt i64 %59, %58
  br i1 %68, label %73, label %69

69:                                               ; preds = %56
  %70 = shl nsw i64 %58, 1
  %71 = shl nsw i64 %58, 4
  %72 = tail call ptr @realloc(ptr noundef %57, i64 noundef %71)
  store ptr %72, ptr %3, align 8
  br label %73

73:                                               ; preds = %69, %56
  %74 = phi ptr [ %72, %69 ], [ %57, %56 ]
  %75 = phi i64 [ %70, %69 ], [ %58, %56 ]
  %76 = add nuw nsw i64 %59, 1
  %77 = getelementptr inbounds nuw ptr, ptr %74, i64 %59
  store ptr %66, ptr %77, align 8
  %78 = getelementptr inbounds nuw i8, ptr %60, i64 %8
  %79 = tail call ptr @strstr(ptr noundef nonnull dereferenceable(1) %78, ptr noundef nonnull dereferenceable(1) %1)
  %80 = icmp eq ptr %79, null
  br i1 %80, label %37, label %56

81:                                               ; preds = %30
  store i64 %33, ptr %5, align 8
  store i64 %32, ptr %6, align 8
  store ptr %31, ptr %3, align 8
  br label %82

82:                                               ; preds = %13, %81, %52
  ret ptr %3
}

declare dso_local ptr @strstr(ptr noundef, ptr noundef) local_unnamed_addr

define dso_local noalias noundef ptr @__str_join(ptr noundef readonly %arr, ptr noundef readonly %sep) local_unnamed_addr {
entry:
  %data = load ptr, ptr %arr, align 8
  %lenp = getelementptr inbounds nuw i8, ptr %arr, i64 8
  %n = load i64, ptr %lenp, align 8
  %n0 = icmp eq i64 %n, 0
  br i1 %n0, label %empty, label %init
empty:
  %eb = tail call noalias ptr @malloc(i64 noundef 1)
  store i8 0, ptr %eb, align 1
  ret ptr %eb
init:
  %seplen = tail call i64 @strlen(ptr noundef nonnull readonly %sep)
  %sepch = load i8, ptr %sep, align 1
  %cap0 = shl i64 %n, 4
  %capmin = add i64 %seplen, 32
  %capgt = icmp ugt i64 %cap0, %capmin
  %cap = select i1 %capgt, i64 %cap0, i64 %capmin
  %buf0 = tail call noalias ptr @malloc(i64 noundef %cap)
  br label %loop
loop:
  %i = phi i64 [ 0, %init ], [ %inext, %tail ]
  %pos = phi i64 [ 0, %init ], [ %pos2, %tail ]
  %buf = phi ptr [ %buf0, %init ], [ %buf2, %tail ]
  %cp = phi i64 [ %cap, %init ], [ %cpf, %tail ]
  %slot = getelementptr inbounds ptr, ptr %data, i64 %i
  %ep = load ptr, ptr %slot, align 8
  %inext = add i64 %i, 1
  %islast = icmp eq i64 %inext, %n
  br label %copyloop
copyloop:
  %k = phi i64 [ 0, %loop ], [ %k1, %doload ]
  %bufc = phi ptr [ %buf, %loop ], [ %buf2, %doload ]
  %cpc = phi i64 [ %cp, %loop ], [ %cpf, %doload ]
  %idx = add i64 %pos, %k
  %full = icmp uge i64 %idx, %cpc
  br i1 %full, label %growc, label %doload
growc:
  %cpd = shl i64 %cpc, 1
  %needc = add i64 %idx, 1
  %bigc = icmp ult i64 %cpd, %needc
  %cpn = select i1 %bigc, i64 %needc, i64 %cpd
  %bufn = tail call ptr @realloc(ptr noundef %bufc, i64 noundef %cpn)
  br label %doload
doload:
  %buf2 = phi ptr [ %bufc, %copyloop ], [ %bufn, %growc ]
  %cpf = phi i64 [ %cpc, %copyloop ], [ %cpn, %growc ]
  %sp = getelementptr inbounds nuw i8, ptr %ep, i64 %k
  %ch = load i8, ptr %sp, align 1
  %dstp = getelementptr inbounds nuw i8, ptr %buf2, i64 %idx
  store i8 %ch, ptr %dstp, align 1
  %k1 = add i64 %k, 1
  %iszero = icmp eq i8 %ch, 0
  br i1 %iszero, label %aftercopy, label %copyloop
aftercopy:
  %need = add i64 %pos, %k
  br i1 %islast, label %finish, label %sepcopy
sepcopy:
  %sdst = getelementptr inbounds nuw i8, ptr %buf2, i64 %need
  %is1 = icmp eq i64 %seplen, 1
  br i1 %is1, label %sep1, label %sepmem
sep1:
  store i8 %sepch, ptr %sdst, align 1
  %need1 = add i64 %need, 1
  br label %tail
sepmem:
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %sdst, ptr nonnull align 1 %sep, i64 %seplen, i1 false)
  %needsep = add i64 %need, %seplen
  br label %tail
tail:
  %pos2 = phi i64 [ %need1, %sep1 ], [ %needsep, %sepmem ]
  br label %loop
finish:
  ret ptr %buf2
}



define dso_local noalias noundef ptr @__str_trim(ptr noundef readonly %0) local_unnamed_addr {
  %2 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %3 = icmp eq i64 %2, 0
  br i1 %3, label %37, label %4

4:                                                ; preds = %1
  %5 = tail call ptr @__ctype_b_loc()
  %6 = load ptr, ptr %5, align 8
  br label %7

7:                                                ; preds = %4, %16
  %8 = phi i64 [ 0, %4 ], [ %17, %16 ]
  %9 = getelementptr inbounds nuw i8, ptr %0, i64 %8
  %10 = load i8, ptr %9, align 1
  %11 = zext i8 %10 to i64
  %12 = getelementptr inbounds nuw i16, ptr %6, i64 %11
  %13 = load i16, ptr %12, align 2
  %14 = and i16 %13, 8192
  %15 = icmp eq i16 %14, 0
  br i1 %15, label %19, label %16

16:                                               ; preds = %7
  %17 = add nuw i64 %8, 1
  %18 = icmp eq i64 %17, %2
  br i1 %18, label %37, label %7

19:                                               ; preds = %7
  %20 = icmp ugt i64 %2, %8
  br i1 %20, label %21, label %37

21:                                               ; preds = %19
  %22 = tail call ptr @__ctype_b_loc()
  %23 = load ptr, ptr %22, align 8
  br label %24

24:                                               ; preds = %21, %34
  %25 = phi i64 [ %2, %21 ], [ %35, %34 ]
  %26 = getelementptr i8, ptr %0, i64 %25
  %27 = getelementptr i8, ptr %26, i64 -1
  %28 = load i8, ptr %27, align 1
  %29 = zext i8 %28 to i64
  %30 = getelementptr inbounds nuw i16, ptr %23, i64 %29
  %31 = load i16, ptr %30, align 2
  %32 = and i16 %31, 8192
  %33 = icmp eq i16 %32, 0
  br i1 %33, label %37, label %34

34:                                               ; preds = %24
  %35 = add i64 %25, -1
  %36 = icmp ugt i64 %35, %8
  br i1 %36, label %24, label %37

37:                                               ; preds = %16, %24, %34, %1, %19
  %38 = phi i64 [ %8, %19 ], [ %8, %24 ], [ 0, %1 ], [ %8, %34 ], [ %2, %16 ]
  %39 = phi i64 [ %2, %19 ], [ %25, %24 ], [ 0, %1 ], [ %8, %34 ], [ %2, %16 ]
  %40 = sub i64 %39, %38
  %41 = add i64 %40, 1
  %42 = tail call noalias ptr @malloc(i64 noundef %41)
  %43 = getelementptr inbounds nuw i8, ptr %0, i64 %38
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %42, ptr nonnull align 1 %43, i64 %40, i1 false)
  %44 = getelementptr inbounds nuw i8, ptr %42, i64 %40
  store i8 0, ptr %44, align 1
  ret ptr %42
}

declare dso_local ptr @__ctype_b_loc() local_unnamed_addr

define dso_local i64 @__str_find(ptr noundef %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = tail call ptr @strstr(ptr noundef nonnull dereferenceable(1) %0, ptr noundef nonnull dereferenceable(1) %1)
  %4 = icmp eq ptr %3, null
  %5 = ptrtoint ptr %3 to i64
  %6 = ptrtoint ptr %0 to i64
  %7 = sub i64 %5, %6
  %8 = select i1 %4, i64 -1, i64 %7
  ret i64 %8
}

define dso_local noalias noundef ptr @__str_replace(ptr noundef %0, ptr noundef readonly %1, ptr noundef readonly %2) local_unnamed_addr {
  %4 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %1)
  %5 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %2)
  %6 = icmp eq i64 %4, 0
  br i1 %6, label %10, label %7

7:                                                ; preds = %3
  %8 = tail call ptr @strstr(ptr noundef nonnull dereferenceable(1) %0, ptr noundef nonnull dereferenceable(1) %1)
  %9 = icmp eq ptr %8, null
  br i1 %9, label %21, label %14

10:                                               ; preds = %3
  %11 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %12 = add i64 %11, 1
  %13 = tail call noalias ptr @malloc(i64 noundef %12)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %13, ptr nonnull align 1 %0, i64 %12, i1 false)
  br label %46

14:                                               ; preds = %7, %14
  %15 = phi ptr [ %19, %14 ], [ %8, %7 ]
  %16 = phi i64 [ %17, %14 ], [ 0, %7 ]
  %17 = add nuw nsw i64 %16, 1
  %18 = getelementptr inbounds nuw i8, ptr %15, i64 %4
  %19 = tail call ptr @strstr(ptr noundef nonnull dereferenceable(1) %18, ptr noundef nonnull dereferenceable(1) %1)
  %20 = icmp eq ptr %19, null
  br i1 %20, label %21, label %14

21:                                               ; preds = %14, %7
  %22 = phi i64 [ 0, %7 ], [ %17, %14 ]
  %23 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %24 = sub i64 %5, %4
  %25 = mul i64 %22, %24
  %26 = add i64 %25, 1
  %27 = add i64 %26, %23
  %28 = tail call noalias ptr @malloc(i64 noundef %27)
  br i1 %9, label %29, label %34

29:                                               ; preds = %34, %21
  %30 = phi ptr [ %0, %21 ], [ %43, %34 ]
  %31 = phi ptr [ %28, %21 ], [ %42, %34 ]
  %32 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %30)
  %33 = add i64 %32, 1
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %31, ptr nonnull align 1 %30, i64 %33, i1 false)
  br label %46

34:                                               ; preds = %21, %34
  %35 = phi ptr [ %44, %34 ], [ %8, %21 ]
  %36 = phi ptr [ %42, %34 ], [ %28, %21 ]
  %37 = phi ptr [ %43, %34 ], [ %0, %21 ]
  %38 = ptrtoint ptr %35 to i64
  %39 = ptrtoint ptr %37 to i64
  %40 = sub i64 %38, %39
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %36, ptr nonnull align 1 %37, i64 %40, i1 false)
  %41 = getelementptr inbounds nuw i8, ptr %36, i64 %40
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %41, ptr nonnull align 1 %2, i64 %5, i1 false)
  %42 = getelementptr inbounds nuw i8, ptr %41, i64 %5
  %43 = getelementptr inbounds nuw i8, ptr %35, i64 %4
  %44 = tail call ptr @strstr(ptr noundef nonnull dereferenceable(1) %43, ptr noundef nonnull dereferenceable(1) %1)
  %45 = icmp eq ptr %44, null
  br i1 %45, label %29, label %34

46:                                               ; preds = %29, %10
  %47 = phi ptr [ %13, %10 ], [ %28, %29 ]
  ret ptr %47
}

define dso_local noalias noundef ptr @__str_to_upper(ptr noundef readonly %0) local_unnamed_addr {
  %2 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %3 = add i64 %2, 1
  %4 = tail call noalias ptr @malloc(i64 noundef %3)
  %5 = icmp eq i64 %2, 0
  br i1 %5, label %31, label %6

6:                                                ; preds = %1
  %7 = tail call ptr @__ctype_toupper_loc()
  %8 = load ptr, ptr %7, align 8
  %9 = and i64 %2, 3
  %10 = icmp ult i64 %2, 4
  br i1 %10, label %15, label %11

11:                                               ; preds = %6
  %12 = and i64 %2, -4
  br label %33

13:                                               ; preds = %33
  %14 = icmp eq i64 %9, 0
  br i1 %14, label %31, label %15

15:                                               ; preds = %13, %6
  %16 = phi i64 [ 0, %6 ], [ %67, %13 ]
  %17 = icmp ne i64 %9, 0
  tail call void @llvm.assume(i1 %17)
  br label %18

18:                                               ; preds = %18, %15
  %19 = phi i64 [ %16, %15 ], [ %28, %18 ]
  %20 = phi i64 [ 0, %15 ], [ %29, %18 ]
  %21 = getelementptr inbounds nuw i8, ptr %0, i64 %19
  %22 = load i8, ptr %21, align 1
  %23 = zext i8 %22 to i64
  %24 = getelementptr inbounds nuw i32, ptr %8, i64 %23
  %25 = load i32, ptr %24, align 4
  %26 = trunc i32 %25 to i8
  %27 = getelementptr inbounds nuw i8, ptr %4, i64 %19
  store i8 %26, ptr %27, align 1
  %28 = add nuw i64 %19, 1
  %29 = add i64 %20, 1
  %30 = icmp eq i64 %29, %9
  br i1 %30, label %31, label %18

31:                                               ; preds = %13, %18, %1
  %32 = getelementptr inbounds nuw i8, ptr %4, i64 %2
  store i8 0, ptr %32, align 1
  ret ptr %4

33:                                               ; preds = %33, %11
  %34 = phi i64 [ 0, %11 ], [ %67, %33 ]
  %35 = phi i64 [ 0, %11 ], [ %68, %33 ]
  %36 = getelementptr inbounds nuw i8, ptr %0, i64 %34
  %37 = load i8, ptr %36, align 1
  %38 = zext i8 %37 to i64
  %39 = getelementptr inbounds nuw i32, ptr %8, i64 %38
  %40 = load i32, ptr %39, align 4
  %41 = trunc i32 %40 to i8
  %42 = getelementptr inbounds nuw i8, ptr %4, i64 %34
  store i8 %41, ptr %42, align 1
  %43 = or disjoint i64 %34, 1
  %44 = getelementptr inbounds nuw i8, ptr %0, i64 %43
  %45 = load i8, ptr %44, align 1
  %46 = zext i8 %45 to i64
  %47 = getelementptr inbounds nuw i32, ptr %8, i64 %46
  %48 = load i32, ptr %47, align 4
  %49 = trunc i32 %48 to i8
  %50 = getelementptr inbounds nuw i8, ptr %4, i64 %43
  store i8 %49, ptr %50, align 1
  %51 = or disjoint i64 %34, 2
  %52 = getelementptr inbounds nuw i8, ptr %0, i64 %51
  %53 = load i8, ptr %52, align 1
  %54 = zext i8 %53 to i64
  %55 = getelementptr inbounds nuw i32, ptr %8, i64 %54
  %56 = load i32, ptr %55, align 4
  %57 = trunc i32 %56 to i8
  %58 = getelementptr inbounds nuw i8, ptr %4, i64 %51
  store i8 %57, ptr %58, align 1
  %59 = or disjoint i64 %34, 3
  %60 = getelementptr inbounds nuw i8, ptr %0, i64 %59
  %61 = load i8, ptr %60, align 1
  %62 = zext i8 %61 to i64
  %63 = getelementptr inbounds nuw i32, ptr %8, i64 %62
  %64 = load i32, ptr %63, align 4
  %65 = trunc i32 %64 to i8
  %66 = getelementptr inbounds nuw i8, ptr %4, i64 %59
  store i8 %65, ptr %66, align 1
  %67 = add nuw i64 %34, 4
  %68 = add i64 %35, 4
  %69 = icmp eq i64 %68, %12
  br i1 %69, label %13, label %33
}

declare dso_local ptr @__ctype_toupper_loc() local_unnamed_addr

define dso_local noalias noundef ptr @__str_to_lower(ptr noundef readonly %0) local_unnamed_addr {
  %2 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %3 = add i64 %2, 1
  %4 = tail call noalias ptr @malloc(i64 noundef %3)
  %5 = icmp eq i64 %2, 0
  br i1 %5, label %31, label %6

6:                                                ; preds = %1
  %7 = tail call ptr @__ctype_tolower_loc()
  %8 = load ptr, ptr %7, align 8
  %9 = and i64 %2, 3
  %10 = icmp ult i64 %2, 4
  br i1 %10, label %15, label %11

11:                                               ; preds = %6
  %12 = and i64 %2, -4
  br label %33

13:                                               ; preds = %33
  %14 = icmp eq i64 %9, 0
  br i1 %14, label %31, label %15

15:                                               ; preds = %13, %6
  %16 = phi i64 [ 0, %6 ], [ %67, %13 ]
  %17 = icmp ne i64 %9, 0
  tail call void @llvm.assume(i1 %17)
  br label %18

18:                                               ; preds = %18, %15
  %19 = phi i64 [ %16, %15 ], [ %28, %18 ]
  %20 = phi i64 [ 0, %15 ], [ %29, %18 ]
  %21 = getelementptr inbounds nuw i8, ptr %0, i64 %19
  %22 = load i8, ptr %21, align 1
  %23 = zext i8 %22 to i64
  %24 = getelementptr inbounds nuw i32, ptr %8, i64 %23
  %25 = load i32, ptr %24, align 4
  %26 = trunc i32 %25 to i8
  %27 = getelementptr inbounds nuw i8, ptr %4, i64 %19
  store i8 %26, ptr %27, align 1
  %28 = add nuw i64 %19, 1
  %29 = add i64 %20, 1
  %30 = icmp eq i64 %29, %9
  br i1 %30, label %31, label %18

31:                                               ; preds = %13, %18, %1
  %32 = getelementptr inbounds nuw i8, ptr %4, i64 %2
  store i8 0, ptr %32, align 1
  ret ptr %4

33:                                               ; preds = %33, %11
  %34 = phi i64 [ 0, %11 ], [ %67, %33 ]
  %35 = phi i64 [ 0, %11 ], [ %68, %33 ]
  %36 = getelementptr inbounds nuw i8, ptr %0, i64 %34
  %37 = load i8, ptr %36, align 1
  %38 = zext i8 %37 to i64
  %39 = getelementptr inbounds nuw i32, ptr %8, i64 %38
  %40 = load i32, ptr %39, align 4
  %41 = trunc i32 %40 to i8
  %42 = getelementptr inbounds nuw i8, ptr %4, i64 %34
  store i8 %41, ptr %42, align 1
  %43 = or disjoint i64 %34, 1
  %44 = getelementptr inbounds nuw i8, ptr %0, i64 %43
  %45 = load i8, ptr %44, align 1
  %46 = zext i8 %45 to i64
  %47 = getelementptr inbounds nuw i32, ptr %8, i64 %46
  %48 = load i32, ptr %47, align 4
  %49 = trunc i32 %48 to i8
  %50 = getelementptr inbounds nuw i8, ptr %4, i64 %43
  store i8 %49, ptr %50, align 1
  %51 = or disjoint i64 %34, 2
  %52 = getelementptr inbounds nuw i8, ptr %0, i64 %51
  %53 = load i8, ptr %52, align 1
  %54 = zext i8 %53 to i64
  %55 = getelementptr inbounds nuw i32, ptr %8, i64 %54
  %56 = load i32, ptr %55, align 4
  %57 = trunc i32 %56 to i8
  %58 = getelementptr inbounds nuw i8, ptr %4, i64 %51
  store i8 %57, ptr %58, align 1
  %59 = or disjoint i64 %34, 3
  %60 = getelementptr inbounds nuw i8, ptr %0, i64 %59
  %61 = load i8, ptr %60, align 1
  %62 = zext i8 %61 to i64
  %63 = getelementptr inbounds nuw i32, ptr %8, i64 %62
  %64 = load i32, ptr %63, align 4
  %65 = trunc i32 %64 to i8
  %66 = getelementptr inbounds nuw i8, ptr %4, i64 %59
  store i8 %65, ptr %66, align 1
  %67 = add nuw i64 %34, 4
  %68 = add i64 %35, 4
  %69 = icmp eq i64 %68, %12
  br i1 %69, label %13, label %33
}

declare dso_local ptr @__ctype_tolower_loc() local_unnamed_addr

; --- radix sort (builtin sort) ---


define dso_local void @__radix_sort_i64(ptr noundef %0, i64 noundef %1) local_unnamed_addr {
  %3 = alloca [256 x i64], align 16
  %4 = icmp slt i64 %1, 2
  br i1 %4, label %127, label %5

5:                                                ; preds = %2
  %6 = shl i64 %1, 3
  %7 = tail call noalias ptr @malloc(i64 noundef %6)
  %8 = icmp eq ptr %7, null
  br i1 %8, label %127, label %9

9:                                                ; preds = %5
  %10 = add nsw i64 %1, -1
  %11 = and i64 %1, 1
  %12 = icmp eq i64 %10, 0
  %13 = and i64 %1, 9223372036854775806
  %14 = icmp eq i64 %11, 0
  %15 = icmp ne i64 %11, 0
  %16 = and i64 %1, 1
  %17 = icmp eq i64 %10, 0
  %18 = and i64 %1, 9223372036854775806
  %19 = icmp eq i64 %16, 0
  %20 = icmp ne i64 %16, 0
  br label %22

21:                                               ; preds = %99
  tail call void @free(ptr noundef %7)
  br label %127

22:                                               ; preds = %9, %99
  %23 = phi i64 [ %100, %99 ], [ 0, %9 ]
  %24 = phi ptr [ %25, %99 ], [ %0, %9 ]
  %25 = phi ptr [ %24, %99 ], [ %7, %9 ]
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 16 dereferenceable(2048) %3, i8 0, i64 2048, i1 false)
  %26 = shl nuw nsw i64 %23, 3
  %27 = icmp eq i64 %23, 7
  %28 = select i1 %27, i64 -9223372036854775808, i64 0
  br i1 %12, label %53, label %29

29:                                               ; preds = %22, %29
  %30 = phi i64 [ %49, %29 ], [ 0, %22 ]
  %31 = phi i64 [ %50, %29 ], [ 0, %22 ]
  %32 = getelementptr inbounds nuw i64, ptr %24, i64 %30
  %33 = load i64, ptr %32, align 8
  %34 = xor i64 %33, %28
  %35 = lshr i64 %34, %26
  %36 = and i64 %35, 255
  %37 = getelementptr inbounds nuw i64, ptr %3, i64 %36
  %38 = load i64, ptr %37, align 8
  %39 = add i64 %38, 1
  store i64 %39, ptr %37, align 8
  %40 = getelementptr inbounds nuw i64, ptr %24, i64 %30
  %41 = getelementptr inbounds nuw i8, ptr %40, i64 8
  %42 = load i64, ptr %41, align 8
  %43 = xor i64 %42, %28
  %44 = lshr i64 %43, %26
  %45 = and i64 %44, 255
  %46 = getelementptr inbounds nuw i64, ptr %3, i64 %45
  %47 = load i64, ptr %46, align 8
  %48 = add i64 %47, 1
  store i64 %48, ptr %46, align 8
  %49 = add nuw nsw i64 %30, 2
  %50 = add nuw nsw i64 %31, 2
  %51 = icmp eq i64 %50, %13
  br i1 %51, label %52, label %29

52:                                               ; preds = %29
  br i1 %14, label %63, label %53

53:                                               ; preds = %52, %22
  %54 = phi i64 [ 0, %22 ], [ %49, %52 ]
  tail call void @llvm.assume(i1 %15)
  %55 = getelementptr inbounds nuw i64, ptr %24, i64 %54
  %56 = load i64, ptr %55, align 8
  %57 = xor i64 %56, %28
  %58 = lshr i64 %57, %26
  %59 = and i64 %58, 255
  %60 = getelementptr inbounds nuw i64, ptr %3, i64 %59
  %61 = load i64, ptr %60, align 8
  %62 = add i64 %61, 1
  store i64 %62, ptr %60, align 8
  br label %63

63:                                               ; preds = %52, %53
  br label %67

64:                                               ; preds = %67
  %65 = icmp eq i64 %23, 7
  %66 = select i1 %65, i64 -9223372036854775808, i64 0
  br i1 %17, label %88, label %102

67:                                               ; preds = %67, %63
  %68 = phi i64 [ 0, %63 ], [ %85, %67 ]
  %69 = phi i64 [ 0, %63 ], [ %84, %67 ]
  %70 = getelementptr inbounds nuw i64, ptr %3, i64 %68
  %71 = load i64, ptr %70, align 16
  store i64 %69, ptr %70, align 16
  %72 = add i64 %71, %69
  %73 = getelementptr inbounds nuw i64, ptr %3, i64 %68
  %74 = getelementptr inbounds nuw i8, ptr %73, i64 8
  %75 = load i64, ptr %74, align 8
  store i64 %72, ptr %74, align 8
  %76 = add i64 %75, %72
  %77 = getelementptr inbounds nuw i64, ptr %3, i64 %68
  %78 = getelementptr inbounds nuw i8, ptr %77, i64 16
  %79 = load i64, ptr %78, align 16
  store i64 %76, ptr %78, align 16
  %80 = add i64 %79, %76
  %81 = getelementptr inbounds nuw i64, ptr %3, i64 %68
  %82 = getelementptr inbounds nuw i8, ptr %81, i64 24
  %83 = load i64, ptr %82, align 8
  store i64 %80, ptr %82, align 8
  %84 = add i64 %83, %80
  %85 = add nuw nsw i64 %68, 4
  %86 = icmp eq i64 %85, 256
  br i1 %86, label %64, label %67

87:                                               ; preds = %102
  br i1 %19, label %99, label %88

88:                                               ; preds = %87, %64
  %89 = phi i64 [ 0, %64 ], [ %124, %87 ]
  tail call void @llvm.assume(i1 %20)
  %90 = getelementptr inbounds nuw i64, ptr %24, i64 %89
  %91 = load i64, ptr %90, align 8
  %92 = xor i64 %91, %66
  %93 = lshr i64 %92, %26
  %94 = and i64 %93, 255
  %95 = getelementptr inbounds nuw i64, ptr %3, i64 %94
  %96 = load i64, ptr %95, align 8
  %97 = add i64 %96, 1
  store i64 %97, ptr %95, align 8
  %98 = getelementptr inbounds nuw i64, ptr %25, i64 %96
  store i64 %91, ptr %98, align 8
  br label %99

99:                                               ; preds = %87, %88
  %100 = add nuw nsw i64 %23, 1
  %101 = icmp eq i64 %100, 8
  br i1 %101, label %21, label %22

102:                                              ; preds = %64, %102
  %103 = phi i64 [ %124, %102 ], [ 0, %64 ]
  %104 = phi i64 [ %125, %102 ], [ 0, %64 ]
  %105 = getelementptr inbounds nuw i64, ptr %24, i64 %103
  %106 = load i64, ptr %105, align 8
  %107 = xor i64 %106, %66
  %108 = lshr i64 %107, %26
  %109 = and i64 %108, 255
  %110 = getelementptr inbounds nuw i64, ptr %3, i64 %109
  %111 = load i64, ptr %110, align 8
  %112 = add i64 %111, 1
  store i64 %112, ptr %110, align 8
  %113 = getelementptr inbounds nuw i64, ptr %25, i64 %111
  store i64 %106, ptr %113, align 8
  %114 = getelementptr inbounds nuw i64, ptr %24, i64 %103
  %115 = getelementptr inbounds nuw i8, ptr %114, i64 8
  %116 = load i64, ptr %115, align 8
  %117 = xor i64 %116, %66
  %118 = lshr i64 %117, %26
  %119 = and i64 %118, 255
  %120 = getelementptr inbounds nuw i64, ptr %3, i64 %119
  %121 = load i64, ptr %120, align 8
  %122 = add i64 %121, 1
  store i64 %122, ptr %120, align 8
  %123 = getelementptr inbounds nuw i64, ptr %25, i64 %121
  store i64 %116, ptr %123, align 8
  %124 = add nuw nsw i64 %103, 2
  %125 = add nuw nsw i64 %104, 2
  %126 = icmp eq i64 %125, %18
  br i1 %126, label %87, label %102

127:                                              ; preds = %21, %5, %2
  ret void
}

define dso_local void @__radix_sort_i32(ptr noundef %0, i64 noundef %1) local_unnamed_addr {
  %3 = alloca [256 x i64], align 16
  %4 = icmp slt i64 %1, 2
  br i1 %4, label %133, label %5

5:                                                ; preds = %2
  %6 = shl i64 %1, 2
  %7 = tail call noalias ptr @malloc(i64 noundef %6)
  %8 = icmp eq ptr %7, null
  br i1 %8, label %133, label %9

9:                                                ; preds = %5
  %10 = add nsw i64 %1, -1
  %11 = and i64 %1, 1
  %12 = icmp eq i64 %10, 0
  %13 = and i64 %1, 9223372036854775806
  %14 = icmp eq i64 %11, 0
  %15 = icmp ne i64 %11, 0
  %16 = and i64 %1, 1
  %17 = icmp eq i64 %10, 0
  %18 = and i64 %1, 9223372036854775806
  %19 = icmp eq i64 %16, 0
  %20 = icmp ne i64 %16, 0
  br label %22

21:                                               ; preds = %103
  tail call void @free(ptr noundef %7)
  br label %133

22:                                               ; preds = %9, %103
  %23 = phi ptr [ %24, %103 ], [ %0, %9 ]
  %24 = phi ptr [ %23, %103 ], [ %7, %9 ]
  %25 = phi i32 [ %104, %103 ], [ 0, %9 ]
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 16 dereferenceable(2048) %3, i8 0, i64 2048, i1 false)
  %26 = shl nuw nsw i32 %25, 3
  %27 = icmp eq i32 %25, 3
  %28 = select i1 %27, i32 -2147483648, i32 0
  br i1 %12, label %55, label %29

29:                                               ; preds = %22, %29
  %30 = phi i64 [ %51, %29 ], [ 0, %22 ]
  %31 = phi i64 [ %52, %29 ], [ 0, %22 ]
  %32 = getelementptr inbounds nuw i32, ptr %23, i64 %30
  %33 = load i32, ptr %32, align 4
  %34 = xor i32 %33, %28
  %35 = lshr i32 %34, %26
  %36 = and i32 %35, 255
  %37 = zext nneg i32 %36 to i64
  %38 = getelementptr inbounds nuw i64, ptr %3, i64 %37
  %39 = load i64, ptr %38, align 8
  %40 = add i64 %39, 1
  store i64 %40, ptr %38, align 8
  %41 = getelementptr inbounds nuw i32, ptr %23, i64 %30
  %42 = getelementptr inbounds nuw i8, ptr %41, i64 4
  %43 = load i32, ptr %42, align 4
  %44 = xor i32 %43, %28
  %45 = lshr i32 %44, %26
  %46 = and i32 %45, 255
  %47 = zext nneg i32 %46 to i64
  %48 = getelementptr inbounds nuw i64, ptr %3, i64 %47
  %49 = load i64, ptr %48, align 8
  %50 = add i64 %49, 1
  store i64 %50, ptr %48, align 8
  %51 = add nuw nsw i64 %30, 2
  %52 = add nuw nsw i64 %31, 2
  %53 = icmp eq i64 %52, %13
  br i1 %53, label %54, label %29

54:                                               ; preds = %29
  br i1 %14, label %66, label %55

55:                                               ; preds = %54, %22
  %56 = phi i64 [ 0, %22 ], [ %51, %54 ]
  tail call void @llvm.assume(i1 %15)
  %57 = getelementptr inbounds nuw i32, ptr %23, i64 %56
  %58 = load i32, ptr %57, align 4
  %59 = xor i32 %58, %28
  %60 = lshr i32 %59, %26
  %61 = and i32 %60, 255
  %62 = zext nneg i32 %61 to i64
  %63 = getelementptr inbounds nuw i64, ptr %3, i64 %62
  %64 = load i64, ptr %63, align 8
  %65 = add i64 %64, 1
  store i64 %65, ptr %63, align 8
  br label %66

66:                                               ; preds = %54, %55
  br label %70

67:                                               ; preds = %70
  %68 = icmp eq i32 %25, 3
  %69 = select i1 %68, i32 -2147483648, i32 0
  br i1 %17, label %91, label %106

70:                                               ; preds = %70, %66
  %71 = phi i64 [ 0, %66 ], [ %88, %70 ]
  %72 = phi i64 [ 0, %66 ], [ %87, %70 ]
  %73 = getelementptr inbounds nuw i64, ptr %3, i64 %71
  %74 = load i64, ptr %73, align 16
  store i64 %72, ptr %73, align 16
  %75 = add i64 %74, %72
  %76 = getelementptr inbounds nuw i64, ptr %3, i64 %71
  %77 = getelementptr inbounds nuw i8, ptr %76, i64 8
  %78 = load i64, ptr %77, align 8
  store i64 %75, ptr %77, align 8
  %79 = add i64 %78, %75
  %80 = getelementptr inbounds nuw i64, ptr %3, i64 %71
  %81 = getelementptr inbounds nuw i8, ptr %80, i64 16
  %82 = load i64, ptr %81, align 16
  store i64 %79, ptr %81, align 16
  %83 = add i64 %82, %79
  %84 = getelementptr inbounds nuw i64, ptr %3, i64 %71
  %85 = getelementptr inbounds nuw i8, ptr %84, i64 24
  %86 = load i64, ptr %85, align 8
  store i64 %83, ptr %85, align 8
  %87 = add i64 %86, %83
  %88 = add nuw nsw i64 %71, 4
  %89 = icmp eq i64 %88, 256
  br i1 %89, label %67, label %70

90:                                               ; preds = %106
  br i1 %19, label %103, label %91

91:                                               ; preds = %90, %67
  %92 = phi i64 [ 0, %67 ], [ %130, %90 ]
  tail call void @llvm.assume(i1 %20)
  %93 = getelementptr inbounds nuw i32, ptr %23, i64 %92
  %94 = load i32, ptr %93, align 4
  %95 = xor i32 %94, %69
  %96 = lshr i32 %95, %26
  %97 = and i32 %96, 255
  %98 = zext nneg i32 %97 to i64
  %99 = getelementptr inbounds nuw i64, ptr %3, i64 %98
  %100 = load i64, ptr %99, align 8
  %101 = add i64 %100, 1
  store i64 %101, ptr %99, align 8
  %102 = getelementptr inbounds nuw i32, ptr %24, i64 %100
  store i32 %94, ptr %102, align 4
  br label %103

103:                                              ; preds = %90, %91
  %104 = add nuw nsw i32 %25, 1
  %105 = icmp eq i32 %104, 4
  br i1 %105, label %21, label %22

106:                                              ; preds = %67, %106
  %107 = phi i64 [ %130, %106 ], [ 0, %67 ]
  %108 = phi i64 [ %131, %106 ], [ 0, %67 ]
  %109 = getelementptr inbounds nuw i32, ptr %23, i64 %107
  %110 = load i32, ptr %109, align 4
  %111 = xor i32 %110, %69
  %112 = lshr i32 %111, %26
  %113 = and i32 %112, 255
  %114 = zext nneg i32 %113 to i64
  %115 = getelementptr inbounds nuw i64, ptr %3, i64 %114
  %116 = load i64, ptr %115, align 8
  %117 = add i64 %116, 1
  store i64 %117, ptr %115, align 8
  %118 = getelementptr inbounds nuw i32, ptr %24, i64 %116
  store i32 %110, ptr %118, align 4
  %119 = getelementptr inbounds nuw i32, ptr %23, i64 %107
  %120 = getelementptr inbounds nuw i8, ptr %119, i64 4
  %121 = load i32, ptr %120, align 4
  %122 = xor i32 %121, %69
  %123 = lshr i32 %122, %26
  %124 = and i32 %123, 255
  %125 = zext nneg i32 %124 to i64
  %126 = getelementptr inbounds nuw i64, ptr %3, i64 %125
  %127 = load i64, ptr %126, align 8
  %128 = add i64 %127, 1
  store i64 %128, ptr %126, align 8
  %129 = getelementptr inbounds nuw i32, ptr %24, i64 %127
  store i32 %121, ptr %129, align 4
  %130 = add nuw nsw i64 %107, 2
  %131 = add nuw nsw i64 %108, 2
  %132 = icmp eq i64 %131, %18
  br i1 %132, label %90, label %106

133:                                              ; preds = %21, %5, %2
  ret void
}

; --- feat runtime batch ---
declare dso_local double @acos(double noundef) local_unnamed_addr
declare dso_local double @asin(double noundef) local_unnamed_addr
declare dso_local double @atan(double noundef) local_unnamed_addr
declare dso_local double @atan2(double noundef, double noundef) local_unnamed_addr
declare dso_local double @cosh(double noundef) local_unnamed_addr
declare dso_local double @exp2(double noundef) local_unnamed_addr
declare dso_local double @hypot(double noundef, double noundef) local_unnamed_addr
declare dso_local double @log10(double noundef) local_unnamed_addr
declare dso_local double @log2(double noundef) local_unnamed_addr
declare dso_local double @sinh(double noundef) local_unnamed_addr
declare dso_local i32 @strncmp(ptr noundef, ptr noundef, i64 noundef) local_unnamed_addr
declare dso_local ptr @strrchr(ptr noundef, i32 noundef) local_unnamed_addr
declare dso_local double @tanh(double noundef) local_unnamed_addr

define dso_local noalias noundef ptr @__fn_str_repeat(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %4 = icmp slt i64 %1, 1
  br i1 %4, label %5, label %7

5:                                                ; preds = %2
  %6 = tail call noalias noundef dereferenceable_or_null(1) ptr @malloc(i64 noundef 1)
  br label %35

7:                                                ; preds = %2
  %8 = mul i64 %3, %1
  %9 = add i64 %8, 1
  %10 = tail call noalias ptr @malloc(i64 noundef %9)
  %11 = and i64 %1, 3
  %12 = icmp ult i64 %1, 4
  br i1 %12, label %26, label %13

13:                                               ; preds = %7
  %14 = and i64 %1, 9223372036854775804
  br label %15

15:                                               ; preds = %15, %13
  %16 = phi ptr [ %10, %13 ], [ %21, %15 ]
  %17 = phi i64 [ 0, %13 ], [ %22, %15 ]
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %16, ptr nonnull align 1 %0, i64 %3, i1 false)
  %18 = getelementptr inbounds nuw i8, ptr %16, i64 %3
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %18, ptr nonnull align 1 %0, i64 %3, i1 false)
  %19 = getelementptr inbounds nuw i8, ptr %18, i64 %3
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %19, ptr nonnull align 1 %0, i64 %3, i1 false)
  %20 = getelementptr inbounds nuw i8, ptr %19, i64 %3
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %20, ptr nonnull align 1 %0, i64 %3, i1 false)
  %21 = getelementptr inbounds nuw i8, ptr %20, i64 %3
  %22 = add i64 %17, 4
  %23 = icmp eq i64 %22, %14
  br i1 %23, label %24, label %15

24:                                               ; preds = %15
  %25 = icmp eq i64 %11, 0
  br i1 %25, label %35, label %26

26:                                               ; preds = %24, %7
  %27 = phi ptr [ %10, %7 ], [ %21, %24 ]
  %28 = icmp ne i64 %11, 0
  tail call void @llvm.assume(i1 %28)
  br label %29

29:                                               ; preds = %29, %26
  %30 = phi ptr [ %27, %26 ], [ %32, %29 ]
  %31 = phi i64 [ 0, %26 ], [ %33, %29 ]
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %30, ptr nonnull align 1 %0, i64 %3, i1 false)
  %32 = getelementptr inbounds nuw i8, ptr %30, i64 %3
  %33 = add i64 %31, 1
  %34 = icmp eq i64 %33, %11
  br i1 %34, label %35, label %29

35:                                               ; preds = %24, %29, %5
  %36 = phi ptr [ %6, %5 ], [ %21, %24 ], [ %32, %29 ]
  %37 = phi ptr [ %6, %5 ], [ %10, %29 ], [ %10, %24 ]
  store i8 0, ptr %36, align 1
  ret ptr %37
}

define dso_local noalias noundef ptr @__fn_str_reverse(ptr noundef readonly %0) local_unnamed_addr {
  %2 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %3 = add i64 %2, 1
  %4 = tail call noalias ptr @malloc(i64 noundef %3)
  %5 = icmp eq i64 %2, 0
  br i1 %5, label %27, label %6

6:                                                ; preds = %1
  %7 = getelementptr i8, ptr %0, i64 %2
  %8 = and i64 %2, 3
  %9 = icmp ult i64 %2, 4
  br i1 %9, label %14, label %10

10:                                               ; preds = %6
  %11 = and i64 %2, -4
  br label %29

12:                                               ; preds = %29
  %13 = icmp eq i64 %8, 0
  br i1 %13, label %27, label %14

14:                                               ; preds = %12, %6
  %15 = phi i64 [ 0, %6 ], [ %51, %12 ]
  %16 = icmp ne i64 %8, 0
  tail call void @llvm.assume(i1 %16)
  br label %17

17:                                               ; preds = %17, %14
  %18 = phi i64 [ %15, %14 ], [ %24, %17 ]
  %19 = phi i64 [ 0, %14 ], [ %25, %17 ]
  %20 = xor i64 %18, -1
  %21 = getelementptr i8, ptr %7, i64 %20
  %22 = load i8, ptr %21, align 1
  %23 = getelementptr inbounds nuw i8, ptr %4, i64 %18
  store i8 %22, ptr %23, align 1
  %24 = add nuw i64 %18, 1
  %25 = add i64 %19, 1
  %26 = icmp eq i64 %25, %8
  br i1 %26, label %27, label %17

27:                                               ; preds = %12, %17, %1
  %28 = getelementptr inbounds nuw i8, ptr %4, i64 %2
  store i8 0, ptr %28, align 1
  ret ptr %4

29:                                               ; preds = %29, %10
  %30 = phi i64 [ 0, %10 ], [ %51, %29 ]
  %31 = phi i64 [ 0, %10 ], [ %52, %29 ]
  %32 = xor i64 %30, -1
  %33 = getelementptr i8, ptr %7, i64 %32
  %34 = load i8, ptr %33, align 1
  %35 = getelementptr inbounds nuw i8, ptr %4, i64 %30
  store i8 %34, ptr %35, align 1
  %36 = xor i64 %30, -2
  %37 = getelementptr i8, ptr %7, i64 %36
  %38 = load i8, ptr %37, align 1
  %39 = getelementptr inbounds nuw i8, ptr %4, i64 %30
  %40 = getelementptr inbounds nuw i8, ptr %39, i64 1
  store i8 %38, ptr %40, align 1
  %41 = xor i64 %30, -3
  %42 = getelementptr i8, ptr %7, i64 %41
  %43 = load i8, ptr %42, align 1
  %44 = getelementptr inbounds nuw i8, ptr %4, i64 %30
  %45 = getelementptr inbounds nuw i8, ptr %44, i64 2
  store i8 %43, ptr %45, align 1
  %46 = xor i64 %30, -4
  %47 = getelementptr i8, ptr %7, i64 %46
  %48 = load i8, ptr %47, align 1
  %49 = getelementptr inbounds nuw i8, ptr %4, i64 %30
  %50 = getelementptr inbounds nuw i8, ptr %49, i64 3
  store i8 %48, ptr %50, align 1
  %51 = add nuw i64 %30, 4
  %52 = add i64 %31, 4
  %53 = icmp eq i64 %52, %11
  br i1 %53, label %12, label %29
}

define dso_local i64 @__fn_str_count(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %1)
  %4 = icmp eq i64 %3, 0
  br i1 %4, label %15, label %5

5:                                                ; preds = %2
  %6 = tail call ptr @strstr(ptr noundef nonnull dereferenceable(1) %0, ptr noundef nonnull dereferenceable(1) %1)
  %7 = icmp eq ptr %6, null
  br i1 %7, label %15, label %8

8:                                                ; preds = %5, %8
  %9 = phi ptr [ %13, %8 ], [ %6, %5 ]
  %10 = phi i64 [ %11, %8 ], [ 0, %5 ]
  %11 = add nuw nsw i64 %10, 1
  %12 = getelementptr inbounds nuw i8, ptr %9, i64 %3
  %13 = tail call ptr @strstr(ptr noundef nonnull dereferenceable(1) %12, ptr noundef nonnull dereferenceable(1) %1)
  %14 = icmp eq ptr %13, null
  br i1 %14, label %15, label %8

15:                                               ; preds = %8, %5, %2
  %16 = phi i64 [ 0, %2 ], [ 0, %5 ], [ %11, %8 ]
  ret i64 %16
}

define dso_local range(i64 0, 2) i64 @__fn_str_starts_with(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %1)
  %4 = tail call i32 @strncmp(ptr noundef %0, ptr noundef nonnull %1, i64 noundef %3)
  %5 = icmp eq i32 %4, 0
  %6 = zext i1 %5 to i64
  ret i64 %6
}

define dso_local range(i64 0, 2) i64 @__fn_str_ends_with(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %4 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %1)
  %5 = icmp ugt i64 %4, %3
  br i1 %5, label %13, label %6

6:                                                ; preds = %2
  %7 = getelementptr inbounds nuw i8, ptr %0, i64 %3
  %8 = sub i64 0, %4
  %9 = getelementptr inbounds i8, ptr %7, i64 %8
  %10 = tail call i32 @strcmp(ptr noundef nonnull dereferenceable(1) %9, ptr noundef nonnull dereferenceable(1) %1)
  %11 = icmp eq i32 %10, 0
  %12 = zext i1 %11 to i64
  br label %13

13:                                               ; preds = %2, %6
  %14 = phi i64 [ %12, %6 ], [ 0, %2 ]
  ret i64 %14
}

define dso_local noalias noundef ptr @__fn_str_pad_left(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %4 = icmp slt i64 %3, %1
  br i1 %4, label %9, label %5

5:                                                ; preds = %2
  %6 = add i64 %3, 1
  %7 = tail call noalias noundef ptr @malloc(i64 noundef %6)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %7, ptr nonnull readonly align 1 %0, i64 %3, i1 false)
  %8 = getelementptr inbounds nuw i8, ptr %7, i64 %3
  store i8 0, ptr %8, align 1
  br label %15

9:                                                ; preds = %2
  %10 = sub i64 %1, %3
  %11 = add i64 %1, 1
  %12 = tail call noalias ptr @malloc(i64 noundef %11)
  tail call void @llvm.memset.p0.i64(ptr align 1 %12, i8 32, i64 %10, i1 false)
  %13 = getelementptr inbounds nuw i8, ptr %12, i64 %10
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %13, ptr nonnull align 1 %0, i64 %3, i1 false)
  %14 = getelementptr inbounds i8, ptr %12, i64 %1
  store i8 0, ptr %14, align 1
  br label %15

15:                                               ; preds = %9, %5
  %16 = phi ptr [ %7, %5 ], [ %12, %9 ]
  ret ptr %16
}

define dso_local noalias noundef ptr @__fn_str_pad_right(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %4 = icmp slt i64 %3, %1
  br i1 %4, label %9, label %5

5:                                                ; preds = %2
  %6 = add i64 %3, 1
  %7 = tail call noalias noundef ptr @malloc(i64 noundef %6)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %7, ptr nonnull readonly align 1 %0, i64 %3, i1 false)
  %8 = getelementptr inbounds nuw i8, ptr %7, i64 %3
  store i8 0, ptr %8, align 1
  br label %15

9:                                                ; preds = %2
  %10 = add i64 %1, 1
  %11 = tail call noalias ptr @malloc(i64 noundef %10)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %11, ptr nonnull align 1 %0, i64 %3, i1 false)
  %12 = getelementptr inbounds nuw i8, ptr %11, i64 %3
  %13 = sub i64 %1, %3
  tail call void @llvm.memset.p0.i64(ptr align 1 %12, i8 32, i64 %13, i1 false)
  %14 = getelementptr inbounds i8, ptr %11, i64 %1
  store i8 0, ptr %14, align 1
  br label %15

15:                                               ; preds = %9, %5
  %16 = phi ptr [ %7, %5 ], [ %11, %9 ]
  ret ptr %16
}


define dso_local noalias noundef ptr @__fn_str_swapcase(ptr noundef readonly %0) local_unnamed_addr {
  %2 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %3 = add i64 %2, 1
  %4 = tail call noalias noundef ptr @malloc(i64 noundef %3)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %4, ptr nonnull readonly align 1 %0, i64 %2, i1 false)
  %5 = getelementptr inbounds nuw i8, ptr %4, i64 %2
  store i8 0, ptr %5, align 1
  %6 = icmp eq i64 %2, 0
  br i1 %6, label %10, label %7

7:                                                ; preds = %1
  %8 = tail call ptr @__ctype_b_loc()
  %9 = load ptr, ptr %8, align 8
  br label %11

10:                                               ; preds = %34, %1
  ret ptr %4

11:                                               ; preds = %7, %34
  %12 = phi i64 [ 0, %7 ], [ %35, %34 ]
  %13 = getelementptr inbounds nuw i8, ptr %4, i64 %12
  %14 = load i8, ptr %13, align 1
  %15 = zext i8 %14 to i64
  %16 = getelementptr inbounds nuw i16, ptr %9, i64 %15
  %17 = load i16, ptr %16, align 2
  %18 = zext i16 %17 to i32
  %19 = and i32 %18, 512
  %20 = icmp eq i32 %19, 0
  br i1 %20, label %23, label %21

21:                                               ; preds = %11
  %22 = tail call ptr @__ctype_toupper_loc()
  br label %28

23:                                               ; preds = %11
  %24 = and i32 %18, 256
  %25 = icmp eq i32 %24, 0
  br i1 %25, label %34, label %26

26:                                               ; preds = %23
  %27 = tail call ptr @__ctype_tolower_loc()
  br label %28

28:                                               ; preds = %21, %26
  %29 = phi ptr [ %27, %26 ], [ %22, %21 ]
  %30 = load ptr, ptr %29, align 8
  %31 = getelementptr inbounds nuw i32, ptr %30, i64 %15
  %32 = load i32, ptr %31, align 4
  %33 = trunc i32 %32 to i8
  store i8 %33, ptr %13, align 1
  br label %34

34:                                               ; preds = %28, %23
  %35 = add nuw i64 %12, 1
  %36 = icmp eq i64 %35, %2
  br i1 %36, label %10, label %11
}

define dso_local range(i64 0, 2) i64 @__fn_str_is_digit(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load i8, ptr %0, align 1
  %3 = icmp eq i8 %2, 0
  br i1 %3, label %19, label %4

4:                                                ; preds = %1
  %5 = tail call ptr @__ctype_b_loc()
  %6 = load ptr, ptr %5, align 8
  br label %7

7:                                                ; preds = %4, %15
  %8 = phi ptr [ %0, %4 ], [ %16, %15 ]
  %9 = phi i8 [ %2, %4 ], [ %17, %15 ]
  %10 = zext i8 %9 to i64
  %11 = getelementptr inbounds nuw i16, ptr %6, i64 %10
  %12 = load i16, ptr %11, align 2
  %13 = and i16 %12, 2048
  %14 = icmp eq i16 %13, 0
  br i1 %14, label %19, label %15

15:                                               ; preds = %7
  %16 = getelementptr inbounds nuw i8, ptr %8, i64 1
  %17 = load i8, ptr %16, align 1
  %18 = icmp eq i8 %17, 0
  br i1 %18, label %19, label %7

19:                                               ; preds = %15, %7, %1
  %20 = phi i64 [ 0, %1 ], [ 1, %15 ], [ 0, %7 ]
  ret i64 %20
}

define dso_local range(i64 0, 2) i64 @__fn_str_is_alpha(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load i8, ptr %0, align 1
  %3 = icmp eq i8 %2, 0
  br i1 %3, label %19, label %4

4:                                                ; preds = %1
  %5 = tail call ptr @__ctype_b_loc()
  %6 = load ptr, ptr %5, align 8
  br label %7

7:                                                ; preds = %4, %15
  %8 = phi ptr [ %0, %4 ], [ %16, %15 ]
  %9 = phi i8 [ %2, %4 ], [ %17, %15 ]
  %10 = zext i8 %9 to i64
  %11 = getelementptr inbounds nuw i16, ptr %6, i64 %10
  %12 = load i16, ptr %11, align 2
  %13 = and i16 %12, 1024
  %14 = icmp eq i16 %13, 0
  br i1 %14, label %19, label %15

15:                                               ; preds = %7
  %16 = getelementptr inbounds nuw i8, ptr %8, i64 1
  %17 = load i8, ptr %16, align 1
  %18 = icmp eq i8 %17, 0
  br i1 %18, label %19, label %7

19:                                               ; preds = %15, %7, %1
  %20 = phi i64 [ 0, %1 ], [ 1, %15 ], [ 0, %7 ]
  ret i64 %20
}

define dso_local range(i64 0, 2) i64 @__fn_str_is_alnum(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load i8, ptr %0, align 1
  %3 = icmp eq i8 %2, 0
  br i1 %3, label %19, label %4

4:                                                ; preds = %1
  %5 = tail call ptr @__ctype_b_loc()
  %6 = load ptr, ptr %5, align 8
  br label %7

7:                                                ; preds = %4, %15
  %8 = phi ptr [ %0, %4 ], [ %16, %15 ]
  %9 = phi i8 [ %2, %4 ], [ %17, %15 ]
  %10 = zext i8 %9 to i64
  %11 = getelementptr inbounds nuw i16, ptr %6, i64 %10
  %12 = load i16, ptr %11, align 2
  %13 = and i16 %12, 8
  %14 = icmp eq i16 %13, 0
  br i1 %14, label %19, label %15

15:                                               ; preds = %7
  %16 = getelementptr inbounds nuw i8, ptr %8, i64 1
  %17 = load i8, ptr %16, align 1
  %18 = icmp eq i8 %17, 0
  br i1 %18, label %19, label %7

19:                                               ; preds = %15, %7, %1
  %20 = phi i64 [ 0, %1 ], [ 1, %15 ], [ 0, %7 ]
  ret i64 %20
}

define dso_local noalias noundef ptr @__fn_chr_str(i64 noundef %0) local_unnamed_addr {
  %2 = tail call noalias dereferenceable_or_null(5) ptr @malloc(i64 noundef 5)
  %3 = icmp slt i64 %0, 128
  br i1 %3, label %4, label %6

4:                                                ; preds = %1
  %5 = trunc i64 %0 to i8
  store i8 %5, ptr %2, align 1
  br label %45

6:                                                ; preds = %1
  %7 = icmp ult i64 %0, 2048
  br i1 %7, label %8, label %16

8:                                                ; preds = %6
  %9 = lshr i64 %0, 6
  %10 = trunc nuw nsw i64 %9 to i8
  %11 = or disjoint i8 %10, -64
  store i8 %11, ptr %2, align 1
  %12 = trunc i64 %0 to i8
  %13 = and i8 %12, 63
  %14 = or disjoint i8 %13, -128
  %15 = getelementptr inbounds nuw i8, ptr %2, i64 1
  store i8 %14, ptr %15, align 1
  br label %45

16:                                               ; preds = %6
  %17 = icmp ult i64 %0, 65536
  br i1 %17, label %18, label %31

18:                                               ; preds = %16
  %19 = getelementptr inbounds nuw i8, ptr %2, i64 1
  %20 = lshr i64 %0, 12
  %21 = trunc nuw nsw i64 %20 to i8
  %22 = or disjoint i8 %21, -32
  store i8 %22, ptr %2, align 1
  %23 = lshr i64 %0, 6
  %24 = trunc i64 %23 to i8
  %25 = and i8 %24, 63
  %26 = or disjoint i8 %25, -128
  store i8 %26, ptr %19, align 1
  %27 = trunc i64 %0 to i8
  %28 = and i8 %27, 63
  %29 = or disjoint i8 %28, -128
  %30 = getelementptr inbounds nuw i8, ptr %2, i64 2
  store i8 %29, ptr %30, align 1
  br label %45

31:                                               ; preds = %16
  %32 = lshr i64 %0, 6
  %33 = lshr i64 %0, 12
  %34 = lshr i64 %0, 18
  %35 = trunc i64 %0 to i8
  %36 = trunc i64 %32 to i8
  %37 = trunc i64 %33 to i8
  %38 = trunc i64 %34 to i8
  %39 = insertelement <4 x i8> poison, i8 %38, i64 0
  %40 = insertelement <4 x i8> %39, i8 %37, i64 1
  %41 = insertelement <4 x i8> %40, i8 %36, i64 2
  %42 = insertelement <4 x i8> %41, i8 %35, i64 3
  %43 = and <4 x i8> %42, <i8 -1, i8 63, i8 63, i8 63>
  %44 = or <4 x i8> %43, <i8 -16, i8 -128, i8 -128, i8 -128>
  store <4 x i8> %44, ptr %2, align 1
  br label %45

45:                                               ; preds = %8, %31, %18, %4
  %46 = phi i64 [ 2, %8 ], [ 4, %31 ], [ 3, %18 ], [ 1, %4 ]
  %47 = getelementptr inbounds nuw i8, ptr %2, i64 %46
  store i8 0, ptr %47, align 1
  ret ptr %2
}

define dso_local range(i64 0, 2097152) i64 @__fn_ord_str(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load i8, ptr %0, align 1
  %3 = zext i8 %2 to i32
  %4 = icmp sgt i8 %2, -1
  br i1 %4, label %5, label %7

5:                                                ; preds = %1
  %6 = zext nneg i8 %2 to i64
  br label %46

7:                                                ; preds = %1
  %8 = and i32 %3, 224
  %9 = icmp eq i32 %8, 192
  %10 = getelementptr inbounds nuw i8, ptr %0, i64 1
  %11 = load i8, ptr %10, align 1
  %12 = and i8 %11, 63
  %13 = zext nneg i8 %12 to i32
  br i1 %9, label %14, label %19

14:                                               ; preds = %7
  %15 = shl nuw nsw i32 %3, 6
  %16 = and i32 %15, 1984
  %17 = or disjoint i32 %16, %13
  %18 = zext nneg i32 %17 to i64
  br label %46

19:                                               ; preds = %7
  %20 = and i32 %3, 240
  %21 = icmp eq i32 %20, 224
  %22 = getelementptr inbounds nuw i8, ptr %0, i64 2
  %23 = load i8, ptr %22, align 1
  %24 = and i8 %23, 63
  %25 = zext nneg i8 %24 to i32
  br i1 %21, label %26, label %33

26:                                               ; preds = %19
  %27 = shl nuw nsw i32 %3, 12
  %28 = and i32 %27, 61440
  %29 = shl nuw nsw i32 %13, 6
  %30 = or disjoint i32 %29, %28
  %31 = or disjoint i32 %30, %25
  %32 = zext nneg i32 %31 to i64
  br label %46

33:                                               ; preds = %19
  %34 = shl nuw nsw i32 %3, 18
  %35 = and i32 %34, 1835008
  %36 = shl nuw nsw i32 %13, 12
  %37 = or disjoint i32 %36, %35
  %38 = shl nuw nsw i32 %25, 6
  %39 = or disjoint i32 %37, %38
  %40 = getelementptr inbounds nuw i8, ptr %0, i64 3
  %41 = load i8, ptr %40, align 1
  %42 = and i8 %41, 63
  %43 = zext nneg i8 %42 to i32
  %44 = or disjoint i32 %39, %43
  %45 = zext nneg i32 %44 to i64
  br label %46

46:                                               ; preds = %33, %26, %14, %5
  %47 = phi i64 [ %6, %5 ], [ %18, %14 ], [ %32, %26 ], [ %45, %33 ]
  ret i64 %47
}

define dso_local noalias noundef ptr @__fn_str_hex(i64 noundef %0) local_unnamed_addr {
  %2 = alloca [32 x i8], align 16
  %3 = alloca [16 x i8], align 16
  %4 = icmp eq i64 %0, 0
  br i1 %4, label %5, label %6

5:                                                ; preds = %1
  store i8 48, ptr %2, align 16
  br label %73

6:                                                ; preds = %1
  br label %13

7:                                                ; preds = %13
  %8 = and i64 %23, 4294967295
  %9 = and i64 %23, 3
  %10 = icmp ult i64 %14, 3
  br i1 %10, label %55, label %11

11:                                               ; preds = %7
  %12 = and i64 %23, 9223372036854775804
  br label %27

13:                                               ; preds = %6, %13
  %14 = phi i64 [ 0, %6 ], [ %23, %13 ]
  %15 = phi i64 [ %0, %6 ], [ %25, %13 ]
  %16 = trunc i64 %15 to i32
  %17 = and i32 %16, 15
  %18 = icmp ult i32 %17, 10
  %19 = or disjoint i32 %17, 48
  %20 = add nuw nsw i32 %17, 87
  %21 = select i1 %18, i32 %19, i32 %20
  %22 = trunc nuw nsw i32 %21 to i8
  %23 = add nuw nsw i64 %14, 1
  %24 = getelementptr inbounds nuw i8, ptr %3, i64 %14
  store i8 %22, ptr %24, align 1
  %25 = lshr i64 %15, 4
  %26 = icmp eq i64 %25, 0
  br i1 %26, label %7, label %13

27:                                               ; preds = %27, %11
  %28 = phi i64 [ %8, %11 ], [ %45, %27 ]
  %29 = phi i64 [ 0, %11 ], [ %48, %27 ]
  %30 = phi i64 [ 0, %11 ], [ %51, %27 ]
  %31 = getelementptr i8, ptr %3, i64 %28
  %32 = getelementptr i8, ptr %31, i64 -1
  %33 = load i8, ptr %32, align 1
  %34 = getelementptr inbounds nuw i8, ptr %2, i64 %29
  store i8 %33, ptr %34, align 4
  %35 = getelementptr i8, ptr %3, i64 %28
  %36 = getelementptr i8, ptr %35, i64 -2
  %37 = load i8, ptr %36, align 1
  %38 = getelementptr inbounds nuw i8, ptr %2, i64 %29
  %39 = getelementptr inbounds nuw i8, ptr %38, i64 1
  store i8 %37, ptr %39, align 1
  %40 = getelementptr i8, ptr %3, i64 %28
  %41 = getelementptr i8, ptr %40, i64 -3
  %42 = load i8, ptr %41, align 1
  %43 = getelementptr inbounds nuw i8, ptr %2, i64 %29
  %44 = getelementptr inbounds nuw i8, ptr %43, i64 2
  store i8 %42, ptr %44, align 2
  %45 = add nsw i64 %28, -4
  %46 = getelementptr inbounds i8, ptr %3, i64 %45
  %47 = load i8, ptr %46, align 1
  %48 = add nuw nsw i64 %29, 4
  %49 = getelementptr inbounds nuw i8, ptr %2, i64 %29
  %50 = getelementptr inbounds nuw i8, ptr %49, i64 3
  store i8 %47, ptr %50, align 1
  %51 = add i64 %30, 4
  %52 = icmp eq i64 %51, %12
  br i1 %52, label %53, label %27

53:                                               ; preds = %27
  %54 = icmp eq i64 %9, 0
  br i1 %54, label %70, label %55

55:                                               ; preds = %53, %7
  %56 = phi i64 [ %8, %7 ], [ %45, %53 ]
  %57 = phi i64 [ 0, %7 ], [ %48, %53 ]
  %58 = icmp ne i64 %9, 0
  tail call void @llvm.assume(i1 %58)
  br label %59

59:                                               ; preds = %59, %55
  %60 = phi i64 [ %56, %55 ], [ %63, %59 ]
  %61 = phi i64 [ %57, %55 ], [ %66, %59 ]
  %62 = phi i64 [ 0, %55 ], [ %68, %59 ]
  %63 = add nsw i64 %60, -1
  %64 = getelementptr inbounds i8, ptr %3, i64 %63
  %65 = load i8, ptr %64, align 1
  %66 = add nuw nsw i64 %61, 1
  %67 = getelementptr inbounds nuw i8, ptr %2, i64 %61
  store i8 %65, ptr %67, align 1
  %68 = add i64 %62, 1
  %69 = icmp eq i64 %68, %9
  br i1 %69, label %70, label %59

70:                                               ; preds = %59, %53
  %71 = phi i64 [ %48, %53 ], [ %66, %59 ]
  %72 = and i64 %71, 4294967295
  br label %73

73:                                               ; preds = %5, %70
  %74 = phi i64 [ 1, %5 ], [ %72, %70 ]
  %75 = getelementptr inbounds nuw i8, ptr %2, i64 %74
  store i8 0, ptr %75, align 1
  %76 = add nuw nsw i64 %74, 1
  %77 = tail call noalias noundef ptr @malloc(i64 noundef %76)
  call void @llvm.memcpy.p0.p0.i64(ptr align 1 %77, ptr nonnull readonly align 16 %2, i64 %74, i1 false)
  %78 = getelementptr inbounds nuw i8, ptr %77, i64 %74
  store i8 0, ptr %78, align 1
  ret ptr %77
}

define dso_local noalias noundef ptr @__fn_str_bin(i64 noundef %0) local_unnamed_addr {
  %2 = alloca [70 x i8], align 16
  %3 = alloca [64 x i8], align 16
  %4 = icmp eq i64 %0, 0
  br i1 %4, label %5, label %6

5:                                                ; preds = %1
  store i8 48, ptr %2, align 16
  br label %69

6:                                                ; preds = %1
  br label %13

7:                                                ; preds = %13
  %8 = and i64 %19, 4294967295
  %9 = and i64 %19, 3
  %10 = icmp ult i64 %14, 3
  br i1 %10, label %51, label %11

11:                                               ; preds = %7
  %12 = and i64 %19, 9223372036854775804
  br label %23

13:                                               ; preds = %6, %13
  %14 = phi i64 [ 0, %6 ], [ %19, %13 ]
  %15 = phi i64 [ %0, %6 ], [ %21, %13 ]
  %16 = and i64 %15, 1
  %17 = icmp eq i64 %16, 0
  %18 = select i1 %17, i8 48, i8 49
  %19 = add nuw nsw i64 %14, 1
  %20 = getelementptr inbounds nuw i8, ptr %3, i64 %14
  store i8 %18, ptr %20, align 1
  %21 = lshr i64 %15, 1
  %22 = icmp eq i64 %21, 0
  br i1 %22, label %7, label %13

23:                                               ; preds = %23, %11
  %24 = phi i64 [ 0, %11 ], [ %44, %23 ]
  %25 = phi i64 [ %8, %11 ], [ %41, %23 ]
  %26 = phi i64 [ 0, %11 ], [ %47, %23 ]
  %27 = getelementptr i8, ptr %3, i64 %25
  %28 = getelementptr i8, ptr %27, i64 -1
  %29 = load i8, ptr %28, align 1
  %30 = getelementptr inbounds nuw i8, ptr %2, i64 %24
  store i8 %29, ptr %30, align 4
  %31 = getelementptr i8, ptr %3, i64 %25
  %32 = getelementptr i8, ptr %31, i64 -2
  %33 = load i8, ptr %32, align 1
  %34 = getelementptr inbounds nuw i8, ptr %2, i64 %24
  %35 = getelementptr inbounds nuw i8, ptr %34, i64 1
  store i8 %33, ptr %35, align 1
  %36 = getelementptr i8, ptr %3, i64 %25
  %37 = getelementptr i8, ptr %36, i64 -3
  %38 = load i8, ptr %37, align 1
  %39 = getelementptr inbounds nuw i8, ptr %2, i64 %24
  %40 = getelementptr inbounds nuw i8, ptr %39, i64 2
  store i8 %38, ptr %40, align 2
  %41 = add nsw i64 %25, -4
  %42 = getelementptr inbounds i8, ptr %3, i64 %41
  %43 = load i8, ptr %42, align 1
  %44 = add nuw nsw i64 %24, 4
  %45 = getelementptr inbounds nuw i8, ptr %2, i64 %24
  %46 = getelementptr inbounds nuw i8, ptr %45, i64 3
  store i8 %43, ptr %46, align 1
  %47 = add i64 %26, 4
  %48 = icmp eq i64 %47, %12
  br i1 %48, label %49, label %23

49:                                               ; preds = %23
  %50 = icmp eq i64 %9, 0
  br i1 %50, label %66, label %51

51:                                               ; preds = %49, %7
  %52 = phi i64 [ 0, %7 ], [ %44, %49 ]
  %53 = phi i64 [ %8, %7 ], [ %41, %49 ]
  %54 = icmp ne i64 %9, 0
  tail call void @llvm.assume(i1 %54)
  br label %55

55:                                               ; preds = %55, %51
  %56 = phi i64 [ %52, %51 ], [ %62, %55 ]
  %57 = phi i64 [ %53, %51 ], [ %59, %55 ]
  %58 = phi i64 [ 0, %51 ], [ %64, %55 ]
  %59 = add nsw i64 %57, -1
  %60 = getelementptr inbounds i8, ptr %3, i64 %59
  %61 = load i8, ptr %60, align 1
  %62 = add nuw nsw i64 %56, 1
  %63 = getelementptr inbounds nuw i8, ptr %2, i64 %56
  store i8 %61, ptr %63, align 1
  %64 = add i64 %58, 1
  %65 = icmp eq i64 %64, %9
  br i1 %65, label %66, label %55

66:                                               ; preds = %55, %49
  %67 = phi i64 [ %44, %49 ], [ %62, %55 ]
  %68 = and i64 %67, 4294967295
  br label %69

69:                                               ; preds = %5, %66
  %70 = phi i64 [ 1, %5 ], [ %68, %66 ]
  %71 = getelementptr inbounds nuw i8, ptr %2, i64 %70
  store i8 0, ptr %71, align 1
  %72 = add nuw nsw i64 %70, 1
  %73 = tail call noalias noundef ptr @malloc(i64 noundef %72)
  call void @llvm.memcpy.p0.p0.i64(ptr align 1 %73, ptr nonnull readonly align 16 %2, i64 %70, i1 false)
  %74 = getelementptr inbounds nuw i8, ptr %73, i64 %70
  store i8 0, ptr %74, align 1
  ret ptr %73
}

define dso_local noalias noundef ptr @__fn_str_oct(i64 noundef %0) local_unnamed_addr {
  %2 = alloca [30 x i8], align 16
  %3 = alloca [24 x i8], align 16
  %4 = icmp eq i64 %0, 0
  br i1 %4, label %5, label %6

5:                                                ; preds = %1
  store i8 48, ptr %2, align 16
  br label %69

6:                                                ; preds = %1
  br label %13

7:                                                ; preds = %13
  %8 = and i64 %19, 4294967295
  %9 = and i64 %19, 3
  %10 = icmp ult i64 %14, 3
  br i1 %10, label %51, label %11

11:                                               ; preds = %7
  %12 = and i64 %19, 9223372036854775804
  br label %23

13:                                               ; preds = %6, %13
  %14 = phi i64 [ 0, %6 ], [ %19, %13 ]
  %15 = phi i64 [ %0, %6 ], [ %21, %13 ]
  %16 = trunc i64 %15 to i8
  %17 = and i8 %16, 7
  %18 = or disjoint i8 %17, 48
  %19 = add nuw nsw i64 %14, 1
  %20 = getelementptr inbounds nuw i8, ptr %3, i64 %14
  store i8 %18, ptr %20, align 1
  %21 = lshr i64 %15, 3
  %22 = icmp eq i64 %21, 0
  br i1 %22, label %7, label %13

23:                                               ; preds = %23, %11
  %24 = phi i64 [ 0, %11 ], [ %44, %23 ]
  %25 = phi i64 [ %8, %11 ], [ %41, %23 ]
  %26 = phi i64 [ 0, %11 ], [ %47, %23 ]
  %27 = getelementptr i8, ptr %3, i64 %25
  %28 = getelementptr i8, ptr %27, i64 -1
  %29 = load i8, ptr %28, align 1
  %30 = getelementptr inbounds nuw i8, ptr %2, i64 %24
  store i8 %29, ptr %30, align 4
  %31 = getelementptr i8, ptr %3, i64 %25
  %32 = getelementptr i8, ptr %31, i64 -2
  %33 = load i8, ptr %32, align 1
  %34 = getelementptr inbounds nuw i8, ptr %2, i64 %24
  %35 = getelementptr inbounds nuw i8, ptr %34, i64 1
  store i8 %33, ptr %35, align 1
  %36 = getelementptr i8, ptr %3, i64 %25
  %37 = getelementptr i8, ptr %36, i64 -3
  %38 = load i8, ptr %37, align 1
  %39 = getelementptr inbounds nuw i8, ptr %2, i64 %24
  %40 = getelementptr inbounds nuw i8, ptr %39, i64 2
  store i8 %38, ptr %40, align 2
  %41 = add nsw i64 %25, -4
  %42 = getelementptr inbounds i8, ptr %3, i64 %41
  %43 = load i8, ptr %42, align 1
  %44 = add nuw nsw i64 %24, 4
  %45 = getelementptr inbounds nuw i8, ptr %2, i64 %24
  %46 = getelementptr inbounds nuw i8, ptr %45, i64 3
  store i8 %43, ptr %46, align 1
  %47 = add i64 %26, 4
  %48 = icmp eq i64 %47, %12
  br i1 %48, label %49, label %23

49:                                               ; preds = %23
  %50 = icmp eq i64 %9, 0
  br i1 %50, label %66, label %51

51:                                               ; preds = %49, %7
  %52 = phi i64 [ 0, %7 ], [ %44, %49 ]
  %53 = phi i64 [ %8, %7 ], [ %41, %49 ]
  %54 = icmp ne i64 %9, 0
  tail call void @llvm.assume(i1 %54)
  br label %55

55:                                               ; preds = %55, %51
  %56 = phi i64 [ %52, %51 ], [ %62, %55 ]
  %57 = phi i64 [ %53, %51 ], [ %59, %55 ]
  %58 = phi i64 [ 0, %51 ], [ %64, %55 ]
  %59 = add nsw i64 %57, -1
  %60 = getelementptr inbounds i8, ptr %3, i64 %59
  %61 = load i8, ptr %60, align 1
  %62 = add nuw nsw i64 %56, 1
  %63 = getelementptr inbounds nuw i8, ptr %2, i64 %56
  store i8 %61, ptr %63, align 1
  %64 = add i64 %58, 1
  %65 = icmp eq i64 %64, %9
  br i1 %65, label %66, label %55

66:                                               ; preds = %55, %49
  %67 = phi i64 [ %44, %49 ], [ %62, %55 ]
  %68 = and i64 %67, 4294967295
  br label %69

69:                                               ; preds = %5, %66
  %70 = phi i64 [ 1, %5 ], [ %68, %66 ]
  %71 = getelementptr inbounds nuw i8, ptr %2, i64 %70
  store i8 0, ptr %71, align 1
  %72 = add nuw nsw i64 %70, 1
  %73 = tail call noalias noundef ptr @malloc(i64 noundef %72)
  call void @llvm.memcpy.p0.p0.i64(ptr align 1 %73, ptr nonnull readonly align 16 %2, i64 %70, i1 false)
  %74 = getelementptr inbounds nuw i8, ptr %73, i64 %70
  store i8 0, ptr %74, align 1
  ret ptr %73
}



define dso_local noalias ptr @__fn_str_replace_all(ptr noundef %0, ptr noundef readonly %1, ptr noundef readonly %2) local_unnamed_addr {
  %4 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %1)
  %5 = icmp eq i64 %4, 0
  br i1 %5, label %6, label %11

6:                                                ; preds = %3
  %7 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %8 = add i64 %7, 1
  %9 = tail call noalias noundef ptr @malloc(i64 noundef %8)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %9, ptr nonnull readonly align 1 %0, i64 %7, i1 false)
  %10 = getelementptr inbounds nuw i8, ptr %9, i64 %7
  store i8 0, ptr %10, align 1
  br label %57

11:                                               ; preds = %3
  %12 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %2)
  %13 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %14 = add i64 %13, 16
  %15 = tail call noalias ptr @malloc(i64 noundef %14)
  %16 = tail call ptr @strstr(ptr noundef nonnull dereferenceable(1) %0, ptr noundef nonnull dereferenceable(1) %1)
  %17 = icmp eq ptr %16, null
  br i1 %17, label %42, label %18

18:                                               ; preds = %11, %34
  %19 = phi ptr [ %40, %34 ], [ %16, %11 ]
  %20 = phi i64 [ %36, %34 ], [ %14, %11 ]
  %21 = phi ptr [ %39, %34 ], [ %0, %11 ]
  %22 = phi i64 [ %28, %34 ], [ 0, %11 ]
  %23 = phi ptr [ %35, %34 ], [ %15, %11 ]
  %24 = ptrtoint ptr %19 to i64
  %25 = ptrtoint ptr %21 to i64
  %26 = sub i64 %24, %25
  %27 = add i64 %26, %22
  %28 = add i64 %27, %12
  %29 = add i64 %28, 1
  %30 = icmp ugt i64 %29, %20
  br i1 %30, label %31, label %34

31:                                               ; preds = %18
  %32 = shl i64 %29, 1
  %33 = tail call ptr @realloc(ptr noundef %23, i64 noundef %32)
  br label %34

34:                                               ; preds = %31, %18
  %35 = phi ptr [ %33, %31 ], [ %23, %18 ]
  %36 = phi i64 [ %32, %31 ], [ %20, %18 ]
  %37 = getelementptr inbounds nuw i8, ptr %35, i64 %22
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %37, ptr nonnull align 1 %21, i64 %26, i1 false)
  %38 = getelementptr inbounds nuw i8, ptr %35, i64 %27
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %38, ptr nonnull align 1 %2, i64 %12, i1 false)
  %39 = getelementptr inbounds nuw i8, ptr %19, i64 %4
  %40 = tail call ptr @strstr(ptr noundef nonnull dereferenceable(1) %39, ptr noundef nonnull dereferenceable(1) %1)
  %41 = icmp eq ptr %40, null
  br i1 %41, label %42, label %18

42:                                               ; preds = %34, %11
  %43 = phi ptr [ %15, %11 ], [ %35, %34 ]
  %44 = phi i64 [ 0, %11 ], [ %28, %34 ]
  %45 = phi ptr [ %0, %11 ], [ %39, %34 ]
  %46 = phi i64 [ %14, %11 ], [ %36, %34 ]
  %47 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %45)
  %48 = add i64 %47, %44
  %49 = add i64 %48, 1
  %50 = icmp ugt i64 %49, %46
  br i1 %50, label %51, label %53

51:                                               ; preds = %42
  %52 = tail call ptr @realloc(ptr noundef %43, i64 noundef %49)
  br label %53

53:                                               ; preds = %51, %42
  %54 = phi ptr [ %52, %51 ], [ %43, %42 ]
  %55 = getelementptr inbounds nuw i8, ptr %54, i64 %44
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %55, ptr nonnull align 1 %45, i64 %47, i1 false)
  %56 = getelementptr inbounds nuw i8, ptr %54, i64 %48
  store i8 0, ptr %56, align 1
  br label %57

57:                                               ; preds = %53, %6
  %58 = phi ptr [ %9, %6 ], [ %54, %53 ]
  ret ptr %58
}

define dso_local range(i64 0, -9223372036854775807) i64 @__fn_gcd_i64(i64 noundef %0, i64 noundef %1) local_unnamed_addr {
  %3 = tail call noundef range(i64 0, -9223372036854775807) i64 @llvm.abs.i64(i64 %0, i1 false)
  %4 = icmp eq i64 %1, 0
  br i1 %4, label %12, label %5

5:                                                ; preds = %2
  %6 = tail call noundef range(i64 0, -9223372036854775807) i64 @llvm.abs.i64(i64 %1, i1 false)
  br label %7

7:                                                ; preds = %5, %7
  %8 = phi i64 [ %9, %7 ], [ %3, %5 ]
  %9 = phi i64 [ %10, %7 ], [ %6, %5 ]
  %10 = urem i64 %8, %9
  %11 = icmp eq i64 %10, 0
  br i1 %11, label %12, label %7

12:                                               ; preds = %7, %2
  %13 = phi i64 [ %3, %2 ], [ %9, %7 ]
  ret i64 %13
}

define dso_local i64 @__fn_lcm_i64(i64 noundef %0, i64 noundef %1) local_unnamed_addr {
  %3 = icmp eq i64 %0, 0
  %4 = icmp eq i64 %1, 0
  %5 = or i1 %3, %4
  br i1 %5, label %17, label %6

6:                                                ; preds = %2
  %7 = tail call noundef range(i64 0, -9223372036854775807) i64 @llvm.abs.i64(i64 %0, i1 false)
  %8 = tail call noundef range(i64 0, -9223372036854775807) i64 @llvm.abs.i64(i64 %1, i1 false)
  br label %9

9:                                                ; preds = %9, %6
  %10 = phi i64 [ %11, %9 ], [ %7, %6 ]
  %11 = phi i64 [ %12, %9 ], [ %8, %6 ]
  %12 = urem i64 %10, %11
  %13 = icmp eq i64 %12, 0
  br i1 %13, label %14, label %9

14:                                               ; preds = %9
  %15 = udiv i64 %7, %11
  %16 = mul i64 %15, %8
  br label %17

17:                                               ; preds = %2, %14
  %18 = phi i64 [ %16, %14 ], [ 0, %2 ]
  ret i64 %18
}

define dso_local i64 @__fn_pow_i64(i64 noundef %0, i64 noundef %1) local_unnamed_addr {
  %3 = icmp slt i64 %1, 0
  br i1 %3, label %17, label %4

4:                                                ; preds = %2
  %5 = icmp eq i64 %1, 0
  br i1 %5, label %17, label %6

6:                                                ; preds = %4, %6
  %7 = phi i64 [ %15, %6 ], [ %1, %4 ]
  %8 = phi i64 [ %14, %6 ], [ %0, %4 ]
  %9 = phi i64 [ %13, %6 ], [ 1, %4 ]
  %10 = and i64 %7, 1
  %11 = icmp eq i64 %10, 0
  %12 = select i1 %11, i64 1, i64 %8
  %13 = mul i64 %12, %9
  %14 = mul i64 %8, %8
  %15 = lshr i64 %7, 1
  %16 = icmp eq i64 %15, 0
  br i1 %16, label %17, label %6

17:                                               ; preds = %6, %4, %2
  %18 = phi i64 [ 0, %2 ], [ 1, %4 ], [ %13, %6 ]
  ret i64 %18
}

define dso_local range(i64 0, -4611686018427387904) i64 @__fn_isqrt_i64(i64 noundef %0) local_unnamed_addr {
  %2 = icmp slt i64 %0, 1
  br i1 %2, label %22, label %3

3:                                                ; preds = %1, %3
  %4 = phi i64 [ %6, %3 ], [ 4611686018427387904, %1 ]
  %5 = icmp ugt i64 %4, %0
  %6 = lshr i64 %4, 2
  br i1 %5, label %3, label %7

7:                                                ; preds = %3
  %8 = icmp eq i64 %4, 0
  br i1 %8, label %22, label %9

9:                                                ; preds = %7, %9
  %10 = phi i64 [ %20, %9 ], [ %4, %7 ]
  %11 = phi i64 [ %19, %9 ], [ 0, %7 ]
  %12 = phi i64 [ %17, %9 ], [ %0, %7 ]
  %13 = add i64 %10, %11
  %14 = icmp ult i64 %12, %13
  %15 = lshr i64 %11, 1
  %16 = select i1 %14, i64 0, i64 %13
  %17 = sub nuw i64 %12, %16
  %18 = select i1 %14, i64 0, i64 %10
  %19 = add nuw i64 %18, %15
  %20 = lshr i64 %10, 2
  %21 = icmp eq i64 %20, 0
  br i1 %21, label %22, label %9

22:                                               ; preds = %9, %7, %1
  %23 = phi i64 [ 0, %1 ], [ 0, %7 ], [ %19, %9 ]
  ret i64 %23
}

define dso_local i64 @__fn_factorial_i64(i64 noundef %0) local_unnamed_addr {
  %2 = icmp slt i64 %0, 2
  br i1 %2, label %24, label %3

3:                                                ; preds = %1
  %4 = add nsw i64 %0, -1
  %5 = add nsw i64 %0, -2
  %6 = and i64 %4, 7
  %7 = icmp ult i64 %5, 7
  br i1 %7, label %12, label %8

8:                                                ; preds = %3
  %9 = and i64 %4, -8
  br label %26

10:                                               ; preds = %26
  %11 = icmp eq i64 %6, 0
  br i1 %11, label %24, label %12

12:                                               ; preds = %10, %3
  %13 = phi i64 [ 2, %3 ], [ %45, %10 ]
  %14 = phi i64 [ 1, %3 ], [ %44, %10 ]
  %15 = icmp ne i64 %6, 0
  tail call void @llvm.assume(i1 %15)
  br label %16

16:                                               ; preds = %16, %12
  %17 = phi i64 [ %21, %16 ], [ %13, %12 ]
  %18 = phi i64 [ %20, %16 ], [ %14, %12 ]
  %19 = phi i64 [ %22, %16 ], [ 0, %12 ]
  %20 = mul i64 %17, %18
  %21 = add nuw i64 %17, 1
  %22 = add i64 %19, 1
  %23 = icmp eq i64 %22, %6
  br i1 %23, label %24, label %16

24:                                               ; preds = %10, %16, %1
  %25 = phi i64 [ 1, %1 ], [ %44, %10 ], [ %20, %16 ]
  ret i64 %25

26:                                               ; preds = %26, %8
  %27 = phi i64 [ 2, %8 ], [ %45, %26 ]
  %28 = phi i64 [ 1, %8 ], [ %44, %26 ]
  %29 = phi i64 [ 0, %8 ], [ %46, %26 ]
  %30 = mul i64 %27, %28
  %31 = or disjoint i64 %27, 1
  %32 = mul i64 %31, %30
  %33 = add nuw nsw i64 %27, 2
  %34 = mul i64 %33, %32
  %35 = add nuw nsw i64 %27, 3
  %36 = mul i64 %35, %34
  %37 = add nuw nsw i64 %27, 4
  %38 = mul i64 %37, %36
  %39 = add nuw nsw i64 %27, 5
  %40 = mul i64 %39, %38
  %41 = add nuw i64 %27, 6
  %42 = mul i64 %41, %40
  %43 = add nuw i64 %27, 7
  %44 = mul i64 %43, %42
  %45 = add nuw i64 %27, 8
  %46 = add i64 %29, 8
  %47 = icmp eq i64 %46, %9
  br i1 %47, label %10, label %26
}

define dso_local range(i64 -1, 2) i64 @__fn_sign_i64(i64 noundef %0) local_unnamed_addr {
  %2 = ashr i64 %0, 63
  %3 = icmp ne i64 %0, 0
  %4 = zext i1 %3 to i64
  %5 = or i64 %2, %4
  ret i64 %5
}

define dso_local range(i64 0, 65) i64 @__fn_popcount_i64(i64 noundef %0) local_unnamed_addr {
  %2 = tail call range(i64 0, 65) i64 @llvm.ctpop.i64(i64 %0)
  ret i64 %2
}

define dso_local range(i64 0, 65) i64 @__fn_clz_i64(i64 noundef %0) local_unnamed_addr {
  %2 = tail call range(i64 0, 65) i64 @llvm.ctlz.i64(i64 %0, i1 false)
  ret i64 %2
}

define dso_local range(i64 0, 65) i64 @__fn_ctz_i64(i64 noundef %0) local_unnamed_addr {
  %2 = tail call range(i64 0, 65) i64 @llvm.cttz.i64(i64 %0, i1 false)
  ret i64 %2
}

define dso_local i64 @__fn_rotl_i64(i64 noundef %0, i64 noundef %1) local_unnamed_addr {
  %3 = trunc i64 %1 to i32
  %4 = and i32 %3, 63
  %5 = icmp eq i32 %4, 0
  br i1 %5, label %13, label %6

6:                                                ; preds = %2
  %7 = and i64 %1, 63
  %8 = shl i64 %0, %7
  %9 = sub nuw nsw i32 64, %4
  %10 = zext nneg i32 %9 to i64
  %11 = lshr i64 %0, %10
  %12 = or i64 %11, %8
  br label %13

13:                                               ; preds = %2, %6
  %14 = phi i64 [ %12, %6 ], [ %0, %2 ]
  ret i64 %14
}

define dso_local i64 @__fn_rotr_i64(i64 noundef %0, i64 noundef %1) local_unnamed_addr {
  %3 = trunc i64 %1 to i32
  %4 = and i32 %3, 63
  %5 = icmp eq i32 %4, 0
  br i1 %5, label %13, label %6

6:                                                ; preds = %2
  %7 = and i64 %1, 63
  %8 = lshr i64 %0, %7
  %9 = sub nuw nsw i32 64, %4
  %10 = zext nneg i32 %9 to i64
  %11 = shl i64 %0, %10
  %12 = or i64 %11, %8
  br label %13

13:                                               ; preds = %2, %6
  %14 = phi i64 [ %12, %6 ], [ %0, %2 ]
  ret i64 %14
}

define dso_local noundef i64 @__fn_byteswap_i64(i64 noundef %0) local_unnamed_addr {
  %2 = tail call i64 @llvm.bswap.i64(i64 %0)
  ret i64 %2
}

define dso_local i64 @__fn_mod_pos(i64 noundef %0, i64 noundef %1) local_unnamed_addr {
  %3 = icmp eq i64 %1, 0
  br i1 %3, label %12, label %4

4:                                                ; preds = %2
  %5 = srem i64 %0, %1
  %6 = icmp eq i64 %5, 0
  br i1 %6, label %12, label %7

7:                                                ; preds = %4
  %8 = xor i64 %5, %1
  %9 = icmp slt i64 %8, 0
  %10 = select i1 %9, i64 %1, i64 0
  %11 = add nsw i64 %10, %5
  br label %12

12:                                               ; preds = %7, %4, %2
  %13 = phi i64 [ 0, %2 ], [ 0, %4 ], [ %11, %7 ]
  ret i64 %13
}

define dso_local noundef i64 @__fn_clamp_i64(i64 noundef %0, i64 noundef %1, i64 noundef %2) local_unnamed_addr {
  %4 = icmp slt i64 %0, %1
  %5 = tail call i64 @llvm.smin.i64(i64 %0, i64 %2)
  %6 = select i1 %4, i64 %1, i64 %5
  ret i64 %6
}

define dso_local noundef double @__fn_clamp_f64(double noundef %0, double noundef %1, double noundef %2) local_unnamed_addr {
  %4 = fcmp olt double %0, %1
  %5 = fcmp ogt double %0, %2
  %6 = select i1 %5, double %2, double %0
  %7 = select i1 %4, double %1, double %6
  ret double %7
}

define dso_local double @__fn_hypot_f64(double noundef %0, double noundef %1) local_unnamed_addr {
  %3 = tail call double @hypot(double noundef %0, double noundef %1)
  ret double %3
}

define dso_local double @__fn_atan2_f64(double noundef %0, double noundef %1) local_unnamed_addr {
  %3 = tail call double @atan2(double noundef %0, double noundef %1)
  ret double %3
}

define dso_local double @__fn_asin_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @asin(double noundef %0)
  ret double %2
}

define dso_local double @__fn_acos_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @acos(double noundef %0)
  ret double %2
}

define dso_local double @__fn_atan_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @atan(double noundef %0)
  ret double %2
}

define dso_local noundef double @__fn_trunc_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @llvm.trunc.f64(double %0)
  ret double %2
}

define dso_local noundef double @__fn_fract_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @llvm.trunc.f64(double %0)
  %3 = fsub double %0, %2
  ret double %3
}

define dso_local noundef double @__fn_lerp_f64(double noundef %0, double noundef %1, double noundef %2) local_unnamed_addr {
  %4 = fsub double %1, %0
  %5 = tail call double @llvm.fmuladd.f64(double %4, double %2, double %0)
  ret double %5
}

define dso_local noundef double @__fn_deg2rad(double noundef %0) local_unnamed_addr {
  %2 = fmul double %0, 0x3F91DF46A2529D39
  ret double %2
}

define dso_local noundef double @__fn_rad2deg(double noundef %0) local_unnamed_addr {
  %2 = fmul double %0, 0x404CA5DC1A63C1F8
  ret double %2
}

define dso_local noundef double @__fn_min_f64(double noundef %0, double noundef %1) local_unnamed_addr {
  %3 = fcmp olt double %0, %1
  %4 = select i1 %3, double %0, double %1
  ret double %4
}

define dso_local noundef double @__fn_max_f64(double noundef %0, double noundef %1) local_unnamed_addr {
  %3 = fcmp ogt double %0, %1
  %4 = select i1 %3, double %0, double %1
  ret double %4
}

define dso_local noundef double @__fn_abs_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @llvm.fabs.f64(double %0)
  ret double %2
}

define dso_local range(i64 -1, 2) i64 @__fn_sign_f64(double noundef %0) local_unnamed_addr {
  %2 = fcmp ogt double %0, 0.000000e+00
  %3 = zext i1 %2 to i64
  %4 = fcmp olt double %0, 0.000000e+00
  %5 = sext i1 %4 to i64
  %6 = add nsw i64 %5, %3
  ret i64 %6
}

define dso_local double @__fn_pow_f64(double noundef %0, double noundef %1) local_unnamed_addr {
  %3 = tail call double @pow(double noundef %0, double noundef %1)
  ret double %3
}

define dso_local double @__fn_log10_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @log10(double noundef %0)
  ret double %2
}

define dso_local double @__fn_log2_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @log2(double noundef %0)
  ret double %2
}

define dso_local double @__fn_exp2_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @exp2(double noundef %0)
  ret double %2
}

define dso_local double @__fn_sinh_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @sinh(double noundef %0)
  ret double %2
}

define dso_local double @__fn_cosh_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @cosh(double noundef %0)
  ret double %2
}

define dso_local double @__fn_tanh_f64(double noundef %0) local_unnamed_addr {
  %2 = tail call double @tanh(double noundef %0)
  ret double %2
}

define dso_local i64 @__fn_arr_sum_i64(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load ptr, ptr %0, align 8
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp sgt i64 %4, 0
  br i1 %5, label %6, label %27

6:                                                ; preds = %1
  %7 = and i64 %4, 7
  %8 = icmp ult i64 %4, 8
  br i1 %8, label %13, label %9

9:                                                ; preds = %6
  %10 = and i64 %4, 9223372036854775800
  br label %29

11:                                               ; preds = %29
  %12 = icmp eq i64 %7, 0
  br i1 %12, label %27, label %13

13:                                               ; preds = %11, %6
  %14 = phi i64 [ 0, %6 ], [ %64, %11 ]
  %15 = phi i64 [ 0, %6 ], [ %63, %11 ]
  %16 = icmp ne i64 %7, 0
  tail call void @llvm.assume(i1 %16)
  br label %17

17:                                               ; preds = %17, %13
  %18 = phi i64 [ %24, %17 ], [ %14, %13 ]
  %19 = phi i64 [ %23, %17 ], [ %15, %13 ]
  %20 = phi i64 [ %25, %17 ], [ 0, %13 ]
  %21 = getelementptr inbounds nuw i64, ptr %2, i64 %18
  %22 = load i64, ptr %21, align 8
  %23 = add nsw i64 %22, %19
  %24 = add nuw nsw i64 %18, 1
  %25 = add i64 %20, 1
  %26 = icmp eq i64 %25, %7
  br i1 %26, label %27, label %17

27:                                               ; preds = %11, %17, %1
  %28 = phi i64 [ 0, %1 ], [ %63, %11 ], [ %23, %17 ]
  ret i64 %28

29:                                               ; preds = %29, %9
  %30 = phi i64 [ 0, %9 ], [ %64, %29 ]
  %31 = phi i64 [ 0, %9 ], [ %63, %29 ]
  %32 = phi i64 [ 0, %9 ], [ %65, %29 ]
  %33 = getelementptr inbounds nuw i64, ptr %2, i64 %30
  %34 = load i64, ptr %33, align 8
  %35 = add nsw i64 %34, %31
  %36 = getelementptr inbounds nuw i64, ptr %2, i64 %30
  %37 = getelementptr inbounds nuw i8, ptr %36, i64 8
  %38 = load i64, ptr %37, align 8
  %39 = add nsw i64 %38, %35
  %40 = getelementptr inbounds nuw i64, ptr %2, i64 %30
  %41 = getelementptr inbounds nuw i8, ptr %40, i64 16
  %42 = load i64, ptr %41, align 8
  %43 = add nsw i64 %42, %39
  %44 = getelementptr inbounds nuw i64, ptr %2, i64 %30
  %45 = getelementptr inbounds nuw i8, ptr %44, i64 24
  %46 = load i64, ptr %45, align 8
  %47 = add nsw i64 %46, %43
  %48 = getelementptr inbounds nuw i64, ptr %2, i64 %30
  %49 = getelementptr inbounds nuw i8, ptr %48, i64 32
  %50 = load i64, ptr %49, align 8
  %51 = add nsw i64 %50, %47
  %52 = getelementptr inbounds nuw i64, ptr %2, i64 %30
  %53 = getelementptr inbounds nuw i8, ptr %52, i64 40
  %54 = load i64, ptr %53, align 8
  %55 = add nsw i64 %54, %51
  %56 = getelementptr inbounds nuw i64, ptr %2, i64 %30
  %57 = getelementptr inbounds nuw i8, ptr %56, i64 48
  %58 = load i64, ptr %57, align 8
  %59 = add nsw i64 %58, %55
  %60 = getelementptr inbounds nuw i64, ptr %2, i64 %30
  %61 = getelementptr inbounds nuw i8, ptr %60, i64 56
  %62 = load i64, ptr %61, align 8
  %63 = add nsw i64 %62, %59
  %64 = add nuw nsw i64 %30, 8
  %65 = add i64 %32, 8
  %66 = icmp eq i64 %65, %10
  br i1 %66, label %11, label %29
}

define dso_local i64 @__fn_arr_sum_i32(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load ptr, ptr %0, align 8
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp sgt i64 %4, 0
  br i1 %5, label %6, label %28

6:                                                ; preds = %1
  %7 = and i64 %4, 7
  %8 = icmp ult i64 %4, 8
  br i1 %8, label %13, label %9

9:                                                ; preds = %6
  %10 = and i64 %4, 9223372036854775800
  br label %30

11:                                               ; preds = %30
  %12 = icmp eq i64 %7, 0
  br i1 %12, label %28, label %13

13:                                               ; preds = %11, %6
  %14 = phi i64 [ 0, %6 ], [ %73, %11 ]
  %15 = phi i64 [ 0, %6 ], [ %72, %11 ]
  %16 = icmp ne i64 %7, 0
  tail call void @llvm.assume(i1 %16)
  br label %17

17:                                               ; preds = %17, %13
  %18 = phi i64 [ %25, %17 ], [ %14, %13 ]
  %19 = phi i64 [ %24, %17 ], [ %15, %13 ]
  %20 = phi i64 [ %26, %17 ], [ 0, %13 ]
  %21 = getelementptr inbounds nuw i32, ptr %2, i64 %18
  %22 = load i32, ptr %21, align 4
  %23 = sext i32 %22 to i64
  %24 = add nsw i64 %19, %23
  %25 = add nuw nsw i64 %18, 1
  %26 = add i64 %20, 1
  %27 = icmp eq i64 %26, %7
  br i1 %27, label %28, label %17

28:                                               ; preds = %11, %17, %1
  %29 = phi i64 [ 0, %1 ], [ %72, %11 ], [ %24, %17 ]
  ret i64 %29

30:                                               ; preds = %30, %9
  %31 = phi i64 [ 0, %9 ], [ %73, %30 ]
  %32 = phi i64 [ 0, %9 ], [ %72, %30 ]
  %33 = phi i64 [ 0, %9 ], [ %74, %30 ]
  %34 = getelementptr inbounds nuw i32, ptr %2, i64 %31
  %35 = load i32, ptr %34, align 4
  %36 = sext i32 %35 to i64
  %37 = add nsw i64 %32, %36
  %38 = getelementptr inbounds nuw i32, ptr %2, i64 %31
  %39 = getelementptr inbounds nuw i8, ptr %38, i64 4
  %40 = load i32, ptr %39, align 4
  %41 = sext i32 %40 to i64
  %42 = add nsw i64 %37, %41
  %43 = getelementptr inbounds nuw i32, ptr %2, i64 %31
  %44 = getelementptr inbounds nuw i8, ptr %43, i64 8
  %45 = load i32, ptr %44, align 4
  %46 = sext i32 %45 to i64
  %47 = add nsw i64 %42, %46
  %48 = getelementptr inbounds nuw i32, ptr %2, i64 %31
  %49 = getelementptr inbounds nuw i8, ptr %48, i64 12
  %50 = load i32, ptr %49, align 4
  %51 = sext i32 %50 to i64
  %52 = add nsw i64 %47, %51
  %53 = getelementptr inbounds nuw i32, ptr %2, i64 %31
  %54 = getelementptr inbounds nuw i8, ptr %53, i64 16
  %55 = load i32, ptr %54, align 4
  %56 = sext i32 %55 to i64
  %57 = add nsw i64 %52, %56
  %58 = getelementptr inbounds nuw i32, ptr %2, i64 %31
  %59 = getelementptr inbounds nuw i8, ptr %58, i64 20
  %60 = load i32, ptr %59, align 4
  %61 = sext i32 %60 to i64
  %62 = add nsw i64 %57, %61
  %63 = getelementptr inbounds nuw i32, ptr %2, i64 %31
  %64 = getelementptr inbounds nuw i8, ptr %63, i64 24
  %65 = load i32, ptr %64, align 4
  %66 = sext i32 %65 to i64
  %67 = add nsw i64 %62, %66
  %68 = getelementptr inbounds nuw i32, ptr %2, i64 %31
  %69 = getelementptr inbounds nuw i8, ptr %68, i64 28
  %70 = load i32, ptr %69, align 4
  %71 = sext i32 %70 to i64
  %72 = add nsw i64 %67, %71
  %73 = add nuw nsw i64 %31, 8
  %74 = add i64 %33, 8
  %75 = icmp eq i64 %74, %10
  br i1 %75, label %11, label %30
}

define dso_local i64 @__fn_arr_max_i64(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load ptr, ptr %0, align 8
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp eq i64 %4, 0
  br i1 %5, label %54, label %6

6:                                                ; preds = %1
  %7 = load i64, ptr %2, align 8
  %8 = icmp sgt i64 %4, 1
  br i1 %8, label %9, label %54

9:                                                ; preds = %6
  %10 = add nsw i64 %4, -1
  %11 = add nsw i64 %4, -2
  %12 = and i64 %10, 3
  %13 = icmp ult i64 %11, 3
  br i1 %13, label %40, label %14

14:                                               ; preds = %9
  %15 = and i64 %10, -4
  br label %16

16:                                               ; preds = %16, %14
  %17 = phi i64 [ 1, %14 ], [ %35, %16 ]
  %18 = phi i64 [ %7, %14 ], [ %34, %16 ]
  %19 = phi i64 [ 0, %14 ], [ %36, %16 ]
  %20 = getelementptr inbounds nuw i64, ptr %2, i64 %17
  %21 = load i64, ptr %20, align 8
  %22 = tail call i64 @llvm.smax.i64(i64 %21, i64 %18)
  %23 = getelementptr inbounds nuw i64, ptr %2, i64 %17
  %24 = getelementptr inbounds nuw i8, ptr %23, i64 8
  %25 = load i64, ptr %24, align 8
  %26 = tail call i64 @llvm.smax.i64(i64 %25, i64 %22)
  %27 = getelementptr inbounds nuw i64, ptr %2, i64 %17
  %28 = getelementptr inbounds nuw i8, ptr %27, i64 16
  %29 = load i64, ptr %28, align 8
  %30 = tail call i64 @llvm.smax.i64(i64 %29, i64 %26)
  %31 = getelementptr inbounds nuw i64, ptr %2, i64 %17
  %32 = getelementptr inbounds nuw i8, ptr %31, i64 24
  %33 = load i64, ptr %32, align 8
  %34 = tail call i64 @llvm.smax.i64(i64 %33, i64 %30)
  %35 = add nuw nsw i64 %17, 4
  %36 = add i64 %19, 4
  %37 = icmp eq i64 %36, %15
  br i1 %37, label %38, label %16

38:                                               ; preds = %16
  %39 = icmp eq i64 %12, 0
  br i1 %39, label %54, label %40

40:                                               ; preds = %38, %9
  %41 = phi i64 [ 1, %9 ], [ %35, %38 ]
  %42 = phi i64 [ %7, %9 ], [ %34, %38 ]
  %43 = icmp ne i64 %12, 0
  tail call void @llvm.assume(i1 %43)
  br label %44

44:                                               ; preds = %44, %40
  %45 = phi i64 [ %51, %44 ], [ %41, %40 ]
  %46 = phi i64 [ %50, %44 ], [ %42, %40 ]
  %47 = phi i64 [ %52, %44 ], [ 0, %40 ]
  %48 = getelementptr inbounds nuw i64, ptr %2, i64 %45
  %49 = load i64, ptr %48, align 8
  %50 = tail call i64 @llvm.smax.i64(i64 %49, i64 %46)
  %51 = add nuw nsw i64 %45, 1
  %52 = add i64 %47, 1
  %53 = icmp eq i64 %52, %12
  br i1 %53, label %54, label %44

54:                                               ; preds = %38, %44, %6, %1
  %55 = phi i64 [ 0, %1 ], [ %7, %6 ], [ %34, %38 ], [ %50, %44 ]
  ret i64 %55
}

define dso_local range(i64 -2147483648, 2147483648) i64 @__fn_arr_max_i32(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load ptr, ptr %0, align 8
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp eq i64 %4, 0
  br i1 %5, label %60, label %6

6:                                                ; preds = %1
  %7 = load i32, ptr %2, align 4
  %8 = sext i32 %7 to i64
  %9 = icmp sgt i64 %4, 1
  br i1 %9, label %10, label %60

10:                                               ; preds = %6
  %11 = add nsw i64 %4, -1
  %12 = add nsw i64 %4, -2
  %13 = and i64 %11, 3
  %14 = icmp ult i64 %12, 3
  br i1 %14, label %45, label %15

15:                                               ; preds = %10
  %16 = and i64 %11, -4
  br label %17

17:                                               ; preds = %17, %15
  %18 = phi i64 [ 1, %15 ], [ %40, %17 ]
  %19 = phi i64 [ %8, %15 ], [ %39, %17 ]
  %20 = phi i64 [ 0, %15 ], [ %41, %17 ]
  %21 = getelementptr inbounds nuw i32, ptr %2, i64 %18
  %22 = load i32, ptr %21, align 4
  %23 = sext i32 %22 to i64
  %24 = tail call i64 @llvm.smax.i64(i64 %19, i64 %23)
  %25 = getelementptr inbounds nuw i32, ptr %2, i64 %18
  %26 = getelementptr inbounds nuw i8, ptr %25, i64 4
  %27 = load i32, ptr %26, align 4
  %28 = sext i32 %27 to i64
  %29 = tail call i64 @llvm.smax.i64(i64 %24, i64 %28)
  %30 = getelementptr inbounds nuw i32, ptr %2, i64 %18
  %31 = getelementptr inbounds nuw i8, ptr %30, i64 8
  %32 = load i32, ptr %31, align 4
  %33 = sext i32 %32 to i64
  %34 = tail call i64 @llvm.smax.i64(i64 %29, i64 %33)
  %35 = getelementptr inbounds nuw i32, ptr %2, i64 %18
  %36 = getelementptr inbounds nuw i8, ptr %35, i64 12
  %37 = load i32, ptr %36, align 4
  %38 = sext i32 %37 to i64
  %39 = tail call i64 @llvm.smax.i64(i64 %34, i64 %38)
  %40 = add nuw nsw i64 %18, 4
  %41 = add i64 %20, 4
  %42 = icmp eq i64 %41, %16
  br i1 %42, label %43, label %17

43:                                               ; preds = %17
  %44 = icmp eq i64 %13, 0
  br i1 %44, label %60, label %45

45:                                               ; preds = %43, %10
  %46 = phi i64 [ 1, %10 ], [ %40, %43 ]
  %47 = phi i64 [ %8, %10 ], [ %39, %43 ]
  %48 = icmp ne i64 %13, 0
  tail call void @llvm.assume(i1 %48)
  br label %49

49:                                               ; preds = %49, %45
  %50 = phi i64 [ %57, %49 ], [ %46, %45 ]
  %51 = phi i64 [ %56, %49 ], [ %47, %45 ]
  %52 = phi i64 [ %58, %49 ], [ 0, %45 ]
  %53 = getelementptr inbounds nuw i32, ptr %2, i64 %50
  %54 = load i32, ptr %53, align 4
  %55 = sext i32 %54 to i64
  %56 = tail call i64 @llvm.smax.i64(i64 %51, i64 %55)
  %57 = add nuw nsw i64 %50, 1
  %58 = add i64 %52, 1
  %59 = icmp eq i64 %58, %13
  br i1 %59, label %60, label %49

60:                                               ; preds = %43, %49, %6, %1
  %61 = phi i64 [ 0, %1 ], [ %8, %6 ], [ %39, %43 ], [ %56, %49 ]
  ret i64 %61
}

define dso_local i64 @__fn_arr_min_i64(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load ptr, ptr %0, align 8
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp eq i64 %4, 0
  br i1 %5, label %54, label %6

6:                                                ; preds = %1
  %7 = load i64, ptr %2, align 8
  %8 = icmp sgt i64 %4, 1
  br i1 %8, label %9, label %54

9:                                                ; preds = %6
  %10 = add nsw i64 %4, -1
  %11 = add nsw i64 %4, -2
  %12 = and i64 %10, 3
  %13 = icmp ult i64 %11, 3
  br i1 %13, label %40, label %14

14:                                               ; preds = %9
  %15 = and i64 %10, -4
  br label %16

16:                                               ; preds = %16, %14
  %17 = phi i64 [ 1, %14 ], [ %35, %16 ]
  %18 = phi i64 [ %7, %14 ], [ %34, %16 ]
  %19 = phi i64 [ 0, %14 ], [ %36, %16 ]
  %20 = getelementptr inbounds nuw i64, ptr %2, i64 %17
  %21 = load i64, ptr %20, align 8
  %22 = tail call i64 @llvm.smin.i64(i64 %21, i64 %18)
  %23 = getelementptr inbounds nuw i64, ptr %2, i64 %17
  %24 = getelementptr inbounds nuw i8, ptr %23, i64 8
  %25 = load i64, ptr %24, align 8
  %26 = tail call i64 @llvm.smin.i64(i64 %25, i64 %22)
  %27 = getelementptr inbounds nuw i64, ptr %2, i64 %17
  %28 = getelementptr inbounds nuw i8, ptr %27, i64 16
  %29 = load i64, ptr %28, align 8
  %30 = tail call i64 @llvm.smin.i64(i64 %29, i64 %26)
  %31 = getelementptr inbounds nuw i64, ptr %2, i64 %17
  %32 = getelementptr inbounds nuw i8, ptr %31, i64 24
  %33 = load i64, ptr %32, align 8
  %34 = tail call i64 @llvm.smin.i64(i64 %33, i64 %30)
  %35 = add nuw nsw i64 %17, 4
  %36 = add i64 %19, 4
  %37 = icmp eq i64 %36, %15
  br i1 %37, label %38, label %16

38:                                               ; preds = %16
  %39 = icmp eq i64 %12, 0
  br i1 %39, label %54, label %40

40:                                               ; preds = %38, %9
  %41 = phi i64 [ 1, %9 ], [ %35, %38 ]
  %42 = phi i64 [ %7, %9 ], [ %34, %38 ]
  %43 = icmp ne i64 %12, 0
  tail call void @llvm.assume(i1 %43)
  br label %44

44:                                               ; preds = %44, %40
  %45 = phi i64 [ %51, %44 ], [ %41, %40 ]
  %46 = phi i64 [ %50, %44 ], [ %42, %40 ]
  %47 = phi i64 [ %52, %44 ], [ 0, %40 ]
  %48 = getelementptr inbounds nuw i64, ptr %2, i64 %45
  %49 = load i64, ptr %48, align 8
  %50 = tail call i64 @llvm.smin.i64(i64 %49, i64 %46)
  %51 = add nuw nsw i64 %45, 1
  %52 = add i64 %47, 1
  %53 = icmp eq i64 %52, %12
  br i1 %53, label %54, label %44

54:                                               ; preds = %38, %44, %6, %1
  %55 = phi i64 [ 0, %1 ], [ %7, %6 ], [ %34, %38 ], [ %50, %44 ]
  ret i64 %55
}

define dso_local range(i64 -2147483648, 2147483648) i64 @__fn_arr_min_i32(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load ptr, ptr %0, align 8
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp eq i64 %4, 0
  br i1 %5, label %60, label %6

6:                                                ; preds = %1
  %7 = load i32, ptr %2, align 4
  %8 = sext i32 %7 to i64
  %9 = icmp sgt i64 %4, 1
  br i1 %9, label %10, label %60

10:                                               ; preds = %6
  %11 = add nsw i64 %4, -1
  %12 = add nsw i64 %4, -2
  %13 = and i64 %11, 3
  %14 = icmp ult i64 %12, 3
  br i1 %14, label %45, label %15

15:                                               ; preds = %10
  %16 = and i64 %11, -4
  br label %17

17:                                               ; preds = %17, %15
  %18 = phi i64 [ 1, %15 ], [ %40, %17 ]
  %19 = phi i64 [ %8, %15 ], [ %39, %17 ]
  %20 = phi i64 [ 0, %15 ], [ %41, %17 ]
  %21 = getelementptr inbounds nuw i32, ptr %2, i64 %18
  %22 = load i32, ptr %21, align 4
  %23 = sext i32 %22 to i64
  %24 = tail call i64 @llvm.smin.i64(i64 %19, i64 %23)
  %25 = getelementptr inbounds nuw i32, ptr %2, i64 %18
  %26 = getelementptr inbounds nuw i8, ptr %25, i64 4
  %27 = load i32, ptr %26, align 4
  %28 = sext i32 %27 to i64
  %29 = tail call i64 @llvm.smin.i64(i64 %24, i64 %28)
  %30 = getelementptr inbounds nuw i32, ptr %2, i64 %18
  %31 = getelementptr inbounds nuw i8, ptr %30, i64 8
  %32 = load i32, ptr %31, align 4
  %33 = sext i32 %32 to i64
  %34 = tail call i64 @llvm.smin.i64(i64 %29, i64 %33)
  %35 = getelementptr inbounds nuw i32, ptr %2, i64 %18
  %36 = getelementptr inbounds nuw i8, ptr %35, i64 12
  %37 = load i32, ptr %36, align 4
  %38 = sext i32 %37 to i64
  %39 = tail call i64 @llvm.smin.i64(i64 %34, i64 %38)
  %40 = add nuw nsw i64 %18, 4
  %41 = add i64 %20, 4
  %42 = icmp eq i64 %41, %16
  br i1 %42, label %43, label %17

43:                                               ; preds = %17
  %44 = icmp eq i64 %13, 0
  br i1 %44, label %60, label %45

45:                                               ; preds = %43, %10
  %46 = phi i64 [ 1, %10 ], [ %40, %43 ]
  %47 = phi i64 [ %8, %10 ], [ %39, %43 ]
  %48 = icmp ne i64 %13, 0
  tail call void @llvm.assume(i1 %48)
  br label %49

49:                                               ; preds = %49, %45
  %50 = phi i64 [ %57, %49 ], [ %46, %45 ]
  %51 = phi i64 [ %56, %49 ], [ %47, %45 ]
  %52 = phi i64 [ %58, %49 ], [ 0, %45 ]
  %53 = getelementptr inbounds nuw i32, ptr %2, i64 %50
  %54 = load i32, ptr %53, align 4
  %55 = sext i32 %54 to i64
  %56 = tail call i64 @llvm.smin.i64(i64 %51, i64 %55)
  %57 = add nuw nsw i64 %50, 1
  %58 = add i64 %52, 1
  %59 = icmp eq i64 %58, %13
  br i1 %59, label %60, label %49

60:                                               ; preds = %43, %49, %6, %1
  %61 = phi i64 [ 0, %1 ], [ %8, %6 ], [ %39, %43 ], [ %56, %49 ]
  ret i64 %61
}

define dso_local range(i64 0, 2) i64 @__fn_arr_contains_i64(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp sgt i64 %5, 0
  br i1 %6, label %10, label %15

7:                                                ; preds = %10
  %8 = add nuw nsw i64 %11, 1
  %9 = icmp eq i64 %8, %5
  br i1 %9, label %15, label %10

10:                                               ; preds = %2, %7
  %11 = phi i64 [ %8, %7 ], [ 0, %2 ]
  %12 = getelementptr inbounds nuw i64, ptr %3, i64 %11
  %13 = load i64, ptr %12, align 8
  %14 = icmp eq i64 %13, %1
  br i1 %14, label %15, label %7

15:                                               ; preds = %7, %10, %2
  %16 = phi i64 [ 0, %2 ], [ 1, %10 ], [ 0, %7 ]
  ret i64 %16
}

define dso_local range(i64 0, 2) i64 @__fn_arr_contains_i32(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp sgt i64 %5, 0
  br i1 %6, label %10, label %16

7:                                                ; preds = %10
  %8 = add nuw nsw i64 %11, 1
  %9 = icmp eq i64 %8, %5
  br i1 %9, label %16, label %10

10:                                               ; preds = %2, %7
  %11 = phi i64 [ %8, %7 ], [ 0, %2 ]
  %12 = getelementptr inbounds nuw i32, ptr %3, i64 %11
  %13 = load i32, ptr %12, align 4
  %14 = sext i32 %13 to i64
  %15 = icmp eq i64 %1, %14
  br i1 %15, label %16, label %7

16:                                               ; preds = %7, %10, %2
  %17 = phi i64 [ 0, %2 ], [ 1, %10 ], [ 0, %7 ]
  ret i64 %17
}

define dso_local range(i64 -9223372036854775808, 9223372036854775807) i64 @__fn_arr_index_of_i64(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp sgt i64 %5, 0
  br i1 %6, label %7, label %15

7:                                                ; preds = %2, %12
  %8 = phi i64 [ %13, %12 ], [ 0, %2 ]
  %9 = getelementptr inbounds nuw i64, ptr %3, i64 %8
  %10 = load i64, ptr %9, align 8
  %11 = icmp eq i64 %10, %1
  br i1 %11, label %15, label %12

12:                                               ; preds = %7
  %13 = add nuw nsw i64 %8, 1
  %14 = icmp eq i64 %13, %5
  br i1 %14, label %15, label %7

15:                                               ; preds = %12, %7, %2
  %16 = phi i64 [ -1, %2 ], [ %8, %7 ], [ -1, %12 ]
  ret i64 %16
}

define dso_local range(i64 -9223372036854775808, 9223372036854775807) i64 @__fn_arr_index_of_i32(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp sgt i64 %5, 0
  br i1 %6, label %7, label %16

7:                                                ; preds = %2, %13
  %8 = phi i64 [ %14, %13 ], [ 0, %2 ]
  %9 = getelementptr inbounds nuw i32, ptr %3, i64 %8
  %10 = load i32, ptr %9, align 4
  %11 = sext i32 %10 to i64
  %12 = icmp eq i64 %1, %11
  br i1 %12, label %16, label %13

13:                                               ; preds = %7
  %14 = add nuw nsw i64 %8, 1
  %15 = icmp eq i64 %14, %5
  br i1 %15, label %16, label %7

16:                                               ; preds = %13, %7, %2
  %17 = phi i64 [ -1, %2 ], [ %8, %7 ], [ -1, %13 ]
  ret i64 %17
}

define dso_local i64 @__fn_arr_count_i64(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp sgt i64 %5, 0
  br i1 %6, label %7, label %30

7:                                                ; preds = %2
  %8 = and i64 %5, 3
  %9 = icmp ult i64 %5, 4
  br i1 %9, label %14, label %10

10:                                               ; preds = %7
  %11 = and i64 %5, 9223372036854775804
  br label %32

12:                                               ; preds = %32
  %13 = icmp eq i64 %8, 0
  br i1 %13, label %30, label %14

14:                                               ; preds = %12, %7
  %15 = phi i64 [ 0, %7 ], [ %59, %12 ]
  %16 = phi i64 [ 0, %7 ], [ %58, %12 ]
  %17 = icmp ne i64 %8, 0
  tail call void @llvm.assume(i1 %17)
  br label %18

18:                                               ; preds = %18, %14
  %19 = phi i64 [ %27, %18 ], [ %15, %14 ]
  %20 = phi i64 [ %26, %18 ], [ %16, %14 ]
  %21 = phi i64 [ %28, %18 ], [ 0, %14 ]
  %22 = getelementptr inbounds nuw i64, ptr %3, i64 %19
  %23 = load i64, ptr %22, align 8
  %24 = icmp eq i64 %23, %1
  %25 = zext i1 %24 to i64
  %26 = add nuw nsw i64 %20, %25
  %27 = add nuw nsw i64 %19, 1
  %28 = add i64 %21, 1
  %29 = icmp eq i64 %28, %8
  br i1 %29, label %30, label %18

30:                                               ; preds = %12, %18, %2
  %31 = phi i64 [ 0, %2 ], [ %58, %12 ], [ %26, %18 ]
  ret i64 %31

32:                                               ; preds = %32, %10
  %33 = phi i64 [ 0, %10 ], [ %59, %32 ]
  %34 = phi i64 [ 0, %10 ], [ %58, %32 ]
  %35 = phi i64 [ 0, %10 ], [ %60, %32 ]
  %36 = getelementptr inbounds nuw i64, ptr %3, i64 %33
  %37 = load i64, ptr %36, align 8
  %38 = icmp eq i64 %37, %1
  %39 = zext i1 %38 to i64
  %40 = add nuw nsw i64 %34, %39
  %41 = getelementptr inbounds nuw i64, ptr %3, i64 %33
  %42 = getelementptr inbounds nuw i8, ptr %41, i64 8
  %43 = load i64, ptr %42, align 8
  %44 = icmp eq i64 %43, %1
  %45 = zext i1 %44 to i64
  %46 = add nuw nsw i64 %40, %45
  %47 = getelementptr inbounds nuw i64, ptr %3, i64 %33
  %48 = getelementptr inbounds nuw i8, ptr %47, i64 16
  %49 = load i64, ptr %48, align 8
  %50 = icmp eq i64 %49, %1
  %51 = zext i1 %50 to i64
  %52 = add nuw nsw i64 %46, %51
  %53 = getelementptr inbounds nuw i64, ptr %3, i64 %33
  %54 = getelementptr inbounds nuw i8, ptr %53, i64 24
  %55 = load i64, ptr %54, align 8
  %56 = icmp eq i64 %55, %1
  %57 = zext i1 %56 to i64
  %58 = add nuw nsw i64 %52, %57
  %59 = add nuw nsw i64 %33, 4
  %60 = add i64 %35, 4
  %61 = icmp eq i64 %60, %11
  br i1 %61, label %12, label %32
}

define dso_local i64 @__fn_arr_count_i32(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp sgt i64 %5, 0
  br i1 %6, label %7, label %31

7:                                                ; preds = %2
  %8 = and i64 %5, 3
  %9 = icmp ult i64 %5, 4
  br i1 %9, label %14, label %10

10:                                               ; preds = %7
  %11 = and i64 %5, 9223372036854775804
  br label %33

12:                                               ; preds = %33
  %13 = icmp eq i64 %8, 0
  br i1 %13, label %31, label %14

14:                                               ; preds = %12, %7
  %15 = phi i64 [ 0, %7 ], [ %64, %12 ]
  %16 = phi i64 [ 0, %7 ], [ %63, %12 ]
  %17 = icmp ne i64 %8, 0
  tail call void @llvm.assume(i1 %17)
  br label %18

18:                                               ; preds = %18, %14
  %19 = phi i64 [ %28, %18 ], [ %15, %14 ]
  %20 = phi i64 [ %27, %18 ], [ %16, %14 ]
  %21 = phi i64 [ %29, %18 ], [ 0, %14 ]
  %22 = getelementptr inbounds nuw i32, ptr %3, i64 %19
  %23 = load i32, ptr %22, align 4
  %24 = sext i32 %23 to i64
  %25 = icmp eq i64 %1, %24
  %26 = zext i1 %25 to i64
  %27 = add nuw nsw i64 %20, %26
  %28 = add nuw nsw i64 %19, 1
  %29 = add i64 %21, 1
  %30 = icmp eq i64 %29, %8
  br i1 %30, label %31, label %18

31:                                               ; preds = %12, %18, %2
  %32 = phi i64 [ 0, %2 ], [ %63, %12 ], [ %27, %18 ]
  ret i64 %32

33:                                               ; preds = %33, %10
  %34 = phi i64 [ 0, %10 ], [ %64, %33 ]
  %35 = phi i64 [ 0, %10 ], [ %63, %33 ]
  %36 = phi i64 [ 0, %10 ], [ %65, %33 ]
  %37 = getelementptr inbounds nuw i32, ptr %3, i64 %34
  %38 = load i32, ptr %37, align 4
  %39 = sext i32 %38 to i64
  %40 = icmp eq i64 %1, %39
  %41 = zext i1 %40 to i64
  %42 = add nuw nsw i64 %35, %41
  %43 = getelementptr inbounds nuw i32, ptr %3, i64 %34
  %44 = getelementptr inbounds nuw i8, ptr %43, i64 4
  %45 = load i32, ptr %44, align 4
  %46 = sext i32 %45 to i64
  %47 = icmp eq i64 %1, %46
  %48 = zext i1 %47 to i64
  %49 = add nuw nsw i64 %42, %48
  %50 = getelementptr inbounds nuw i32, ptr %3, i64 %34
  %51 = getelementptr inbounds nuw i8, ptr %50, i64 8
  %52 = load i32, ptr %51, align 4
  %53 = sext i32 %52 to i64
  %54 = icmp eq i64 %1, %53
  %55 = zext i1 %54 to i64
  %56 = add nuw nsw i64 %49, %55
  %57 = getelementptr inbounds nuw i32, ptr %3, i64 %34
  %58 = getelementptr inbounds nuw i8, ptr %57, i64 12
  %59 = load i32, ptr %58, align 4
  %60 = sext i32 %59 to i64
  %61 = icmp eq i64 %1, %60
  %62 = zext i1 %61 to i64
  %63 = add nuw nsw i64 %56, %62
  %64 = add nuw nsw i64 %34, 4
  %65 = add i64 %36, 4
  %66 = icmp eq i64 %65, %11
  br i1 %66, label %12, label %33
}

define dso_local void @__fn_arr_reverse_i64(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load ptr, ptr %0, align 8
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp sgt i64 %4, 1
  br i1 %5, label %6, label %8

6:                                                ; preds = %1
  %7 = add nsw i64 %4, -1
  br label %9

8:                                                ; preds = %9, %1
  ret void

9:                                                ; preds = %6, %9
  %10 = phi i64 [ %17, %9 ], [ %7, %6 ]
  %11 = phi i64 [ %16, %9 ], [ 0, %6 ]
  %12 = getelementptr inbounds nuw i64, ptr %2, i64 %11
  %13 = load i64, ptr %12, align 8
  %14 = getelementptr inbounds i64, ptr %2, i64 %10
  %15 = load i64, ptr %14, align 8
  store i64 %15, ptr %12, align 8
  store i64 %13, ptr %14, align 8
  %16 = add nuw nsw i64 %11, 1
  %17 = add nsw i64 %10, -1
  %18 = icmp slt i64 %16, %17
  br i1 %18, label %9, label %8
}

define dso_local void @__fn_arr_reverse_i32(ptr noundef readonly %0) local_unnamed_addr {
  %2 = load ptr, ptr %0, align 8
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp sgt i64 %4, 1
  br i1 %5, label %6, label %8

6:                                                ; preds = %1
  %7 = add nsw i64 %4, -1
  br label %9

8:                                                ; preds = %9, %1
  ret void

9:                                                ; preds = %6, %9
  %10 = phi i64 [ %17, %9 ], [ %7, %6 ]
  %11 = phi i64 [ %16, %9 ], [ 0, %6 ]
  %12 = getelementptr inbounds nuw i32, ptr %2, i64 %11
  %13 = load i32, ptr %12, align 4
  %14 = getelementptr inbounds i32, ptr %2, i64 %10
  %15 = load i32, ptr %14, align 4
  store i32 %15, ptr %12, align 4
  store i32 %13, ptr %14, align 4
  %16 = add nuw nsw i64 %11, 1
  %17 = add nsw i64 %10, -1
  %18 = icmp slt i64 %16, %17
  br i1 %18, label %9, label %8
}

define dso_local void @__fn_arr_fill_i64(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp sgt i64 %5, 0
  br i1 %6, label %8, label %7

7:                                                ; preds = %8, %2
  ret void

8:                                                ; preds = %2, %8
  %9 = phi i64 [ %11, %8 ], [ 0, %2 ]
  %10 = getelementptr inbounds nuw i64, ptr %3, i64 %9
  store i64 %1, ptr %10, align 8
  %11 = add nuw nsw i64 %9, 1
  %12 = load i64, ptr %4, align 8
  %13 = icmp slt i64 %11, %12
  br i1 %13, label %8, label %7
}

define dso_local void @__fn_arr_fill_i32(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp sgt i64 %5, 0
  br i1 %6, label %7, label %25

7:                                                ; preds = %2
  %8 = trunc i64 %1 to i32
  %9 = and i64 %5, 7
  %10 = icmp ult i64 %5, 8
  br i1 %10, label %15, label %11

11:                                               ; preds = %7
  %12 = and i64 %5, 9223372036854775800
  br label %26

13:                                               ; preds = %26
  %14 = icmp eq i64 %9, 0
  br i1 %14, label %25, label %15

15:                                               ; preds = %13, %7
  %16 = phi i64 [ 0, %7 ], [ %44, %13 ]
  %17 = icmp ne i64 %9, 0
  tail call void @llvm.assume(i1 %17)
  br label %18

18:                                               ; preds = %18, %15
  %19 = phi i64 [ %16, %15 ], [ %22, %18 ]
  %20 = phi i64 [ 0, %15 ], [ %23, %18 ]
  %21 = getelementptr inbounds nuw i32, ptr %3, i64 %19
  store i32 %8, ptr %21, align 4
  %22 = add nuw nsw i64 %19, 1
  %23 = add i64 %20, 1
  %24 = icmp eq i64 %23, %9
  br i1 %24, label %25, label %18

25:                                               ; preds = %13, %18, %2
  ret void

26:                                               ; preds = %26, %11
  %27 = phi i64 [ 0, %11 ], [ %44, %26 ]
  %28 = phi i64 [ 0, %11 ], [ %45, %26 ]
  %29 = getelementptr inbounds nuw i32, ptr %3, i64 %27
  store i32 %8, ptr %29, align 4
  %30 = getelementptr inbounds nuw i32, ptr %3, i64 %27
  %31 = getelementptr inbounds nuw i8, ptr %30, i64 4
  store i32 %8, ptr %31, align 4
  %32 = getelementptr inbounds nuw i32, ptr %3, i64 %27
  %33 = getelementptr inbounds nuw i8, ptr %32, i64 8
  store i32 %8, ptr %33, align 4
  %34 = getelementptr inbounds nuw i32, ptr %3, i64 %27
  %35 = getelementptr inbounds nuw i8, ptr %34, i64 12
  store i32 %8, ptr %35, align 4
  %36 = getelementptr inbounds nuw i32, ptr %3, i64 %27
  %37 = getelementptr inbounds nuw i8, ptr %36, i64 16
  store i32 %8, ptr %37, align 4
  %38 = getelementptr inbounds nuw i32, ptr %3, i64 %27
  %39 = getelementptr inbounds nuw i8, ptr %38, i64 20
  store i32 %8, ptr %39, align 4
  %40 = getelementptr inbounds nuw i32, ptr %3, i64 %27
  %41 = getelementptr inbounds nuw i8, ptr %40, i64 24
  store i32 %8, ptr %41, align 4
  %42 = getelementptr inbounds nuw i32, ptr %3, i64 %27
  %43 = getelementptr inbounds nuw i8, ptr %42, i64 28
  store i32 %8, ptr %43, align 4
  %44 = add nuw nsw i64 %27, 8
  %45 = add i64 %28, 8
  %46 = icmp eq i64 %45, %12
  br i1 %46, label %13, label %26
}

define dso_local range(i64 -1, -9223372036854775808) i64 @__fn_arr_binsearch_i64(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp slt i64 %5, 1
  br i1 %6, label %25, label %7

7:                                                ; preds = %2
  %8 = add nsw i64 %5, -1
  br label %9

9:                                                ; preds = %7, %18
  %10 = phi i64 [ %23, %18 ], [ %8, %7 ]
  %11 = phi i64 [ %22, %18 ], [ 0, %7 ]
  %12 = sub nsw i64 %10, %11
  %13 = lshr i64 %12, 1
  %14 = add nuw nsw i64 %13, %11
  %15 = getelementptr inbounds nuw i64, ptr %3, i64 %14
  %16 = load i64, ptr %15, align 8
  %17 = icmp eq i64 %16, %1
  br i1 %17, label %25, label %18

18:                                               ; preds = %9
  %19 = icmp slt i64 %16, %1
  %20 = add nuw nsw i64 %14, 1
  %21 = add nsw i64 %14, -1
  %22 = select i1 %19, i64 %20, i64 %11
  %23 = select i1 %19, i64 %10, i64 %21
  %24 = icmp sgt i64 %22, %23
  br i1 %24, label %25, label %9

25:                                               ; preds = %18, %9, %2
  %26 = phi i64 [ -1, %2 ], [ %14, %9 ], [ -1, %18 ]
  ret i64 %26
}

define dso_local range(i64 -1, -9223372036854775808) i64 @__fn_arr_binsearch_i32(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp slt i64 %5, 1
  br i1 %6, label %26, label %7

7:                                                ; preds = %2
  %8 = add nsw i64 %5, -1
  br label %9

9:                                                ; preds = %7, %19
  %10 = phi i64 [ %24, %19 ], [ %8, %7 ]
  %11 = phi i64 [ %23, %19 ], [ 0, %7 ]
  %12 = sub nsw i64 %10, %11
  %13 = lshr i64 %12, 1
  %14 = add nuw nsw i64 %13, %11
  %15 = getelementptr inbounds nuw i32, ptr %3, i64 %14
  %16 = load i32, ptr %15, align 4
  %17 = sext i32 %16 to i64
  %18 = icmp eq i64 %1, %17
  br i1 %18, label %26, label %19

19:                                               ; preds = %9
  %20 = icmp sgt i64 %1, %17
  %21 = add nuw nsw i64 %14, 1
  %22 = add nsw i64 %14, -1
  %23 = select i1 %20, i64 %21, i64 %11
  %24 = select i1 %20, i64 %10, i64 %22
  %25 = icmp sgt i64 %23, %24
  br i1 %25, label %26, label %9

26:                                               ; preds = %19, %9, %2
  %27 = phi i64 [ -1, %2 ], [ %14, %9 ], [ -1, %19 ]
  ret i64 %27
}

define dso_local void @__fn_arr_unique_i64(ptr noundef %0) local_unnamed_addr {
  %2 = load ptr, ptr %0, align 8
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp slt i64 %4, 2
  br i1 %5, label %29, label %6

6:                                                ; preds = %1
  tail call void @__radix_sort_i64(ptr noundef %2, i64 noundef %4)
  %7 = load i64, ptr %3, align 8
  %8 = icmp sgt i64 %7, 1
  br i1 %8, label %11, label %9

9:                                                ; preds = %24, %6
  %10 = phi i64 [ 1, %6 ], [ %26, %24 ]
  store i64 %10, ptr %3, align 8
  br label %29

11:                                               ; preds = %6, %24
  %12 = phi i64 [ %25, %24 ], [ %7, %6 ]
  %13 = phi i64 [ %27, %24 ], [ 1, %6 ]
  %14 = phi i64 [ %26, %24 ], [ 1, %6 ]
  %15 = getelementptr inbounds nuw i64, ptr %2, i64 %13
  %16 = load i64, ptr %15, align 8
  %17 = getelementptr i64, ptr %2, i64 %14
  %18 = getelementptr i8, ptr %17, i64 -8
  %19 = load i64, ptr %18, align 8
  %20 = icmp eq i64 %16, %19
  br i1 %20, label %24, label %21

21:                                               ; preds = %11
  %22 = add nsw i64 %14, 1
  store i64 %16, ptr %17, align 8
  %23 = load i64, ptr %3, align 8
  br label %24

24:                                               ; preds = %11, %21
  %25 = phi i64 [ %23, %21 ], [ %12, %11 ]
  %26 = phi i64 [ %22, %21 ], [ %14, %11 ]
  %27 = add nuw nsw i64 %13, 1
  %28 = icmp slt i64 %27, %25
  br i1 %28, label %11, label %9

29:                                               ; preds = %1, %9
  ret void
}

define dso_local void @__fn_arr_unique_i32(ptr noundef %0) local_unnamed_addr {
  %2 = load ptr, ptr %0, align 8
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp slt i64 %4, 2
  br i1 %5, label %59, label %6

6:                                                ; preds = %1
  tail call void @__radix_sort_i32(ptr noundef %2, i64 noundef %4)
  %7 = load i64, ptr %3, align 8
  %8 = icmp sgt i64 %7, 1
  br i1 %8, label %9, label %29

9:                                                ; preds = %6
  %10 = add nsw i64 %7, -1
  %11 = and i64 %10, 1
  %12 = icmp eq i64 %7, 2
  br i1 %12, label %17, label %13

13:                                               ; preds = %9
  %14 = and i64 %10, -2
  br label %31

15:                                               ; preds = %54
  %16 = icmp eq i64 %11, 0
  br i1 %16, label %29, label %17

17:                                               ; preds = %15, %9
  %18 = phi i64 [ 1, %9 ], [ %56, %15 ]
  %19 = phi i64 [ 1, %9 ], [ %55, %15 ]
  %20 = icmp ne i64 %11, 0
  tail call void @llvm.assume(i1 %20)
  %21 = getelementptr inbounds nuw i32, ptr %2, i64 %18
  %22 = load i32, ptr %21, align 4
  %23 = getelementptr i32, ptr %2, i64 %19
  %24 = getelementptr i8, ptr %23, i64 -4
  %25 = load i32, ptr %24, align 4
  %26 = icmp eq i32 %22, %25
  br i1 %26, label %29, label %27

27:                                               ; preds = %17
  %28 = add nsw i64 %19, 1
  store i32 %22, ptr %23, align 4
  br label %29

29:                                               ; preds = %15, %27, %17, %6
  %30 = phi i64 [ 1, %6 ], [ %55, %15 ], [ %28, %27 ], [ %19, %17 ]
  store i64 %30, ptr %3, align 8
  br label %59

31:                                               ; preds = %54, %13
  %32 = phi i64 [ 1, %13 ], [ %56, %54 ]
  %33 = phi i64 [ 1, %13 ], [ %55, %54 ]
  %34 = phi i64 [ 0, %13 ], [ %57, %54 ]
  %35 = getelementptr inbounds nuw i32, ptr %2, i64 %32
  %36 = load i32, ptr %35, align 4
  %37 = getelementptr i32, ptr %2, i64 %33
  %38 = getelementptr i8, ptr %37, i64 -4
  %39 = load i32, ptr %38, align 4
  %40 = icmp eq i32 %36, %39
  br i1 %40, label %43, label %41

41:                                               ; preds = %31
  %42 = add nsw i64 %33, 1
  store i32 %36, ptr %37, align 4
  br label %43

43:                                               ; preds = %31, %41
  %44 = phi i64 [ %42, %41 ], [ %33, %31 ]
  %45 = getelementptr inbounds nuw i32, ptr %2, i64 %32
  %46 = getelementptr inbounds nuw i8, ptr %45, i64 4
  %47 = load i32, ptr %46, align 4
  %48 = getelementptr i32, ptr %2, i64 %44
  %49 = getelementptr i8, ptr %48, i64 -4
  %50 = load i32, ptr %49, align 4
  %51 = icmp eq i32 %47, %50
  br i1 %51, label %54, label %52

52:                                               ; preds = %43
  %53 = add nsw i64 %44, 1
  store i32 %47, ptr %48, align 4
  br label %54

54:                                               ; preds = %52, %43
  %55 = phi i64 [ %53, %52 ], [ %44, %43 ]
  %56 = add nuw nsw i64 %32, 2
  %57 = add i64 %34, 2
  %58 = icmp eq i64 %57, %14
  br i1 %58, label %15, label %31

59:                                               ; preds = %1, %29
  ret void
}

define dso_local void @__fn_arr_rotate_i64(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp slt i64 %4, 2
  br i1 %5, label %45, label %6

6:                                                ; preds = %2
  %7 = load ptr, ptr %0, align 8
  %8 = srem i64 %1, %4
  %9 = icmp slt i64 %8, 0
  %10 = select i1 %9, i64 %4, i64 0
  %11 = add nsw i64 %10, %8
  %12 = icmp eq i64 %11, 0
  br i1 %12, label %45, label %13

13:                                               ; preds = %6
  %14 = shl i64 %4, 3
  %15 = tail call noalias ptr @malloc(i64 noundef %14)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 8 %15, ptr align 8 %7, i64 %14, i1 false)
  %16 = and i64 %4, 1
  %17 = and i64 %4, 9223372036854775806
  br label %28

18:                                               ; preds = %28
  %19 = icmp eq i64 %16, 0
  br i1 %19, label %27, label %20

20:                                               ; preds = %18
  %21 = icmp ne i64 %16, 0
  tail call void @llvm.assume(i1 %21)
  %22 = getelementptr inbounds nuw i64, ptr %15, i64 %42
  %23 = load i64, ptr %22, align 8
  %24 = add nsw i64 %42, %11
  %25 = srem i64 %24, %4
  %26 = getelementptr inbounds i64, ptr %7, i64 %25
  store i64 %23, ptr %26, align 8
  br label %27

27:                                               ; preds = %18, %20
  tail call void @free(ptr noundef nonnull %15)
  br label %45

28:                                               ; preds = %28, %13
  %29 = phi i64 [ 0, %13 ], [ %42, %28 ]
  %30 = phi i64 [ 0, %13 ], [ %43, %28 ]
  %31 = getelementptr inbounds nuw i64, ptr %15, i64 %29
  %32 = load i64, ptr %31, align 8
  %33 = add nsw i64 %29, %11
  %34 = srem i64 %33, %4
  %35 = getelementptr inbounds i64, ptr %7, i64 %34
  store i64 %32, ptr %35, align 8
  %36 = or disjoint i64 %29, 1
  %37 = getelementptr inbounds nuw i64, ptr %15, i64 %36
  %38 = load i64, ptr %37, align 8
  %39 = add nsw i64 %36, %11
  %40 = srem i64 %39, %4
  %41 = getelementptr inbounds i64, ptr %7, i64 %40
  store i64 %38, ptr %41, align 8
  %42 = add nuw nsw i64 %29, 2
  %43 = add nuw nsw i64 %30, 2
  %44 = icmp eq i64 %43, %17
  br i1 %44, label %18, label %28

45:                                               ; preds = %27, %6, %2
  ret void
}

define dso_local void @__fn_arr_rotate_i32(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp slt i64 %4, 2
  br i1 %5, label %45, label %6

6:                                                ; preds = %2
  %7 = load ptr, ptr %0, align 8
  %8 = srem i64 %1, %4
  %9 = icmp slt i64 %8, 0
  %10 = select i1 %9, i64 %4, i64 0
  %11 = add nsw i64 %10, %8
  %12 = icmp eq i64 %11, 0
  br i1 %12, label %45, label %13

13:                                               ; preds = %6
  %14 = shl i64 %4, 2
  %15 = tail call noalias ptr @malloc(i64 noundef %14)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 4 %15, ptr align 4 %7, i64 %14, i1 false)
  %16 = and i64 %4, 1
  %17 = and i64 %4, 9223372036854775806
  br label %28

18:                                               ; preds = %28
  %19 = icmp eq i64 %16, 0
  br i1 %19, label %27, label %20

20:                                               ; preds = %18
  %21 = icmp ne i64 %16, 0
  tail call void @llvm.assume(i1 %21)
  %22 = getelementptr inbounds nuw i32, ptr %15, i64 %42
  %23 = load i32, ptr %22, align 4
  %24 = add nsw i64 %42, %11
  %25 = srem i64 %24, %4
  %26 = getelementptr inbounds i32, ptr %7, i64 %25
  store i32 %23, ptr %26, align 4
  br label %27

27:                                               ; preds = %18, %20
  tail call void @free(ptr noundef nonnull %15)
  br label %45

28:                                               ; preds = %28, %13
  %29 = phi i64 [ 0, %13 ], [ %42, %28 ]
  %30 = phi i64 [ 0, %13 ], [ %43, %28 ]
  %31 = getelementptr inbounds nuw i32, ptr %15, i64 %29
  %32 = load i32, ptr %31, align 4
  %33 = add nsw i64 %29, %11
  %34 = srem i64 %33, %4
  %35 = getelementptr inbounds i32, ptr %7, i64 %34
  store i32 %32, ptr %35, align 4
  %36 = or disjoint i64 %29, 1
  %37 = getelementptr inbounds nuw i32, ptr %15, i64 %36
  %38 = load i32, ptr %37, align 4
  %39 = add nsw i64 %36, %11
  %40 = srem i64 %39, %4
  %41 = getelementptr inbounds i32, ptr %7, i64 %40
  store i32 %38, ptr %41, align 4
  %42 = add nuw nsw i64 %29, 2
  %43 = add nuw nsw i64 %30, 2
  %44 = icmp eq i64 %43, %17
  br i1 %44, label %18, label %28

45:                                               ; preds = %27, %6, %2
  ret void
}

define dso_local void @__fn_arr_concat_i64(ptr noundef %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = getelementptr inbounds nuw i8, ptr %1, i64 8
  %6 = load i64, ptr %5, align 8
  %7 = add nsw i64 %6, %4
  %8 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %9 = load i64, ptr %8, align 8
  %10 = icmp sgt i64 %7, %9
  br i1 %10, label %13, label %11

11:                                               ; preds = %2
  %12 = load ptr, ptr %0, align 8
  br label %26

13:                                               ; preds = %2
  %14 = icmp eq i64 %9, 0
  %15 = select i1 %14, i64 8, i64 %9
  br label %16

16:                                               ; preds = %16, %13
  %17 = phi i64 [ %15, %13 ], [ %19, %16 ]
  %18 = icmp slt i64 %17, %7
  %19 = shl nsw i64 %17, 1
  br i1 %18, label %16, label %20

20:                                               ; preds = %16
  %21 = load ptr, ptr %0, align 8
  %22 = shl i64 %17, 3
  %23 = tail call ptr @realloc(ptr noundef %21, i64 noundef %22)
  store ptr %23, ptr %0, align 8
  store i64 %17, ptr %8, align 8
  %24 = load i64, ptr %3, align 8
  %25 = load i64, ptr %5, align 8
  br label %26

26:                                               ; preds = %11, %20
  %27 = phi i64 [ %6, %11 ], [ %25, %20 ]
  %28 = phi i64 [ %4, %11 ], [ %24, %20 ]
  %29 = phi ptr [ %12, %11 ], [ %23, %20 ]
  %30 = getelementptr inbounds i64, ptr %29, i64 %28
  %31 = load ptr, ptr %1, align 8
  %32 = shl i64 %27, 3
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 8 %30, ptr align 1 %31, i64 %32, i1 false)
  store i64 %7, ptr %3, align 8
  ret void
}

define dso_local void @__fn_arr_concat_i32(ptr noundef %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = getelementptr inbounds nuw i8, ptr %1, i64 8
  %6 = load i64, ptr %5, align 8
  %7 = add nsw i64 %6, %4
  %8 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %9 = load i64, ptr %8, align 8
  %10 = icmp sgt i64 %7, %9
  br i1 %10, label %13, label %11

11:                                               ; preds = %2
  %12 = load ptr, ptr %0, align 8
  br label %26

13:                                               ; preds = %2
  %14 = icmp eq i64 %9, 0
  %15 = select i1 %14, i64 8, i64 %9
  br label %16

16:                                               ; preds = %16, %13
  %17 = phi i64 [ %15, %13 ], [ %19, %16 ]
  %18 = icmp slt i64 %17, %7
  %19 = shl nsw i64 %17, 1
  br i1 %18, label %16, label %20

20:                                               ; preds = %16
  %21 = load ptr, ptr %0, align 8
  %22 = shl i64 %17, 2
  %23 = tail call ptr @realloc(ptr noundef %21, i64 noundef %22)
  store ptr %23, ptr %0, align 8
  store i64 %17, ptr %8, align 8
  %24 = load i64, ptr %3, align 8
  %25 = load i64, ptr %5, align 8
  br label %26

26:                                               ; preds = %11, %20
  %27 = phi i64 [ %6, %11 ], [ %25, %20 ]
  %28 = phi i64 [ %4, %11 ], [ %24, %20 ]
  %29 = phi ptr [ %12, %11 ], [ %23, %20 ]
  %30 = getelementptr inbounds i32, ptr %29, i64 %28
  %31 = load ptr, ptr %1, align 8
  %32 = shl i64 %27, 2
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 4 %30, ptr align 1 %31, i64 %32, i1 false)
  store i64 %7, ptr %3, align 8
  ret void
}

define dso_local noalias noundef ptr @__fn_arr_clone_i64(ptr noundef readonly %0) local_unnamed_addr {
  %2 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %3 = load i64, ptr %2, align 8
  %4 = tail call i64 @llvm.smax.i64(i64 %3, i64 1)
  %5 = shl i64 %4, 3
  %6 = tail call noalias ptr @malloc(i64 noundef %5)
  %7 = load ptr, ptr %0, align 8
  %8 = shl i64 %3, 3
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 8 %6, ptr align 1 %7, i64 %8, i1 false)
  %9 = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  store ptr %6, ptr %9, align 8
  %10 = getelementptr inbounds nuw i8, ptr %9, i64 8
  store i64 %3, ptr %10, align 8
  %11 = getelementptr inbounds nuw i8, ptr %9, i64 16
  store i64 %4, ptr %11, align 8
  %12 = getelementptr inbounds nuw i8, ptr %9, i64 24
  store i64 1, ptr %12, align 8
  ret ptr %9
}

define dso_local noalias noundef ptr @__fn_arr_clone_i32(ptr noundef readonly %0) local_unnamed_addr {
  %2 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %3 = load i64, ptr %2, align 8
  %4 = tail call i64 @llvm.smax.i64(i64 %3, i64 1)
  %5 = shl i64 %4, 2
  %6 = tail call noalias ptr @malloc(i64 noundef %5)
  %7 = load ptr, ptr %0, align 8
  %8 = shl i64 %3, 2
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 4 %6, ptr align 1 %7, i64 %8, i1 false)
  %9 = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  store ptr %6, ptr %9, align 8
  %10 = getelementptr inbounds nuw i8, ptr %9, i64 8
  store i64 %3, ptr %10, align 8
  %11 = getelementptr inbounds nuw i8, ptr %9, i64 16
  store i64 %4, ptr %11, align 8
  %12 = getelementptr inbounds nuw i8, ptr %9, i64 24
  store i64 1, ptr %12, align 8
  ret ptr %9
}



define dso_local noalias ptr @__fn_arr_join_i64(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = alloca [32 x i8], align 16
  %4 = load ptr, ptr %0, align 8
  %5 = tail call noalias dereferenceable_or_null(64) ptr @malloc(i64 noundef 64)
  %6 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %7 = load i64, ptr %6, align 8
  %8 = icmp sgt i64 %7, 0
  br i1 %8, label %9, label %23

9:                                                ; preds = %2
  %10 = load i64, ptr %4, align 8
  %11 = call i32 (ptr, i64, ptr, ...) @snprintf(ptr noundef nonnull dereferenceable(1) %3, i64 noundef 32, ptr noundef nonnull @.str.__fn, i64 noundef %10)
  %12 = sext i32 %11 to i64
  %13 = add nsw i64 %12, 1
  %14 = icmp ugt i64 %13, 64
  br i1 %14, label %15, label %18

15:                                               ; preds = %9
  %16 = shl nsw i64 %13, 1
  %17 = tail call ptr @realloc(ptr noundef %5, i64 noundef %16)
  br label %18

18:                                               ; preds = %15, %9
  %19 = phi ptr [ %17, %15 ], [ %5, %9 ]
  %20 = phi i64 [ %16, %15 ], [ 64, %9 ]
  call void @llvm.memcpy.p0.p0.i64(ptr align 1 %19, ptr nonnull align 16 %3, i64 %12, i1 false)
  %21 = load i64, ptr %6, align 8
  %22 = icmp sgt i64 %21, 1
  br i1 %22, label %27, label %23

23:                                               ; preds = %53, %18, %2
  %24 = phi ptr [ %5, %2 ], [ %19, %18 ], [ %54, %53 ]
  %25 = phi i64 [ 0, %2 ], [ %12, %18 ], [ %47, %53 ]
  %26 = getelementptr inbounds nuw i8, ptr %24, i64 %25
  store i8 0, ptr %26, align 1
  ret ptr %24

27:                                               ; preds = %18, %53
  %28 = phi i64 [ %55, %53 ], [ %20, %18 ]
  %29 = phi i64 [ %47, %53 ], [ %12, %18 ]
  %30 = phi i64 [ %57, %53 ], [ 1, %18 ]
  %31 = phi ptr [ %54, %53 ], [ %19, %18 ]
  %32 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %1)
  %33 = add i64 %32, %29
  %34 = add i64 %33, 1
  %35 = icmp ugt i64 %34, %28
  br i1 %35, label %36, label %39

36:                                               ; preds = %27
  %37 = shl i64 %34, 1
  %38 = tail call ptr @realloc(ptr noundef %31, i64 noundef %37)
  br label %39

39:                                               ; preds = %27, %36
  %40 = phi ptr [ %38, %36 ], [ %31, %27 ]
  %41 = phi i64 [ %37, %36 ], [ %28, %27 ]
  %42 = getelementptr inbounds nuw i8, ptr %40, i64 %29
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %42, ptr nonnull align 1 %1, i64 %32, i1 false)
  %43 = getelementptr inbounds nuw i64, ptr %4, i64 %30
  %44 = load i64, ptr %43, align 8
  %45 = call i32 (ptr, i64, ptr, ...) @snprintf(ptr noundef nonnull dereferenceable(1) %3, i64 noundef 32, ptr noundef nonnull @.str.__fn, i64 noundef %44)
  %46 = sext i32 %45 to i64
  %47 = add i64 %33, %46
  %48 = add i64 %47, 1
  %49 = icmp ugt i64 %48, %41
  br i1 %49, label %50, label %53

50:                                               ; preds = %39
  %51 = shl i64 %48, 1
  %52 = tail call ptr @realloc(ptr noundef %40, i64 noundef %51)
  br label %53

53:                                               ; preds = %50, %39
  %54 = phi ptr [ %52, %50 ], [ %40, %39 ]
  %55 = phi i64 [ %51, %50 ], [ %41, %39 ]
  %56 = getelementptr inbounds nuw i8, ptr %54, i64 %33
  call void @llvm.memcpy.p0.p0.i64(ptr align 1 %56, ptr nonnull align 16 %3, i64 %46, i1 false)
  %57 = add nuw nsw i64 %30, 1
  %58 = load i64, ptr %6, align 8
  %59 = icmp slt i64 %57, %58
  br i1 %59, label %27, label %23
}

define dso_local noalias noundef ptr @__fn_arr_parse_i64(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %1)
  %4 = tail call i64 @llvm.umax.i64(i64 %3, i64 1)
  %5 = tail call noalias dereferenceable_or_null(64) ptr @malloc(i64 noundef 64)
  %6 = load i8, ptr %0, align 1
  %7 = icmp eq i8 %6, 0
  br i1 %7, label %30, label %8

8:                                                ; preds = %2, %26
  %9 = phi i64 [ %21, %26 ], [ 8, %2 ]
  %10 = phi i64 [ %23, %26 ], [ 0, %2 ]
  %11 = phi ptr [ %22, %26 ], [ %5, %2 ]
  %12 = phi ptr [ %27, %26 ], [ %0, %2 ]
  %13 = tail call ptr @strstr(ptr noundef nonnull dereferenceable(1) %12, ptr noundef nonnull dereferenceable(1) %1)
  %14 = tail call i64 @strtoll(ptr noundef nonnull %12, ptr noundef null, i32 noundef 10)
  %15 = icmp eq i64 %10, %9
  br i1 %15, label %16, label %20

16:                                               ; preds = %8
  %17 = shl nsw i64 %9, 1
  %18 = shl i64 %9, 4
  %19 = tail call ptr @realloc(ptr noundef %11, i64 noundef %18)
  br label %20

20:                                               ; preds = %16, %8
  %21 = phi i64 [ %17, %16 ], [ %9, %8 ]
  %22 = phi ptr [ %19, %16 ], [ %11, %8 ]
  %23 = add nuw nsw i64 %10, 1
  %24 = getelementptr inbounds nuw i64, ptr %22, i64 %10
  store i64 %14, ptr %24, align 8
  %25 = icmp eq ptr %13, null
  br i1 %25, label %30, label %26

26:                                               ; preds = %20
  %27 = getelementptr inbounds nuw i8, ptr %13, i64 %4
  %28 = load i8, ptr %27, align 1
  %29 = icmp eq i8 %28, 0
  br i1 %29, label %30, label %8

30:                                               ; preds = %20, %26, %2
  %31 = phi ptr [ %5, %2 ], [ %22, %26 ], [ %22, %20 ]
  %32 = phi i64 [ 0, %2 ], [ %23, %26 ], [ %23, %20 ]
  %33 = phi i64 [ 8, %2 ], [ %21, %26 ], [ %21, %20 ]
  %34 = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  store ptr %31, ptr %34, align 8
  %35 = getelementptr inbounds nuw i8, ptr %34, i64 8
  store i64 %32, ptr %35, align 8
  %36 = getelementptr inbounds nuw i8, ptr %34, i64 16
  store i64 %33, ptr %36, align 8
  %37 = getelementptr inbounds nuw i8, ptr %34, i64 24
  store i64 1, ptr %37, align 8
  ret ptr %34
}

define dso_local range(i64 0, 2) i64 @__fn_strarr_contains(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp sgt i64 %5, 0
  br i1 %6, label %10, label %16

7:                                                ; preds = %10
  %8 = add nuw nsw i64 %11, 1
  %9 = icmp eq i64 %8, %5
  br i1 %9, label %16, label %10

10:                                               ; preds = %2, %7
  %11 = phi i64 [ %8, %7 ], [ 0, %2 ]
  %12 = getelementptr inbounds nuw ptr, ptr %3, i64 %11
  %13 = load ptr, ptr %12, align 8
  %14 = tail call i32 @strcmp(ptr noundef nonnull dereferenceable(1) %13, ptr noundef nonnull dereferenceable(1) %1)
  %15 = icmp eq i32 %14, 0
  br i1 %15, label %16, label %7

16:                                               ; preds = %7, %10, %2
  %17 = phi i64 [ 0, %2 ], [ 1, %10 ], [ 0, %7 ]
  ret i64 %17
}

define dso_local range(i64 -9223372036854775808, 9223372036854775807) i64 @__fn_strarr_index_of(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp sgt i64 %5, 0
  br i1 %6, label %7, label %16

7:                                                ; preds = %2, %13
  %8 = phi i64 [ %14, %13 ], [ 0, %2 ]
  %9 = getelementptr inbounds nuw ptr, ptr %3, i64 %8
  %10 = load ptr, ptr %9, align 8
  %11 = tail call i32 @strcmp(ptr noundef nonnull dereferenceable(1) %10, ptr noundef nonnull dereferenceable(1) %1)
  %12 = icmp eq i32 %11, 0
  br i1 %12, label %16, label %13

13:                                               ; preds = %7
  %14 = add nuw nsw i64 %8, 1
  %15 = icmp eq i64 %14, %5
  br i1 %15, label %16, label %7

16:                                               ; preds = %13, %7, %2
  %17 = phi i64 [ -1, %2 ], [ %8, %7 ], [ -1, %13 ]
  ret i64 %17
}
; --- feat globals ---
@.str.__fn = private unnamed_addr constant [5 x i8] c"%lld\00", align 1

; --- feat runtime batch ---
declare noalias noundef ptr @calloc(i64 noundef, i64 noundef) local_unnamed_addr

define dso_local noalias noundef ptr @__map_new() local_unnamed_addr {
  %1 = tail call noalias dereferenceable_or_null(40) ptr @malloc(i64 noundef 40)
  %2 = getelementptr inbounds nuw i8, ptr %1, i64 24
  store i64 16, ptr %2, align 8
  %3 = getelementptr inbounds nuw i8, ptr %1, i64 32
  store i64 0, ptr %3, align 8
  %4 = tail call noalias dereferenceable_or_null(128) ptr @malloc(i64 noundef 128)
  store ptr %4, ptr %1, align 8
  %5 = tail call noalias dereferenceable_or_null(128) ptr @malloc(i64 noundef 128)
  %6 = getelementptr inbounds nuw i8, ptr %1, i64 8
  store ptr %5, ptr %6, align 8
  %7 = tail call dereferenceable_or_null(16) ptr @calloc(i64 1, i64 16)
  %8 = getelementptr inbounds nuw i8, ptr %1, i64 16
  store ptr %7, ptr %8, align 8
  ret ptr %1
}

define dso_local void @__map_set(ptr noundef %0, i64 noundef %1, i64 noundef %2) local_unnamed_addr {
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %5 = load i64, ptr %4, align 8
  %6 = add nsw i64 %5, -1
  %7 = lshr i64 %1, 33
  %8 = xor i64 %7, %1
  %9 = mul i64 %8, -49064778989728563
  %10 = lshr i64 %9, 33
  %11 = xor i64 %10, %9
  %12 = mul i64 %11, -4265267296055464877
  %13 = lshr i64 %12, 33
  %14 = xor i64 %13, %12
  %15 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %16 = load ptr, ptr %15, align 8
  %17 = and i64 %6, %14
  %18 = getelementptr inbounds nuw i8, ptr %16, i64 %17
  %19 = load i8, ptr %18, align 1
  %20 = icmp eq i8 %19, 0
  br i1 %20, label %34, label %21

21:                                               ; preds = %3
  %22 = load ptr, ptr %0, align 8
  br label %23

23:                                               ; preds = %28, %21
  %24 = phi i64 [ %17, %21 ], [ %30, %28 ]
  %25 = getelementptr inbounds nuw i64, ptr %22, i64 %24
  %26 = load i64, ptr %25, align 8
  %27 = icmp eq i64 %26, %1
  br i1 %27, label %37, label %28

28:                                               ; preds = %23
  %29 = add i64 %24, 1
  %30 = and i64 %29, %6
  %31 = getelementptr inbounds nuw i8, ptr %16, i64 %30
  %32 = load i8, ptr %31, align 1
  %33 = icmp eq i8 %32, 0
  br i1 %33, label %34, label %23

34:                                               ; preds = %28, %3
  %35 = phi i64 [ %17, %3 ], [ %30, %28 ]
  %36 = xor i64 %35, -1
  br label %37

37:                                               ; preds = %23, %34
  %38 = phi i64 [ %36, %34 ], [ %24, %23 ]
  %39 = icmp sgt i64 %38, -1
  br i1 %39, label %40, label %44

40:                                               ; preds = %37
  %41 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %42 = load ptr, ptr %41, align 8
  %43 = getelementptr inbounds nuw i64, ptr %42, i64 %38
  store i64 %2, ptr %43, align 8
  br label %133

44:                                               ; preds = %37
  %45 = getelementptr inbounds nuw i8, ptr %0, i64 32
  %46 = load i64, ptr %45, align 8
  %47 = mul i64 %46, 10
  %48 = add i64 %47, 10
  %49 = mul nsw i64 %5, 7
  %50 = icmp sgt i64 %48, %49
  br i1 %50, label %51, label %121

51:                                               ; preds = %44
  %52 = shl nsw i64 %5, 1
  %53 = shl i64 %5, 4
  %54 = tail call noalias ptr @malloc(i64 noundef %53)
  %55 = tail call noalias ptr @malloc(i64 noundef %53)
  %56 = tail call noalias ptr @malloc(i64 noundef %52)
  %57 = icmp sgt i64 %5, 0
  br i1 %57, label %60, label %58

58:                                               ; preds = %51
  %59 = add nsw i64 %52, -1
  br label %97

60:                                               ; preds = %51
  tail call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(1) %56, i8 0, i64 %52, i1 false)
  %61 = add nsw i64 %52, -1
  %62 = getelementptr inbounds nuw i8, ptr %0, i64 8
  br label %63

63:                                               ; preds = %94, %60
  %64 = phi i64 [ 0, %60 ], [ %95, %94 ]
  %65 = getelementptr inbounds nuw i8, ptr %16, i64 %64
  %66 = load i8, ptr %65, align 1
  %67 = icmp eq i8 %66, 0
  br i1 %67, label %94, label %68

68:                                               ; preds = %63
  %69 = load ptr, ptr %0, align 8
  %70 = getelementptr inbounds nuw i64, ptr %69, i64 %64
  %71 = load i64, ptr %70, align 8
  %72 = lshr i64 %71, 33
  %73 = xor i64 %72, %71
  %74 = mul i64 %73, -49064778989728563
  %75 = lshr i64 %74, 33
  %76 = xor i64 %75, %74
  %77 = mul i64 %76, -4265267296055464877
  %78 = lshr i64 %77, 33
  %79 = xor i64 %78, %77
  br label %80

80:                                               ; preds = %80, %68
  %81 = phi i64 [ %79, %68 ], [ %86, %80 ]
  %82 = and i64 %81, %61
  %83 = getelementptr inbounds nuw i8, ptr %56, i64 %82
  %84 = load i8, ptr %83, align 1
  %85 = icmp eq i8 %84, 0
  %86 = add i64 %82, 1
  br i1 %85, label %87, label %80

87:                                               ; preds = %80
  %88 = getelementptr inbounds nuw i8, ptr %56, i64 %82
  store i8 1, ptr %88, align 1
  %89 = getelementptr inbounds nuw i64, ptr %54, i64 %82
  store i64 %71, ptr %89, align 8
  %90 = load ptr, ptr %62, align 8
  %91 = getelementptr inbounds nuw i64, ptr %90, i64 %64
  %92 = load i64, ptr %91, align 8
  %93 = getelementptr inbounds nuw i64, ptr %55, i64 %82
  store i64 %92, ptr %93, align 8
  br label %94

94:                                               ; preds = %87, %63
  %95 = add nuw nsw i64 %64, 1
  %96 = icmp eq i64 %95, %5
  br i1 %96, label %97, label %63

97:                                               ; preds = %94, %58
  %98 = phi i64 [ %59, %58 ], [ %61, %94 ]
  %99 = load ptr, ptr %0, align 8
  tail call void @free(ptr noundef %99)
  %100 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %101 = load ptr, ptr %100, align 8
  tail call void @free(ptr noundef %101)
  %102 = load ptr, ptr %15, align 8
  tail call void @free(ptr noundef %102)
  store ptr %54, ptr %0, align 8
  store ptr %55, ptr %100, align 8
  store ptr %56, ptr %15, align 8
  store i64 %52, ptr %4, align 8
  %103 = and i64 %98, %14
  %104 = getelementptr inbounds nuw i8, ptr %56, i64 %103
  %105 = load i8, ptr %104, align 1
  %106 = icmp eq i8 %105, 0
  br i1 %106, label %118, label %107

107:                                              ; preds = %97, %112
  %108 = phi i64 [ %114, %112 ], [ %103, %97 ]
  %109 = getelementptr inbounds nuw i64, ptr %54, i64 %108
  %110 = load i64, ptr %109, align 8
  %111 = icmp eq i64 %110, %1
  br i1 %111, label %121, label %112

112:                                              ; preds = %107
  %113 = add i64 %108, 1
  %114 = and i64 %113, %98
  %115 = getelementptr inbounds nuw i8, ptr %56, i64 %114
  %116 = load i8, ptr %115, align 1
  %117 = icmp eq i8 %116, 0
  br i1 %117, label %118, label %107

118:                                              ; preds = %112, %97
  %119 = phi i64 [ %103, %97 ], [ %114, %112 ]
  %120 = xor i64 %119, -1
  br label %121

121:                                              ; preds = %107, %118, %44
  %122 = phi ptr [ %16, %44 ], [ %56, %118 ], [ %56, %107 ]
  %123 = phi i64 [ %38, %44 ], [ %120, %118 ], [ %108, %107 ]
  %124 = xor i64 %123, -1
  %125 = getelementptr inbounds i8, ptr %122, i64 %124
  store i8 1, ptr %125, align 1
  %126 = load ptr, ptr %0, align 8
  %127 = getelementptr inbounds i64, ptr %126, i64 %124
  store i64 %1, ptr %127, align 8
  %128 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %129 = load ptr, ptr %128, align 8
  %130 = getelementptr inbounds i64, ptr %129, i64 %124
  store i64 %2, ptr %130, align 8
  %131 = load i64, ptr %45, align 8
  %132 = add nsw i64 %131, 1
  store i64 %132, ptr %45, align 8
  br label %133

133:                                              ; preds = %121, %40
  ret void
}

define dso_local i64 @__map_get(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %4 = load i64, ptr %3, align 8
  %5 = add nsw i64 %4, -1
  %6 = lshr i64 %1, 33
  %7 = xor i64 %6, %1
  %8 = mul i64 %7, -49064778989728563
  %9 = lshr i64 %8, 33
  %10 = xor i64 %9, %8
  %11 = mul i64 %10, -4265267296055464877
  %12 = lshr i64 %11, 33
  %13 = xor i64 %12, %11
  %14 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %15 = load ptr, ptr %14, align 8
  %16 = and i64 %5, %13
  %17 = getelementptr inbounds nuw i8, ptr %15, i64 %16
  %18 = load i8, ptr %17, align 1
  %19 = icmp eq i8 %18, 0
  br i1 %19, label %33, label %20

20:                                               ; preds = %2
  %21 = load ptr, ptr %0, align 8
  br label %22

22:                                               ; preds = %27, %20
  %23 = phi i64 [ %16, %20 ], [ %29, %27 ]
  %24 = getelementptr inbounds nuw i64, ptr %21, i64 %23
  %25 = load i64, ptr %24, align 8
  %26 = icmp eq i64 %25, %1
  br i1 %26, label %36, label %27

27:                                               ; preds = %22
  %28 = add i64 %23, 1
  %29 = and i64 %28, %5
  %30 = getelementptr inbounds nuw i8, ptr %15, i64 %29
  %31 = load i8, ptr %30, align 1
  %32 = icmp eq i8 %31, 0
  br i1 %32, label %33, label %22

33:                                               ; preds = %27, %2
  %34 = phi i64 [ %16, %2 ], [ %29, %27 ]
  %35 = xor i64 %34, -1
  br label %36

36:                                               ; preds = %22, %33
  %37 = phi i64 [ %35, %33 ], [ %23, %22 ]
  %38 = icmp slt i64 %37, 0
  br i1 %38, label %44, label %39

39:                                               ; preds = %36
  %40 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %41 = load ptr, ptr %40, align 8
  %42 = getelementptr inbounds nuw i64, ptr %41, i64 %37
  %43 = load i64, ptr %42, align 8
  br label %44

44:                                               ; preds = %36, %39
  %45 = phi i64 [ %43, %39 ], [ 0, %36 ]
  ret i64 %45
}

define dso_local zeroext i1 @__map_has(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %4 = load i64, ptr %3, align 8
  %5 = add nsw i64 %4, -1
  %6 = lshr i64 %1, 33
  %7 = xor i64 %6, %1
  %8 = mul i64 %7, -49064778989728563
  %9 = lshr i64 %8, 33
  %10 = xor i64 %9, %8
  %11 = mul i64 %10, -4265267296055464877
  %12 = lshr i64 %11, 33
  %13 = xor i64 %12, %11
  %14 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %15 = load ptr, ptr %14, align 8
  %16 = and i64 %5, %13
  %17 = getelementptr inbounds nuw i8, ptr %15, i64 %16
  %18 = load i8, ptr %17, align 1
  %19 = icmp eq i8 %18, 0
  br i1 %19, label %33, label %20

20:                                               ; preds = %2
  %21 = load ptr, ptr %0, align 8
  br label %22

22:                                               ; preds = %27, %20
  %23 = phi i64 [ %16, %20 ], [ %29, %27 ]
  %24 = getelementptr inbounds nuw i64, ptr %21, i64 %23
  %25 = load i64, ptr %24, align 8
  %26 = icmp eq i64 %25, %1
  br i1 %26, label %36, label %27

27:                                               ; preds = %22
  %28 = add i64 %23, 1
  %29 = and i64 %28, %5
  %30 = getelementptr inbounds nuw i8, ptr %15, i64 %29
  %31 = load i8, ptr %30, align 1
  %32 = icmp eq i8 %31, 0
  br i1 %32, label %33, label %22

33:                                               ; preds = %27, %2
  %34 = phi i64 [ %16, %2 ], [ %29, %27 ]
  %35 = xor i64 %34, -1
  br label %36

36:                                               ; preds = %22, %33
  %37 = phi i64 [ %35, %33 ], [ %23, %22 ]
  %38 = icmp sgt i64 %37, -1
  ret i1 %38
}

define dso_local void @__pq_push(ptr noundef %0, i64 noundef %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %6 = load i64, ptr %5, align 8
  %7 = icmp slt i64 %4, %6
  %8 = load ptr, ptr %0, align 8
  br i1 %7, label %16, label %9

9:                                                ; preds = %2
  %10 = icmp sgt i64 %6, 0
  %11 = shl nuw nsw i64 %6, 1
  %12 = select i1 %10, i64 %11, i64 16
  %13 = shl i64 %12, 3
  %14 = tail call ptr @realloc(ptr noundef %8, i64 noundef %13)
  store ptr %14, ptr %0, align 8
  store i64 %12, ptr %5, align 8
  %15 = load i64, ptr %3, align 8
  br label %16

16:                                               ; preds = %9, %2
  %17 = phi ptr [ %14, %9 ], [ %8, %2 ]
  %18 = phi i64 [ %15, %9 ], [ %4, %2 ]
  %19 = add nsw i64 %18, 1
  store i64 %19, ptr %3, align 8
  %20 = getelementptr inbounds i64, ptr %17, i64 %18
  store i64 %1, ptr %20, align 8
  %21 = icmp sgt i64 %18, 0
  br i1 %21, label %22, label %33

22:                                               ; preds = %16, %31
  %23 = phi i64 [ %25, %31 ], [ %18, %16 ]
  %24 = add nsw i64 %23, -1
  %25 = lshr i64 %24, 1
  %26 = getelementptr inbounds nuw i64, ptr %17, i64 %25
  %27 = load i64, ptr %26, align 8
  %28 = getelementptr inbounds nuw i64, ptr %17, i64 %23
  %29 = load i64, ptr %28, align 8
  %30 = icmp sgt i64 %27, %29
  br i1 %30, label %31, label %33

31:                                               ; preds = %22
  store i64 %29, ptr %26, align 8
  store i64 %27, ptr %28, align 8
  %32 = icmp eq i64 %25, 0
  br i1 %32, label %33, label %22

33:                                               ; preds = %31, %22, %16
  ret void
}

define dso_local i64 @__pq_pop(ptr noundef %0) local_unnamed_addr {
  %2 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %3 = load i64, ptr %2, align 8
  %4 = icmp slt i64 %3, 1
  br i1 %4, label %45, label %5

5:                                                ; preds = %1
  %6 = load ptr, ptr %0, align 8
  %7 = load i64, ptr %6, align 8
  %8 = add nsw i64 %3, -1
  store i64 %8, ptr %2, align 8
  %9 = icmp eq i64 %3, 1
  br i1 %9, label %45, label %10

10:                                               ; preds = %5
  %11 = getelementptr inbounds nuw i64, ptr %6, i64 %8
  %12 = load i64, ptr %11, align 8
  store i64 %12, ptr %6, align 8
  br label %13

13:                                               ; preds = %40, %10
  %14 = phi i64 [ 0, %10 ], [ %38, %40 ]
  %15 = shl nsw i64 %14, 1
  %16 = or disjoint i64 %15, 1
  %17 = add nsw i64 %15, 2
  %18 = load i64, ptr %2, align 8
  %19 = icmp slt i64 %16, %18
  br i1 %19, label %20, label %27

20:                                               ; preds = %13
  %21 = getelementptr inbounds i64, ptr %6, i64 %16
  %22 = load i64, ptr %21, align 8
  %23 = getelementptr inbounds i64, ptr %6, i64 %14
  %24 = load i64, ptr %23, align 8
  %25 = icmp slt i64 %22, %24
  %26 = select i1 %25, i64 %16, i64 %14
  br label %27

27:                                               ; preds = %20, %13
  %28 = phi i64 [ %14, %13 ], [ %26, %20 ]
  %29 = icmp slt i64 %17, %18
  br i1 %29, label %30, label %37

30:                                               ; preds = %27
  %31 = getelementptr inbounds i64, ptr %6, i64 %17
  %32 = load i64, ptr %31, align 8
  %33 = getelementptr inbounds i64, ptr %6, i64 %28
  %34 = load i64, ptr %33, align 8
  %35 = icmp slt i64 %32, %34
  %36 = select i1 %35, i64 %17, i64 %28
  br label %37

37:                                               ; preds = %30, %27
  %38 = phi i64 [ %28, %27 ], [ %36, %30 ]
  %39 = icmp eq i64 %38, %14
  br i1 %39, label %45, label %40

40:                                               ; preds = %37
  %41 = getelementptr inbounds i64, ptr %6, i64 %38
  %42 = load i64, ptr %41, align 8
  %43 = getelementptr inbounds i64, ptr %6, i64 %14
  %44 = load i64, ptr %43, align 8
  store i64 %44, ptr %41, align 8
  store i64 %42, ptr %43, align 8
  br label %13

45:                                               ; preds = %37, %5, %1
  %46 = phi i64 [ 0, %1 ], [ %7, %5 ], [ %7, %37 ]
  ret i64 %46
}

; --- feat runtime fix batch (capitalize/basename/dirname/arr_slice) ---

define dso_local noalias noundef ptr @__fn_str_capitalize(ptr noundef readonly %0) local_unnamed_addr {
  %2 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %3 = add i64 %2, 1
  %4 = tail call noalias noundef ptr @malloc(i64 noundef %3)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %4, ptr nonnull readonly align 1 %0, i64 %2, i1 false)
  %5 = getelementptr inbounds nuw i8, ptr %4, i64 %2
  store i8 0, ptr %5, align 1
  %6 = icmp eq i64 %2, 0
  br i1 %6, label %75, label %7

7:                                                ; preds = %1
  %8 = tail call ptr @__ctype_toupper_loc()
  %9 = load ptr, ptr %8, align 8
  %10 = load i8, ptr %4, align 1
  %11 = zext i8 %10 to i64
  %12 = getelementptr inbounds nuw i32, ptr %9, i64 %11
  %13 = load i32, ptr %12, align 4
  %14 = trunc i32 %13 to i8
  store i8 %14, ptr %4, align 1
  %15 = icmp eq i64 %2, 1
  br i1 %15, label %75, label %16

16:                                               ; preds = %7
  %17 = tail call ptr @__ctype_tolower_loc()
  %18 = load ptr, ptr %17, align 8
  %19 = add i64 %2, -1
  %20 = add i64 %2, -2
  %21 = and i64 %19, 3
  %22 = icmp ult i64 %20, 3
  br i1 %22, label %60, label %23

23:                                               ; preds = %16
  %24 = and i64 %19, -4
  br label %25

25:                                               ; preds = %25, %23
  %26 = phi i64 [ 1, %23 ], [ %55, %25 ]
  %27 = phi i64 [ 0, %23 ], [ %56, %25 ]
  %28 = getelementptr inbounds nuw i8, ptr %4, i64 %26
  %29 = load i8, ptr %28, align 1
  %30 = zext i8 %29 to i64
  %31 = getelementptr inbounds nuw i32, ptr %18, i64 %30
  %32 = load i32, ptr %31, align 4
  %33 = trunc i32 %32 to i8
  store i8 %33, ptr %28, align 1
  %34 = getelementptr inbounds nuw i8, ptr %4, i64 %26
  %35 = getelementptr inbounds nuw i8, ptr %34, i64 1
  %36 = load i8, ptr %35, align 1
  %37 = zext i8 %36 to i64
  %38 = getelementptr inbounds nuw i32, ptr %18, i64 %37
  %39 = load i32, ptr %38, align 4
  %40 = trunc i32 %39 to i8
  store i8 %40, ptr %35, align 1
  %41 = getelementptr inbounds nuw i8, ptr %4, i64 %26
  %42 = getelementptr inbounds nuw i8, ptr %41, i64 2
  %43 = load i8, ptr %42, align 1
  %44 = zext i8 %43 to i64
  %45 = getelementptr inbounds nuw i32, ptr %18, i64 %44
  %46 = load i32, ptr %45, align 4
  %47 = trunc i32 %46 to i8
  store i8 %47, ptr %42, align 1
  %48 = getelementptr inbounds nuw i8, ptr %4, i64 %26
  %49 = getelementptr inbounds nuw i8, ptr %48, i64 3
  %50 = load i8, ptr %49, align 1
  %51 = zext i8 %50 to i64
  %52 = getelementptr inbounds nuw i32, ptr %18, i64 %51
  %53 = load i32, ptr %52, align 4
  %54 = trunc i32 %53 to i8
  store i8 %54, ptr %49, align 1
  %55 = add nuw i64 %26, 4
  %56 = add i64 %27, 4
  %57 = icmp eq i64 %56, %24
  br i1 %57, label %58, label %25

58:                                               ; preds = %25
  %59 = icmp eq i64 %21, 0
  br i1 %59, label %75, label %60

60:                                               ; preds = %58, %16
  %61 = phi i64 [ 1, %16 ], [ %55, %58 ]
  %62 = icmp ne i64 %21, 0
  tail call void @llvm.assume(i1 %62)
  br label %63

63:                                               ; preds = %63, %60
  %64 = phi i64 [ %61, %60 ], [ %72, %63 ]
  %65 = phi i64 [ 0, %60 ], [ %73, %63 ]
  %66 = getelementptr inbounds nuw i8, ptr %4, i64 %64
  %67 = load i8, ptr %66, align 1
  %68 = zext i8 %67 to i64
  %69 = getelementptr inbounds nuw i32, ptr %18, i64 %68
  %70 = load i32, ptr %69, align 4
  %71 = trunc i32 %70 to i8
  store i8 %71, ptr %66, align 1
  %72 = add nuw i64 %64, 1
  %73 = add i64 %65, 1
  %74 = icmp eq i64 %73, %21
  br i1 %74, label %75, label %63

75:                                               ; preds = %58, %63, %7, %1
  ret ptr %4
}

define dso_local noalias noundef ptr @__fn_basename(ptr noundef readonly %0) local_unnamed_addr {
  %2 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %3 = icmp eq i64 %2, 0
  br i1 %3, label %13, label %4

4:                                                ; preds = %1, %10
  %5 = phi i64 [ %11, %10 ], [ %2, %1 ]
  %6 = getelementptr i8, ptr %0, i64 %5
  %7 = getelementptr i8, ptr %6, i64 -1
  %8 = load i8, ptr %7, align 1
  %9 = icmp eq i8 %8, 47
  br i1 %9, label %10, label %16

10:                                               ; preds = %4
  %11 = add i64 %5, -1
  %12 = icmp eq i64 %11, 0
  br i1 %12, label %13, label %4

13:                                               ; preds = %10, %1
  %14 = tail call noalias noundef dereferenceable_or_null(2) ptr @malloc(i64 noundef 2)
  store i8 47, ptr %14, align 1
  %15 = getelementptr inbounds nuw i8, ptr %14, i64 1
  store i8 0, ptr %15, align 1
  br label %32

16:                                               ; preds = %4, %22
  %17 = phi i64 [ %23, %22 ], [ %5, %4 ]
  %18 = getelementptr i8, ptr %0, i64 %17
  %19 = getelementptr i8, ptr %18, i64 -1
  %20 = load i8, ptr %19, align 1
  %21 = icmp eq i8 %20, 47
  br i1 %21, label %25, label %22

22:                                               ; preds = %16
  %23 = add i64 %17, -1
  %24 = icmp eq i64 %23, 0
  br i1 %24, label %25, label %16

25:                                               ; preds = %22, %16
  %26 = phi i64 [ 0, %22 ], [ %17, %16 ]
  %27 = getelementptr inbounds nuw i8, ptr %0, i64 %26
  %28 = sub i64 %5, %26
  %29 = add i64 %28, 1
  %30 = tail call noalias noundef ptr @malloc(i64 noundef %29)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %30, ptr nonnull readonly align 1 %27, i64 %28, i1 false)
  %31 = getelementptr inbounds nuw i8, ptr %30, i64 %28
  store i8 0, ptr %31, align 1
  br label %32

32:                                               ; preds = %25, %13
  %33 = phi ptr [ %14, %13 ], [ %30, %25 ]
  ret ptr %33
}

define dso_local noalias noundef ptr @__fn_dirname(ptr noundef readonly %0) local_unnamed_addr {
  %2 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %0)
  %3 = icmp eq i64 %2, 0
  br i1 %3, label %13, label %4

4:                                                ; preds = %1, %10
  %5 = phi i64 [ %11, %10 ], [ %2, %1 ]
  %6 = getelementptr i8, ptr %0, i64 %5
  %7 = getelementptr i8, ptr %6, i64 -1
  %8 = load i8, ptr %7, align 1
  %9 = icmp eq i8 %8, 47
  br i1 %9, label %10, label %16

10:                                               ; preds = %4
  %11 = add i64 %5, -1
  %12 = icmp eq i64 %11, 0
  br i1 %12, label %13, label %4

13:                                               ; preds = %10, %1
  %14 = tail call noalias noundef dereferenceable_or_null(2) ptr @malloc(i64 noundef 2)
  store i8 47, ptr %14, align 1
  %15 = getelementptr inbounds nuw i8, ptr %14, i64 1
  store i8 0, ptr %15, align 1
  br label %40

16:                                               ; preds = %4, %22
  %17 = phi i64 [ %23, %22 ], [ %5, %4 ]
  %18 = getelementptr i8, ptr %0, i64 %17
  %19 = getelementptr i8, ptr %18, i64 -1
  %20 = load i8, ptr %19, align 1
  %21 = icmp eq i8 %20, 47
  br i1 %21, label %28, label %22

22:                                               ; preds = %16
  %23 = add i64 %17, -1
  %24 = icmp eq i64 %23, 0
  br i1 %24, label %25, label %16

25:                                               ; preds = %22
  %26 = tail call noalias noundef dereferenceable_or_null(2) ptr @malloc(i64 noundef 2)
  store i8 46, ptr %26, align 1
  %27 = getelementptr inbounds nuw i8, ptr %26, i64 1
  store i8 0, ptr %27, align 1
  br label %40

28:                                               ; preds = %16, %32
  %29 = phi i64 [ %30, %32 ], [ %17, %16 ]
  %30 = add i64 %29, -1
  %31 = icmp ugt i64 %30, 1
  br i1 %31, label %32, label %37

32:                                               ; preds = %28
  %33 = getelementptr i8, ptr %0, i64 %29
  %34 = getelementptr i8, ptr %33, i64 -2
  %35 = load i8, ptr %34, align 1
  %36 = icmp eq i8 %35, 47
  br i1 %36, label %28, label %37

37:                                               ; preds = %28, %32
  %38 = tail call noalias noundef ptr @malloc(i64 noundef %29)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %38, ptr nonnull readonly align 1 %0, i64 %30, i1 false)
  %39 = getelementptr inbounds nuw i8, ptr %38, i64 %30
  store i8 0, ptr %39, align 1
  br label %40

40:                                               ; preds = %25, %37, %13
  %41 = phi ptr [ %14, %13 ], [ %26, %25 ], [ %38, %37 ]
  ret ptr %41
}

define dso_local noalias noundef ptr @__fn_arr_slice_i64(ptr noundef readonly %0, i64 noundef %1, i64 noundef %2) local_unnamed_addr {
  %4 = tail call i64 @llvm.smax.i64(i64 %1, i64 0)
  %5 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %6 = load i64, ptr %5, align 8
  %7 = tail call i64 @llvm.smin.i64(i64 %4, i64 %6)
  %8 = tail call i64 @llvm.smin.i64(i64 %2, i64 %6)
  %9 = tail call i64 @llvm.smax.i64(i64 %8, i64 %7)
  %10 = sub nsw i64 %9, %7
  %11 = tail call i64 @llvm.smax.i64(i64 %10, i64 1)
  %12 = shl i64 %11, 3
  %13 = tail call noalias ptr @malloc(i64 noundef %12)
  %14 = load ptr, ptr %0, align 8
  %15 = getelementptr inbounds i64, ptr %14, i64 %7
  %16 = shl i64 %10, 3
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 8 %13, ptr align 8 %15, i64 %16, i1 false)
  %17 = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  store ptr %13, ptr %17, align 8
  %18 = getelementptr inbounds nuw i8, ptr %17, i64 8
  store i64 %10, ptr %18, align 8
  %19 = getelementptr inbounds nuw i8, ptr %17, i64 16
  store i64 %11, ptr %19, align 8
  %20 = getelementptr inbounds nuw i8, ptr %17, i64 24
  store i64 1, ptr %20, align 8
  ret ptr %17
}

define dso_local noalias noundef ptr @__fn_arr_slice_i32(ptr noundef readonly %0, i64 noundef %1, i64 noundef %2) local_unnamed_addr {
  %4 = tail call i64 @llvm.smax.i64(i64 %1, i64 0)
  %5 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %6 = load i64, ptr %5, align 8
  %7 = tail call i64 @llvm.smin.i64(i64 %4, i64 %6)
  %8 = tail call i64 @llvm.smin.i64(i64 %2, i64 %6)
  %9 = tail call i64 @llvm.smax.i64(i64 %8, i64 %7)
  %10 = sub nsw i64 %9, %7
  %11 = tail call i64 @llvm.smax.i64(i64 %10, i64 1)
  %12 = shl i64 %11, 2
  %13 = tail call noalias ptr @malloc(i64 noundef %12)
  %14 = load ptr, ptr %0, align 8
  %15 = getelementptr inbounds i32, ptr %14, i64 %7
  %16 = shl i64 %10, 2
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 4 %13, ptr align 4 %15, i64 %16, i1 false)
  %17 = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  store ptr %13, ptr %17, align 8
  %18 = getelementptr inbounds nuw i8, ptr %17, i64 8
  store i64 %10, ptr %18, align 8
  %19 = getelementptr inbounds nuw i8, ptr %17, i64 16
  store i64 %11, ptr %19, align 8
  %20 = getelementptr inbounds nuw i8, ptr %17, i64 24
  store i64 1, ptr %20, align 8
  ret ptr %17
}

; --- arr_join_i32 ---
@.str.__fn32 = private unnamed_addr constant [5 x i8] c"%lld\00", align 1
@.str.1.__fn32 = private unnamed_addr constant [3 x i8] c"%d\00", align 1

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(ptr)

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(ptr)

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(readwrite, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(readwrite, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(write, argmem: readwrite, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(write, argmem: readwrite, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nounwind uwtable


; Function Attrs: nounwind uwtable


; Function Attrs: nounwind memory(readwrite, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: mustprogress nofree nounwind willreturn allockind("alloc,uninitialized") allocsize(0) memory(inaccessiblemem: readwrite)

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: readwrite)

; Function Attrs: mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite)

; Function Attrs: nounwind memory(readwrite, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nounwind memory(readwrite, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: mustprogress nounwind willreturn allockind("realloc") allocsize(1) memory(argmem: readwrite, inaccessiblemem: readwrite)

; Function Attrs: nounwind memory(readwrite, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: mustprogress nofree nounwind willreturn memory(readwrite, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: mustprogress nofree nounwind willreturn memory(readwrite, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: mustprogress nofree nounwind willreturn memory(readwrite, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: mustprogress nofree nounwind willreturn memory(readwrite, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nounwind uwtable

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: read)

; Function Attrs: nofree nounwind

; Function Attrs: nounwind uwtable

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: read)

; Function Attrs: mustprogress nocallback nofree nounwind willreturn

; Function Attrs: nofree norecurse nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: read)

; Function Attrs: nofree norecurse nounwind memory(read, inaccessiblemem: none, target_mem0: none, target_mem1: none) uwtable

; Function Attrs: nounwind uwtable
define dso_local noalias ptr @__fn_arr_join_i32(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = alloca [32 x i8], align 16
  %4 = load ptr, ptr %0, align 8
  %5 = tail call noalias dereferenceable_or_null(64) ptr @malloc(i64 noundef 64)
  %6 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %7 = load i64, ptr %6, align 8
  %8 = icmp sgt i64 %7, 0
  br i1 %8, label %13, label %9

9:                                                ; preds = %45, %2
  %10 = phi ptr [ %5, %2 ], [ %46, %45 ]
  %11 = phi i64 [ 0, %2 ], [ %39, %45 ]
  %12 = getelementptr inbounds nuw i8, ptr %10, i64 %11
  store i8 0, ptr %12, align 1
  ret ptr %10

13:                                               ; preds = %2, %45
  %14 = phi i64 [ %47, %45 ], [ 64, %2 ]
  %15 = phi i64 [ %39, %45 ], [ 0, %2 ]
  %16 = phi i64 [ %49, %45 ], [ 0, %2 ]
  %17 = phi ptr [ %46, %45 ], [ %5, %2 ]
  %18 = icmp eq i64 %16, 0
  br i1 %18, label %31, label %19

19:                                               ; preds = %13
  %20 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %1)
  %21 = add i64 %20, %15
  %22 = add i64 %21, 1
  %23 = icmp ugt i64 %22, %14
  br i1 %23, label %24, label %27

24:                                               ; preds = %19
  %25 = shl i64 %22, 1
  %26 = tail call ptr @realloc(ptr noundef %17, i64 noundef %25)
  br label %27

27:                                               ; preds = %24, %19
  %28 = phi ptr [ %26, %24 ], [ %17, %19 ]
  %29 = phi i64 [ %25, %24 ], [ %14, %19 ]
  %30 = getelementptr inbounds nuw i8, ptr %28, i64 %15
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %30, ptr nonnull align 1 %1, i64 %20, i1 false)
  br label %31

31:                                               ; preds = %27, %13
  %32 = phi ptr [ %28, %27 ], [ %17, %13 ]
  %33 = phi i64 [ %21, %27 ], [ %15, %13 ]
  %34 = phi i64 [ %29, %27 ], [ %14, %13 ]
  %35 = getelementptr inbounds nuw i32, ptr %4, i64 %16
  %36 = load i32, ptr %35, align 4
  %37 = call i32 (ptr, i64, ptr, ...) @snprintf(ptr noundef nonnull dereferenceable(1) %3, i64 noundef 32, ptr noundef nonnull @.str.1.__fn32, i32 noundef %36)
  %38 = sext i32 %37 to i64
  %39 = add i64 %33, %38
  %40 = add i64 %39, 1
  %41 = icmp ugt i64 %40, %34
  br i1 %41, label %42, label %45

42:                                               ; preds = %31
  %43 = shl i64 %40, 1
  %44 = tail call ptr @realloc(ptr noundef %32, i64 noundef %43)
  br label %45

45:                                               ; preds = %42, %31
  %46 = phi ptr [ %44, %42 ], [ %32, %31 ]
  %47 = phi i64 [ %43, %42 ], [ %34, %31 ]
  %48 = getelementptr inbounds nuw i8, ptr %46, i64 %33
  call void @llvm.memcpy.p0.p0.i64(ptr align 1 %48, ptr nonnull align 16 %3, i64 %38, i1 false)
  %49 = add nuw nsw i64 %16, 1
  %50 = load i64, ptr %6, align 8
  %51 = icmp slt i64 %49, %50
  br i1 %51, label %13, label %9
}

; --- Сортировка dyn-массивов строк и double (порядок возрастания) ---
define dso_local void @__sort_str(ptr noundef %0, i64 noundef %1) local_unnamed_addr {
entry:
  %3 = icmp slt i64 %1, 2
  br i1 %3, label %done, label %outer

outer:
  %i = phi i64 [ 1, %entry ], [ %inext, %next ]
  %kp = getelementptr inbounds ptr, ptr %0, i64 %i
  %key = load ptr, ptr %kp, align 8
  %j0 = sub i64 %i, 1
  br label %inner

inner:
  %j = phi i64 [ %j0, %outer ], [ %jprev, %sh ]
  %jge = icmp sge i64 %j, 0
  br i1 %jge, label %cmp, label %place

cmp:
  %jp = getelementptr inbounds ptr, ptr %0, i64 %j
  %jv = load ptr, ptr %jp, align 8
  %c = call i32 @strcmp(ptr %jv, ptr %key)
  %gt = icmp sgt i32 %c, 0
  br i1 %gt, label %sh, label %place

sh:
  %j1 = add i64 %j, 1
  %dst = getelementptr inbounds ptr, ptr %0, i64 %j1
  store ptr %jv, ptr %dst, align 8
  %jprev = sub i64 %j, 1
  br label %inner

place:
  %jdone = phi i64 [ %j, %cmp ], [ -1, %inner ]
  %pos = add i64 %jdone, 1
  %pp = getelementptr inbounds ptr, ptr %0, i64 %pos
  store ptr %key, ptr %pp, align 8
  br label %next

next:
  %inext = add i64 %i, 1
  %more = icmp slt i64 %inext, %1
  br i1 %more, label %outer, label %done

done:
  ret void
}

define dso_local void @__sort_f64(ptr noundef %0, i64 noundef %1) local_unnamed_addr {
entry:
  %3 = icmp slt i64 %1, 2
  br i1 %3, label %done, label %outer

outer:
  %i = phi i64 [ 1, %entry ], [ %inext, %next ]
  %kp = getelementptr inbounds double, ptr %0, i64 %i
  %key = load double, ptr %kp, align 8
  %j0 = sub i64 %i, 1
  br label %inner

inner:
  %j = phi i64 [ %j0, %outer ], [ %jprev, %sh ]
  %jge = icmp sge i64 %j, 0
  br i1 %jge, label %cmp, label %place

cmp:
  %jp = getelementptr inbounds double, ptr %0, i64 %j
  %jv = load double, ptr %jp, align 8
  %gt = fcmp ogt double %jv, %key
  br i1 %gt, label %sh, label %place

sh:
  %j1 = add i64 %j, 1
  %dst = getelementptr inbounds double, ptr %0, i64 %j1
  store double %jv, ptr %dst, align 8
  %jprev = sub i64 %j, 1
  br label %inner

place:
  %jdone = phi i64 [ %j, %cmp ], [ -1, %inner ]
  %pos = add i64 %jdone, 1
  %pp = getelementptr inbounds double, ptr %0, i64 %pos
  store double %key, ptr %pp, align 8
  br label %next

next:
  %inext = add i64 %i, 1
  %more = icmp slt i64 %inext, %1
  br i1 %more, label %outer, label %done

done:
  ret void
}

; D6 P5: ключи словаря в порядке первых вставок -> dyn-массив строк
; (заголовок %__DynArr: data, len, cap, флаг=1 malloc). NULL-словарь
; (неинициализированное поле) читается как пустой массив.
define dso_local noalias noundef ptr @__dict_keys(ptr noundef readonly %0) local_unnamed_addr {
  %isn = icmp eq ptr %0, null
  br i1 %isn, label %empty, label %read

empty:                                             ; NULL-словарь = пустой массив
  %eh = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  %ed = tail call noalias dereferenceable_or_null(8) ptr @malloc(i64 noundef 8)
  store ptr %ed, ptr %eh, align 8
  %el = getelementptr inbounds nuw i8, ptr %eh, i64 8
  store i64 0, ptr %el, align 8
  %ec = getelementptr inbounds nuw i8, ptr %eh, i64 16
  store i64 0, ptr %ec, align 8
  %ef = getelementptr inbounds nuw i8, ptr %eh, i64 24
  store i64 1, ptr %ef, align 8
  ret ptr %eh

read:
  %h = load ptr, ptr %0, align 8
  %data = load ptr, ptr %h, align 8
  %lp = getelementptr inbounds nuw i8, ptr %h, i64 8
  %n = load i64, ptr %lp, align 8
  %out = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  %bytes = shl nsw i64 %n, 3
  %nd = tail call noalias noundef ptr @malloc(i64 noundef %bytes)
  %cp = tail call ptr @memcpy(ptr %nd, ptr %data, i64 %bytes)
  store ptr %nd, ptr %out, align 8
  %ol = getelementptr inbounds nuw i8, ptr %out, i64 8
  store i64 %n, ptr %ol, align 8
  %oc = getelementptr inbounds nuw i8, ptr %out, i64 16
  store i64 %n, ptr %oc, align 8
  %of = getelementptr inbounds nuw i8, ptr %out, i64 24
  store i64 1, ptr %of, align 8
  ret ptr %out
}
