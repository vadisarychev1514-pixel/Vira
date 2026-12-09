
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

define internal noalias noundef ptr @__str_split_fast(ptr noundef nonnull %0, ptr noundef nonnull readonly %1, i64 noundef %2, i64 noundef %3) local_unnamed_addr {
entry:
  %hdr = tail call noalias dereferenceable_or_null(32) ptr @malloc(i64 noundef 32)
  %an = add nuw nsw i64 %3, 1
  %arena = tail call noalias noundef ptr @malloc(i64 noundef %an)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %arena, ptr nonnull align 1 %0, i64 %an, i1 false)
  %arr0 = tail call noalias noundef ptr @malloc(i64 noundef 64)
  br label %fill
fill:
  %fs = phi i64 [ 0, %entry ], [ %fnext, %nosep ]
  %fi = phi i64 [ 0, %entry ], [ %fi1, %nosep ]
  %cap = phi i64 [ 8, %entry ], [ %capn, %nosep ]
  %arr = phi ptr [ %arr0, %entry ], [ %arrn, %nosep ]
  %fsge = getelementptr i8, ptr %0, i64 %fs
  %fp = tail call ptr @strstr(ptr noundef nonnull %fsge, ptr noundef nonnull readonly %1)
  %fnull = icmp eq ptr %fp, null
  br i1 %fnull, label %ftail, label %fsep
fsep:
  %fdst = ptrtoint ptr %fp to i64
  %fsrc = ptrtoint ptr %0 to i64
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
  %fnext = add i64 %foff, %2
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

define dso_local noalias noundef ptr @__str_join(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = load ptr, ptr %0, align 8
  %4 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %5 = load i64, ptr %4, align 8
  %6 = icmp eq i64 %5, 0
  br i1 %6, label %38, label %7

7:                                                ; preds = %2
  %8 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %1)
  %9 = icmp sgt i64 %5, 0
  br i1 %9, label %12, label %38

10:                                               ; preds = %12
  %11 = tail call noalias ptr @malloc(i64 noundef %22)
  br label %24

12:                                               ; preds = %7, %12
  %13 = phi i64 [ %18, %12 ], [ 0, %7 ]
  %14 = phi i64 [ %22, %12 ], [ 1, %7 ]
  %15 = getelementptr inbounds nuw ptr, ptr %3, i64 %13
  %16 = load ptr, ptr %15, align 8
  %17 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %16)
  %18 = add nuw nsw i64 %13, 1
  %19 = icmp slt i64 %18, %5
  %20 = select i1 %19, i64 %8, i64 0
  %21 = add i64 %20, %14
  %22 = add i64 %21, %17
  %23 = icmp eq i64 %18, %5
  br i1 %23, label %10, label %12

24:                                               ; preds = %10, %35
  %25 = phi i64 [ %31, %35 ], [ 0, %10 ]
  %26 = phi ptr [ %36, %35 ], [ %11, %10 ]
  %27 = getelementptr inbounds nuw ptr, ptr %3, i64 %25
  %28 = load ptr, ptr %27, align 8
  %29 = tail call i64 @strlen(ptr noundef nonnull dereferenceable(1) %28)
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %26, ptr nonnull align 1 %28, i64 %29, i1 false)
  %30 = getelementptr inbounds nuw i8, ptr %26, i64 %29
  %31 = add nuw nsw i64 %25, 1
  %32 = icmp slt i64 %31, %5
  br i1 %32, label %33, label %35

33:                                               ; preds = %24
  tail call void @llvm.memcpy.p0.p0.i64(ptr align 1 %30, ptr nonnull align 1 %1, i64 %8, i1 false)
  %34 = getelementptr inbounds nuw i8, ptr %30, i64 %8
  br label %35

35:                                               ; preds = %33, %24
  %36 = phi ptr [ %34, %33 ], [ %30, %24 ]
  %37 = icmp eq i64 %31, %5
  br i1 %37, label %40, label %24

38:                                               ; preds = %7, %2
  %39 = tail call noalias dereferenceable_or_null(1) ptr @malloc(i64 noundef 1)
  br label %40

40:                                               ; preds = %35, %38
  %41 = phi ptr [ %39, %38 ], [ %36, %35 ]
  %42 = phi ptr [ %39, %38 ], [ %11, %35 ]
  store i8 0, ptr %41, align 1
  ret ptr %42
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





