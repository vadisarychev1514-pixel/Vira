; LLVM-19 decimal: %Dec = { i128 zflag (0 iff zero), ptr mantissa (bi), i32 scale}. value = mantissa / 10^scale
%Dec = type { i128, ptr, i32 }
@.dfmt = private unnamed_addr constant [3 x i8] c"%s\00"
@.str = private unnamed_addr constant [6 x i8] c"%.17g\00"
@.str.1 = private unnamed_addr constant [3 x i8] c"%s\00"
declare i32 @llvm.umax.i32(i32, i32)
define dso_local ptr @__dec_alloc(ptr noundef %0, i32 noundef %1) local_unnamed_addr {
  %3 = tail call ptr @malloc(i64 noundef 32)
  %4 = tail call i32 @__bi_iszero(ptr noundef %0)
  %5 = icmp eq i32 %4, 0
  %6 = zext i1 %5 to i128
  store i128 %6, ptr %3, align 16
  %7 = getelementptr inbounds nuw i8, ptr %3, i64 16
  store ptr %0, ptr %7, align 16
  %8 = getelementptr inbounds nuw i8, ptr %3, i64 24
  store i32 %1, ptr %8, align 8
  ret ptr %3
}

define dso_local ptr @__dec_pow10(i32 noundef %0) local_unnamed_addr {
  %2 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %3 = tail call ptr @__bi_from_u64(i64 noundef 10)
  %4 = icmp eq i32 %0, 0
  br i1 %4, label %19, label %5

5:                                                ; preds = %1, %17
  %6 = phi i32 [ %15, %17 ], [ %0, %1 ]
  %7 = phi ptr [ %18, %17 ], [ %3, %1 ]
  %8 = phi ptr [ %14, %17 ], [ %2, %1 ]
  %9 = and i32 %6, 1
  %10 = icmp eq i32 %9, 0
  br i1 %10, label %13, label %11

11:                                               ; preds = %5
  %12 = tail call ptr @__bi_mul(ptr noundef %8, ptr noundef %7)
  br label %13

13:                                               ; preds = %11, %5
  %14 = phi ptr [ %12, %11 ], [ %8, %5 ]
  %15 = lshr i32 %6, 1
  %16 = icmp eq i32 %15, 0
  br i1 %16, label %19, label %17

17:                                               ; preds = %13
  %18 = tail call ptr @__bi_mul(ptr noundef %7, ptr noundef %7)
  br label %5

19:                                               ; preds = %13, %1
  %20 = phi ptr [ %2, %1 ], [ %14, %13 ]
  ret ptr %20
}

define dso_local ptr @__dec_from_str(ptr noundef readonly %0) local_unnamed_addr {
  br label %2

2:                                                ; preds = %5, %1
  %3 = phi ptr [ %0, %1 ], [ %6, %5 ]
  %4 = load i8, ptr %3, align 1
  switch i8 %4, label %7 [
    i8 32, label %5
    i8 9, label %5
    i8 10, label %5
    i8 13, label %5
  ]

5:                                                ; preds = %2, %2, %2, %2
  %6 = getelementptr inbounds nuw i8, ptr %3, i64 1
  br label %2

7:                                                ; preds = %2
  %8 = icmp eq i8 %4, 45
  %9 = icmp eq i8 %4, 43
  %10 = or i1 %8, %9
  %11 = zext i1 %10 to i64
  %12 = getelementptr inbounds nuw i8, ptr %3, i64 %11
  %13 = tail call ptr @__bi_from_u64(i64 noundef 0)
  %14 = tail call ptr @__bi_from_u64(i64 noundef 10)
  %15 = load i8, ptr %12, align 1
  %16 = icmp eq i8 %15, 0
  br i1 %16, label %73, label %17

17:                                               ; preds = %7, %36
  %18 = phi i8 [ %41, %36 ], [ %15, %7 ]
  %19 = phi ptr [ %40, %36 ], [ %12, %7 ]
  %20 = phi i32 [ %39, %36 ], [ 0, %7 ]
  %21 = phi i32 [ %38, %36 ], [ 0, %7 ]
  %22 = phi ptr [ %37, %36 ], [ %13, %7 ]
  %23 = add i8 %18, -48
  %24 = icmp ult i8 %23, 10
  br i1 %24, label %25, label %32

25:                                               ; preds = %17
  %26 = and i8 %18, 15
  %27 = zext i8 %26 to i64
  %28 = tail call ptr @__bi_from_u64(i64 noundef %27)
  %29 = tail call ptr @__bi_mul(ptr noundef %22, ptr noundef %14)
  %30 = tail call ptr @__bi_add(ptr noundef %29, ptr noundef %28)
  %31 = add nsw i32 %20, %21
  br label %36

32:                                               ; preds = %17
  %33 = icmp ne i8 %18, 46
  %34 = icmp ne i32 %20, 0
  %35 = select i1 %33, i1 true, i1 %34
  br i1 %35, label %43, label %36

36:                                               ; preds = %25, %32
  %37 = phi ptr [ %30, %25 ], [ %22, %32 ]
  %38 = phi i32 [ %31, %25 ], [ %21, %32 ]
  %39 = phi i32 [ %20, %25 ], [ 1, %32 ]
  %40 = getelementptr inbounds nuw i8, ptr %19, i64 1
  %41 = load i8, ptr %40, align 1
  %42 = icmp eq i8 %41, 0
  br i1 %42, label %73, label %17

43:                                               ; preds = %32
  switch i8 %18, label %73 [
    i8 101, label %44
    i8 69, label %44
  ]

44:                                               ; preds = %43, %43
  %45 = getelementptr inbounds nuw i8, ptr %19, i64 1
  %46 = load i8, ptr %45, align 1
  %47 = icmp eq i8 %46, 45
  %48 = getelementptr inbounds nuw i8, ptr %19, i64 2
  %49 = icmp eq i8 %46, 43
  %50 = or i1 %47, %49
  %51 = select i1 %50, ptr %48, ptr %45
  %52 = load i8, ptr %51, align 1
  %53 = add i8 %52, -48
  %54 = icmp ult i8 %53, 10
  br i1 %54, label %55, label %69

55:                                               ; preds = %44, %55
  %56 = phi i8 [ %66, %55 ], [ %52, %44 ]
  %57 = phi i32 [ %64, %55 ], [ 0, %44 ]
  %58 = phi ptr [ %65, %55 ], [ %51, %44 ]
  %59 = icmp slt i32 %57, 100000000
  %60 = mul nsw i32 %57, 10
  %61 = add nsw i8 %56, -48
  %62 = zext i8 %61 to i32
  %63 = add nsw i32 %60, %62
  %64 = select i1 %59, i32 %63, i32 %57
  %65 = getelementptr inbounds nuw i8, ptr %58, i64 1
  %66 = load i8, ptr %65, align 1
  %67 = add i8 %66, -48
  %68 = icmp ult i8 %67, 10
  br i1 %68, label %55, label %69

69:                                               ; preds = %55, %44
  %70 = phi i32 [ 0, %44 ], [ %64, %55 ]
  %71 = sub i32 0, %70
  %72 = select i1 %47, i32 %70, i32 %71
  br label %73

73:                                               ; preds = %36, %7, %43, %69
  %74 = phi ptr [ %22, %69 ], [ %22, %43 ], [ %13, %7 ], [ %37, %36 ]
  %75 = phi i32 [ %21, %69 ], [ %21, %43 ], [ 0, %7 ], [ %38, %36 ]
  %76 = phi i32 [ %72, %69 ], [ 0, %43 ], [ 0, %7 ], [ 0, %36 ]
  %77 = add i32 %76, %75
  %78 = icmp slt i32 %77, 0
  br i1 %78, label %79, label %99

79:                                               ; preds = %73
  %80 = sub nsw i32 0, %77
  %81 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %82 = tail call ptr @__bi_from_u64(i64 noundef 10)
  br label %83

83:                                               ; preds = %79, %95
  %84 = phi i32 [ %93, %95 ], [ %80, %79 ]
  %85 = phi ptr [ %96, %95 ], [ %82, %79 ]
  %86 = phi ptr [ %92, %95 ], [ %81, %79 ]
  %87 = and i32 %84, 1
  %88 = icmp eq i32 %87, 0
  br i1 %88, label %91, label %89

89:                                               ; preds = %83
  %90 = tail call ptr @__bi_mul(ptr noundef %86, ptr noundef %85)
  br label %91

91:                                               ; preds = %89, %83
  %92 = phi ptr [ %90, %89 ], [ %86, %83 ]
  %93 = lshr i32 %84, 1
  %94 = icmp eq i32 %93, 0
  br i1 %94, label %97, label %95

95:                                               ; preds = %91
  %96 = tail call ptr @__bi_mul(ptr noundef %85, ptr noundef %85)
  br label %83

97:                                               ; preds = %91
  %98 = tail call ptr @__bi_mul(ptr noundef %74, ptr noundef %92)
  br label %99

99:                                               ; preds = %97, %73
  %100 = phi ptr [ %98, %97 ], [ %74, %73 ]
  %101 = phi i32 [ 0, %97 ], [ %77, %73 ]
  br i1 %8, label %102, label %105

102:                                              ; preds = %99
  %103 = tail call ptr @__bi_from_u64(i64 noundef 0)
  %104 = tail call ptr @__bi_sub(ptr noundef %103, ptr noundef %100)
  br label %105

105:                                              ; preds = %102, %99
  %106 = phi ptr [ %104, %102 ], [ %100, %99 ]
  %107 = tail call ptr @malloc(i64 noundef 32)
  %108 = tail call i32 @__bi_iszero(ptr noundef %106)
  %109 = icmp eq i32 %108, 0
  %110 = zext i1 %109 to i128
  store i128 %110, ptr %107, align 16
  %111 = getelementptr inbounds nuw i8, ptr %107, i64 16
  store ptr %106, ptr %111, align 16
  %112 = getelementptr inbounds nuw i8, ptr %107, i64 24
  store i32 %101, ptr %112, align 8
  ret ptr %107
}

define dso_local ptr @__dec_from_i128(i128 noundef %0) local_unnamed_addr {
  %2 = tail call ptr @__bi_from_i128(i128 noundef %0)
  %3 = tail call ptr @malloc(i64 noundef 32)
  %4 = tail call i32 @__bi_iszero(ptr noundef %2)
  %5 = icmp eq i32 %4, 0
  %6 = zext i1 %5 to i128
  store i128 %6, ptr %3, align 16
  %7 = getelementptr inbounds nuw i8, ptr %3, i64 16
  store ptr %2, ptr %7, align 16
  %8 = getelementptr inbounds nuw i8, ptr %3, i64 24
  store i32 0, ptr %8, align 8
  ret ptr %3
}

define dso_local ptr @__dec_from_bi(ptr noundef %0) local_unnamed_addr {
  %2 = tail call ptr @__bi_copy(ptr noundef %0)
  %3 = tail call ptr @malloc(i64 noundef 32)
  %4 = tail call i32 @__bi_iszero(ptr noundef %2)
  %5 = icmp eq i32 %4, 0
  %6 = zext i1 %5 to i128
  store i128 %6, ptr %3, align 16
  %7 = getelementptr inbounds nuw i8, ptr %3, i64 16
  store ptr %2, ptr %7, align 16
  %8 = getelementptr inbounds nuw i8, ptr %3, i64 24
  store i32 0, ptr %8, align 8
  ret ptr %3
}

define dso_local ptr @__dec_from_f64(double noundef %0) local_unnamed_addr {
  %2 = alloca [64 x i8], align 16
  %3 = call i32 (ptr, i64, ptr, ...) @snprintf(ptr noundef nonnull %2, i64 noundef 64, ptr noundef nonnull @.str, double noundef %0)
  %4 = call ptr @__dec_from_str(ptr noundef nonnull %2)
  ret ptr %4
}

define dso_local i32 @__dec_iszero(ptr noundef readonly %0) local_unnamed_addr {
  %2 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %3 = load ptr, ptr %2, align 16
  %4 = tail call i32 @__bi_iszero(ptr noundef %3)
  ret i32 %4
}

define dso_local ptr @__dec_neg(ptr noundef readonly %0) local_unnamed_addr {
  %2 = tail call ptr @__bi_from_u64(i64 noundef 0)
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %4 = load ptr, ptr %3, align 16
  %5 = tail call ptr @__bi_sub(ptr noundef %2, ptr noundef %4)
  %6 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %7 = load i32, ptr %6, align 8
  %8 = tail call ptr @malloc(i64 noundef 32)
  %9 = tail call i32 @__bi_iszero(ptr noundef %5)
  %10 = icmp eq i32 %9, 0
  %11 = zext i1 %10 to i128
  store i128 %11, ptr %8, align 16
  %12 = getelementptr inbounds nuw i8, ptr %8, i64 16
  store ptr %5, ptr %12, align 16
  %13 = getelementptr inbounds nuw i8, ptr %8, i64 24
  store i32 %7, ptr %13, align 8
  ret ptr %8
}

define dso_local i32 @__dec_cmp(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %4 = load ptr, ptr %3, align 16
  %5 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %6 = load ptr, ptr %5, align 16
  %7 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %8 = load i32, ptr %7, align 8
  %9 = getelementptr inbounds nuw i8, ptr %1, i64 24
  %10 = load i32, ptr %9, align 8
  %11 = icmp sgt i32 %8, %10
  br i1 %11, label %12, label %32

12:                                               ; preds = %2
  %13 = sub nsw i32 %8, %10
  %14 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %15 = tail call ptr @__bi_from_u64(i64 noundef 10)
  br label %16

16:                                               ; preds = %12, %28
  %17 = phi i32 [ %26, %28 ], [ %13, %12 ]
  %18 = phi ptr [ %29, %28 ], [ %15, %12 ]
  %19 = phi ptr [ %25, %28 ], [ %14, %12 ]
  %20 = and i32 %17, 1
  %21 = icmp eq i32 %20, 0
  br i1 %21, label %24, label %22

22:                                               ; preds = %16
  %23 = tail call ptr @__bi_mul(ptr noundef %19, ptr noundef %18)
  br label %24

24:                                               ; preds = %22, %16
  %25 = phi ptr [ %23, %22 ], [ %19, %16 ]
  %26 = lshr i32 %17, 1
  %27 = icmp eq i32 %26, 0
  br i1 %27, label %30, label %28

28:                                               ; preds = %24
  %29 = tail call ptr @__bi_mul(ptr noundef %18, ptr noundef %18)
  br label %16

30:                                               ; preds = %24
  %31 = tail call ptr @__bi_mul(ptr noundef %6, ptr noundef %25)
  br label %54

32:                                               ; preds = %2
  %33 = icmp sgt i32 %10, %8
  br i1 %33, label %34, label %54

34:                                               ; preds = %32
  %35 = sub nsw i32 %10, %8
  %36 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %37 = tail call ptr @__bi_from_u64(i64 noundef 10)
  br label %38

38:                                               ; preds = %34, %50
  %39 = phi i32 [ %48, %50 ], [ %35, %34 ]
  %40 = phi ptr [ %51, %50 ], [ %37, %34 ]
  %41 = phi ptr [ %47, %50 ], [ %36, %34 ]
  %42 = and i32 %39, 1
  %43 = icmp eq i32 %42, 0
  br i1 %43, label %46, label %44

44:                                               ; preds = %38
  %45 = tail call ptr @__bi_mul(ptr noundef %41, ptr noundef %40)
  br label %46

46:                                               ; preds = %44, %38
  %47 = phi ptr [ %45, %44 ], [ %41, %38 ]
  %48 = lshr i32 %39, 1
  %49 = icmp eq i32 %48, 0
  br i1 %49, label %52, label %50

50:                                               ; preds = %46
  %51 = tail call ptr @__bi_mul(ptr noundef %40, ptr noundef %40)
  br label %38

52:                                               ; preds = %46
  %53 = tail call ptr @__bi_mul(ptr noundef %4, ptr noundef %47)
  br label %54

54:                                               ; preds = %32, %52, %30
  %55 = phi ptr [ %31, %30 ], [ %6, %52 ], [ %6, %32 ]
  %56 = phi ptr [ %4, %30 ], [ %53, %52 ], [ %4, %32 ]
  %57 = tail call i32 @__bi_cmp(ptr noundef %56, ptr noundef %55)
  ret i32 %57
}

define dso_local ptr @__dec_add(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %4 = load ptr, ptr %3, align 16
  %5 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %6 = load ptr, ptr %5, align 16
  %7 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %8 = load i32, ptr %7, align 8
  %9 = getelementptr inbounds nuw i8, ptr %1, i64 24
  %10 = load i32, ptr %9, align 8
  %11 = icmp eq i32 %8, %10
  br i1 %11, label %12, label %14

12:                                               ; preds = %2
  %13 = tail call ptr @__bi_add(ptr noundef %4, ptr noundef %6)
  br label %56

14:                                               ; preds = %2
  %15 = icmp sgt i32 %8, %10
  %16 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %17 = tail call ptr @__bi_from_u64(i64 noundef 10)
  br i1 %15, label %18, label %37

18:                                               ; preds = %14
  %19 = sub nsw i32 %8, %10
  br label %20

20:                                               ; preds = %18, %32
  %21 = phi i32 [ %30, %32 ], [ %19, %18 ]
  %22 = phi ptr [ %33, %32 ], [ %17, %18 ]
  %23 = phi ptr [ %29, %32 ], [ %16, %18 ]
  %24 = and i32 %21, 1
  %25 = icmp eq i32 %24, 0
  br i1 %25, label %28, label %26

26:                                               ; preds = %20
  %27 = tail call ptr @__bi_mul(ptr noundef %23, ptr noundef %22)
  br label %28

28:                                               ; preds = %26, %20
  %29 = phi ptr [ %27, %26 ], [ %23, %20 ]
  %30 = lshr i32 %21, 1
  %31 = icmp eq i32 %30, 0
  br i1 %31, label %34, label %32

32:                                               ; preds = %28
  %33 = tail call ptr @__bi_mul(ptr noundef %22, ptr noundef %22)
  br label %20

34:                                               ; preds = %28
  %35 = tail call ptr @__bi_mul(ptr noundef %6, ptr noundef %29)
  %36 = tail call ptr @__bi_add(ptr noundef %4, ptr noundef %35)
  br label %56

37:                                               ; preds = %14
  %38 = sub nsw i32 %10, %8
  br label %39

39:                                               ; preds = %37, %51
  %40 = phi i32 [ %49, %51 ], [ %38, %37 ]
  %41 = phi ptr [ %52, %51 ], [ %17, %37 ]
  %42 = phi ptr [ %48, %51 ], [ %16, %37 ]
  %43 = and i32 %40, 1
  %44 = icmp eq i32 %43, 0
  br i1 %44, label %47, label %45

45:                                               ; preds = %39
  %46 = tail call ptr @__bi_mul(ptr noundef %42, ptr noundef %41)
  br label %47

47:                                               ; preds = %45, %39
  %48 = phi ptr [ %46, %45 ], [ %42, %39 ]
  %49 = lshr i32 %40, 1
  %50 = icmp eq i32 %49, 0
  br i1 %50, label %53, label %51

51:                                               ; preds = %47
  %52 = tail call ptr @__bi_mul(ptr noundef %41, ptr noundef %41)
  br label %39

53:                                               ; preds = %47
  %54 = tail call ptr @__bi_mul(ptr noundef %4, ptr noundef %48)
  %55 = tail call ptr @__bi_add(ptr noundef %54, ptr noundef %6)
  br label %56

56:                                               ; preds = %53, %34, %12
  %57 = phi ptr [ %55, %53 ], [ %36, %34 ], [ %13, %12 ]
  %58 = phi i32 [ %10, %53 ], [ %8, %34 ], [ %8, %12 ]
  %59 = tail call ptr @malloc(i64 noundef 32)
  %60 = tail call i32 @__bi_iszero(ptr noundef %57)
  %61 = icmp eq i32 %60, 0
  %62 = zext i1 %61 to i128
  store i128 %62, ptr %59, align 16
  %63 = getelementptr inbounds nuw i8, ptr %59, i64 16
  store ptr %57, ptr %63, align 16
  %64 = getelementptr inbounds nuw i8, ptr %59, i64 24
  store i32 %58, ptr %64, align 8
  ret ptr %59
}

define dso_local ptr @__dec_sub(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = tail call ptr @__bi_from_u64(i64 noundef 0)
  %4 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %5 = load ptr, ptr %4, align 16
  %6 = tail call ptr @__bi_sub(ptr noundef %3, ptr noundef %5)
  %7 = getelementptr inbounds nuw i8, ptr %1, i64 24
  %8 = load i32, ptr %7, align 8
  %9 = tail call ptr @malloc(i64 noundef 32)
  %10 = tail call i32 @__bi_iszero(ptr noundef %6)
  %11 = icmp eq i32 %10, 0
  %12 = zext i1 %11 to i128
  store i128 %12, ptr %9, align 16
  %13 = getelementptr inbounds nuw i8, ptr %9, i64 16
  store ptr %6, ptr %13, align 16
  %14 = getelementptr inbounds nuw i8, ptr %9, i64 24
  store i32 %8, ptr %14, align 8
  %15 = tail call ptr @__dec_add(ptr noundef %0, ptr noundef nonnull %9)
  ret ptr %15
}

define dso_local ptr @__dec_mul(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %4 = load ptr, ptr %3, align 16
  %5 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %6 = load ptr, ptr %5, align 16
  %7 = tail call ptr @__bi_mul(ptr noundef %4, ptr noundef %6)
  %8 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %9 = load i32, ptr %8, align 8
  %10 = getelementptr inbounds nuw i8, ptr %1, i64 24
  %11 = load i32, ptr %10, align 8
  %12 = add nsw i32 %11, %9
  %13 = tail call ptr @malloc(i64 noundef 32)
  %14 = tail call i32 @__bi_iszero(ptr noundef %7)
  %15 = icmp eq i32 %14, 0
  %16 = zext i1 %15 to i128
  store i128 %16, ptr %13, align 16
  %17 = getelementptr inbounds nuw i8, ptr %13, i64 16
  store ptr %7, ptr %17, align 16
  %18 = getelementptr inbounds nuw i8, ptr %13, i64 24
  store i32 %12, ptr %18, align 8
  ret ptr %13
}

define dso_local ptr @__dec_mod(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %4 = load ptr, ptr %3, align 16
  %5 = tail call i32 @__bi_iszero(ptr noundef %4)
  %6 = icmp eq i32 %5, 0
  br i1 %6, label %9, label %7

7:                                                ; preds = %2
  %8 = tail call ptr @__bi_from_u64(i64 noundef 0)
  br label %65

9:                                                ; preds = %2
  %10 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %11 = load ptr, ptr %10, align 16
  %12 = load ptr, ptr %3, align 16
  %13 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %14 = load i32, ptr %13, align 8
  %15 = getelementptr inbounds nuw i8, ptr %1, i64 24
  %16 = load i32, ptr %15, align 8
  %17 = icmp sgt i32 %14, %16
  br i1 %17, label %18, label %38

18:                                               ; preds = %9
  %19 = sub nsw i32 %14, %16
  %20 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %21 = tail call ptr @__bi_from_u64(i64 noundef 10)
  br label %22

22:                                               ; preds = %18, %34
  %23 = phi i32 [ %32, %34 ], [ %19, %18 ]
  %24 = phi ptr [ %35, %34 ], [ %21, %18 ]
  %25 = phi ptr [ %31, %34 ], [ %20, %18 ]
  %26 = and i32 %23, 1
  %27 = icmp eq i32 %26, 0
  br i1 %27, label %30, label %28

28:                                               ; preds = %22
  %29 = tail call ptr @__bi_mul(ptr noundef %25, ptr noundef %24)
  br label %30

30:                                               ; preds = %28, %22
  %31 = phi ptr [ %29, %28 ], [ %25, %22 ]
  %32 = lshr i32 %23, 1
  %33 = icmp eq i32 %32, 0
  br i1 %33, label %36, label %34

34:                                               ; preds = %30
  %35 = tail call ptr @__bi_mul(ptr noundef %24, ptr noundef %24)
  br label %22

36:                                               ; preds = %30
  %37 = tail call ptr @__bi_mul(ptr noundef %12, ptr noundef %31)
  br label %60

38:                                               ; preds = %9
  %39 = icmp sgt i32 %16, %14
  br i1 %39, label %40, label %60

40:                                               ; preds = %38
  %41 = sub nsw i32 %16, %14
  %42 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %43 = tail call ptr @__bi_from_u64(i64 noundef 10)
  br label %44

44:                                               ; preds = %40, %56
  %45 = phi i32 [ %54, %56 ], [ %41, %40 ]
  %46 = phi ptr [ %57, %56 ], [ %43, %40 ]
  %47 = phi ptr [ %53, %56 ], [ %42, %40 ]
  %48 = and i32 %45, 1
  %49 = icmp eq i32 %48, 0
  br i1 %49, label %52, label %50

50:                                               ; preds = %44
  %51 = tail call ptr @__bi_mul(ptr noundef %47, ptr noundef %46)
  br label %52

52:                                               ; preds = %50, %44
  %53 = phi ptr [ %51, %50 ], [ %47, %44 ]
  %54 = lshr i32 %45, 1
  %55 = icmp eq i32 %54, 0
  br i1 %55, label %58, label %56

56:                                               ; preds = %52
  %57 = tail call ptr @__bi_mul(ptr noundef %46, ptr noundef %46)
  br label %44

58:                                               ; preds = %52
  %59 = tail call ptr @__bi_mul(ptr noundef %11, ptr noundef %53)
  br label %60

60:                                               ; preds = %38, %58, %36
  %61 = phi ptr [ %37, %36 ], [ %12, %58 ], [ %12, %38 ]
  %62 = phi ptr [ %11, %36 ], [ %59, %58 ], [ %11, %38 ]
  %63 = phi i32 [ %14, %36 ], [ %16, %58 ], [ %14, %38 ]
  %64 = tail call ptr @__bi_mod(ptr noundef %62, ptr noundef %61)
  br label %65

65:                                               ; preds = %60, %7
  %66 = phi ptr [ %64, %60 ], [ %8, %7 ]
  %67 = phi i32 [ %63, %60 ], [ 0, %7 ]
  %68 = tail call ptr @malloc(i64 noundef 32)
  %69 = tail call i32 @__bi_iszero(ptr noundef %66)
  %70 = icmp eq i32 %69, 0
  %71 = zext i1 %70 to i128
  store i128 %71, ptr %68, align 16
  %72 = getelementptr inbounds nuw i8, ptr %68, i64 16
  store ptr %66, ptr %72, align 16
  %73 = getelementptr inbounds nuw i8, ptr %68, i64 24
  store i32 %67, ptr %73, align 8
  ret ptr %68
}

define dso_local ptr @__dec_div(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %4 = load i32, ptr %3, align 8
  %5 = getelementptr inbounds nuw i8, ptr %1, i64 24
  %6 = load i32, ptr %5, align 8
  %7 = tail call ptr @__bi_from_u64(i64 noundef 0)
  %8 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %9 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %10 = load ptr, ptr %9, align 16
  %11 = tail call i32 @__bi_iszero(ptr noundef %10)
  %12 = icmp eq i32 %11, 0
  br i1 %12, label %13, label %439

13:                                               ; preds = %2
  %14 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %15 = load ptr, ptr %14, align 16
  %16 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %17 = tail call ptr @__bi_from_u64(i64 noundef 10)
  %18 = icmp eq i32 %6, 0
  br i1 %18, label %33, label %19

19:                                               ; preds = %13, %31
  %20 = phi i32 [ %29, %31 ], [ %6, %13 ]
  %21 = phi ptr [ %32, %31 ], [ %17, %13 ]
  %22 = phi ptr [ %28, %31 ], [ %16, %13 ]
  %23 = and i32 %20, 1
  %24 = icmp eq i32 %23, 0
  br i1 %24, label %27, label %25

25:                                               ; preds = %19
  %26 = tail call ptr @__bi_mul(ptr noundef %22, ptr noundef %21)
  br label %27

27:                                               ; preds = %25, %19
  %28 = phi ptr [ %26, %25 ], [ %22, %19 ]
  %29 = lshr i32 %20, 1
  %30 = icmp eq i32 %29, 0
  br i1 %30, label %33, label %31

31:                                               ; preds = %27
  %32 = tail call ptr @__bi_mul(ptr noundef %21, ptr noundef %21)
  br label %19

33:                                               ; preds = %27, %13
  %34 = phi ptr [ %16, %13 ], [ %28, %27 ]
  %35 = tail call ptr @__bi_mul(ptr noundef %15, ptr noundef %34)
  %36 = load ptr, ptr %9, align 16
  %37 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %38 = tail call ptr @__bi_from_u64(i64 noundef 10)
  %39 = icmp eq i32 %4, 0
  br i1 %39, label %54, label %40

40:                                               ; preds = %33, %52
  %41 = phi i32 [ %50, %52 ], [ %4, %33 ]
  %42 = phi ptr [ %53, %52 ], [ %38, %33 ]
  %43 = phi ptr [ %49, %52 ], [ %37, %33 ]
  %44 = and i32 %41, 1
  %45 = icmp eq i32 %44, 0
  br i1 %45, label %48, label %46

46:                                               ; preds = %40
  %47 = tail call ptr @__bi_mul(ptr noundef %43, ptr noundef %42)
  br label %48

48:                                               ; preds = %46, %40
  %49 = phi ptr [ %47, %46 ], [ %43, %40 ]
  %50 = lshr i32 %41, 1
  %51 = icmp eq i32 %50, 0
  br i1 %51, label %54, label %52

52:                                               ; preds = %48
  %53 = tail call ptr @__bi_mul(ptr noundef %42, ptr noundef %42)
  br label %40

54:                                               ; preds = %48, %33
  %55 = phi ptr [ %37, %33 ], [ %49, %48 ]
  %56 = tail call ptr @__bi_mul(ptr noundef %36, ptr noundef %55)
  %57 = tail call i32 @__bi_cmp(ptr noundef %56, ptr noundef %7)
  %58 = icmp eq i32 %57, 0
  br i1 %58, label %439, label %59

59:                                               ; preds = %54
  %60 = tail call ptr @__bi_from_u64(i64 noundef 0)
  %61 = tail call i32 @__bi_cmp(ptr noundef %35, ptr noundef %60)
  %62 = icmp slt i32 %61, 0
  br i1 %62, label %63, label %65

63:                                               ; preds = %59
  %64 = tail call ptr @__bi_sub(ptr noundef %60, ptr noundef %35)
  br label %65

65:                                               ; preds = %63, %59
  %66 = phi ptr [ %64, %63 ], [ %35, %59 ]
  %67 = tail call ptr @__bi_from_u64(i64 noundef 0)
  %68 = tail call i32 @__bi_cmp(ptr noundef %56, ptr noundef %67)
  %69 = icmp slt i32 %68, 0
  br i1 %69, label %70, label %72

70:                                               ; preds = %65
  %71 = tail call ptr @__bi_sub(ptr noundef %67, ptr noundef %56)
  br label %72

72:                                               ; preds = %70, %65
  %73 = phi ptr [ %71, %70 ], [ %56, %65 ]
  %74 = tail call ptr @__bi_from_u64(i64 noundef 0)
  %75 = tail call i32 @__bi_cmp(ptr noundef %73, ptr noundef %74)
  %76 = icmp eq i32 %75, 0
  br i1 %76, label %83, label %77

77:                                               ; preds = %72, %77
  %78 = phi ptr [ %79, %77 ], [ %66, %72 ]
  %79 = phi ptr [ %80, %77 ], [ %73, %72 ]
  %80 = tail call ptr @__bi_mod(ptr noundef %78, ptr noundef %79)
  %81 = tail call i32 @__bi_cmp(ptr noundef %80, ptr noundef %74)
  %82 = icmp eq i32 %81, 0
  br i1 %82, label %83, label %77

83:                                               ; preds = %77, %72
  %84 = phi ptr [ %66, %72 ], [ %79, %77 ]
  %85 = tail call i32 @__bi_cmp(ptr noundef %84, ptr noundef %8)
  %86 = icmp eq i32 %85, 0
  br i1 %86, label %90, label %87

87:                                               ; preds = %83
  %88 = tail call ptr @__bi_div(ptr noundef %35, ptr noundef %84)
  %89 = tail call ptr @__bi_div(ptr noundef %56, ptr noundef %84)
  br label %90

90:                                               ; preds = %87, %83
  %91 = phi ptr [ %89, %87 ], [ %56, %83 ]
  %92 = phi ptr [ %88, %87 ], [ %35, %83 ]
  %93 = tail call i32 @__bi_cmp(ptr noundef %91, ptr noundef %7)
  %94 = icmp slt i32 %93, 0
  br i1 %94, label %95, label %98

95:                                               ; preds = %90
  %96 = tail call ptr @__bi_sub(ptr noundef %7, ptr noundef %91)
  %97 = tail call ptr @__bi_sub(ptr noundef %7, ptr noundef %92)
  br label %98

98:                                               ; preds = %95, %90
  %99 = phi ptr [ %96, %95 ], [ %91, %90 ]
  %100 = phi ptr [ %97, %95 ], [ %92, %90 ]
  %101 = tail call ptr @__bi_copy(ptr noundef %99)
  %102 = getelementptr inbounds nuw i8, ptr %101, i64 8
  %103 = load i64, ptr %102, align 8
  %104 = getelementptr inbounds nuw i8, ptr %101, i64 16
  br label %105

105:                                              ; preds = %177, %98
  %106 = phi i64 [ %103, %98 ], [ %178, %177 ]
  %107 = phi i64 [ %103, %98 ], [ %179, %177 ]
  %108 = phi i32 [ 0, %98 ], [ %180, %177 ]
  %109 = icmp sgt i64 %107, 0
  br i1 %109, label %110, label %171

110:                                              ; preds = %105
  %111 = load ptr, ptr %104, align 8
  %112 = load i32, ptr %111, align 4
  %113 = and i32 %112, 2147483647
  %114 = icmp eq i32 %113, 0
  br i1 %114, label %115, label %181

115:                                              ; preds = %110
  %116 = and i64 %107, 1
  %117 = icmp eq i64 %107, 1
  br i1 %117, label %145, label %118

118:                                              ; preds = %115
  %119 = and i64 %107, 9223372036854775806
  br label %120

120:                                              ; preds = %120, %118
  %121 = phi i64 [ 0, %118 ], [ %140, %120 ]
  %122 = phi i64 [ %107, %118 ], [ %132, %120 ]
  %123 = phi i64 [ 0, %118 ], [ %141, %120 ]
  %124 = shl nuw nsw i64 %121, 32
  %125 = getelementptr i32, ptr %111, i64 %122
  %126 = getelementptr i8, ptr %125, i64 -4
  %127 = load i32, ptr %126, align 4
  %128 = zext i32 %127 to i64
  %129 = or disjoint i64 %124, %128
  %130 = lshr i64 %129, 31
  %131 = trunc nuw i64 %130 to i32
  store i32 %131, ptr %126, align 4
  %132 = add nsw i64 %122, -2
  %133 = shl nuw i64 %128, 32
  %134 = getelementptr inbounds nuw i32, ptr %111, i64 %132
  %135 = load i32, ptr %134, align 4
  %136 = zext i32 %135 to i64
  %137 = or disjoint i64 %133, %136
  %138 = lshr i64 %137, 31
  %139 = trunc i64 %138 to i32
  store i32 %139, ptr %134, align 4
  %140 = and i64 %136, 2147483647
  %141 = add i64 %123, 2
  %142 = icmp eq i64 %141, %119
  br i1 %142, label %143, label %120

143:                                              ; preds = %120
  %144 = icmp eq i64 %116, 0
  br i1 %144, label %157, label %145

145:                                              ; preds = %143, %115
  %146 = phi i64 [ 0, %115 ], [ %140, %143 ]
  %147 = phi i64 [ %107, %115 ], [ %132, %143 ]
  %148 = icmp ne i64 %116, 0
  tail call void @llvm.assume(i1 %148)
  %149 = shl nuw nsw i64 %146, 32
  %150 = getelementptr i32, ptr %111, i64 %147
  %151 = getelementptr i8, ptr %150, i64 -4
  %152 = load i32, ptr %151, align 4
  %153 = zext i32 %152 to i64
  %154 = or disjoint i64 %149, %153
  %155 = lshr i64 %154, 31
  %156 = trunc nuw i64 %155 to i32
  store i32 %156, ptr %151, align 4
  br label %157

157:                                              ; preds = %143, %145
  %158 = getelementptr i32, ptr %111, i64 %107
  %159 = getelementptr i8, ptr %158, i64 -4
  %160 = load i32, ptr %159, align 4
  %161 = icmp eq i32 %160, 0
  br i1 %161, label %167, label %177

162:                                              ; preds = %167
  %163 = getelementptr i32, ptr %111, i64 %169
  %164 = getelementptr i8, ptr %163, i64 -4
  %165 = load i32, ptr %164, align 4
  %166 = icmp eq i32 %165, 0
  br i1 %166, label %167, label %176

167:                                              ; preds = %157, %162
  %168 = phi i64 [ %169, %162 ], [ %107, %157 ]
  %169 = add nsw i64 %168, -1
  %170 = icmp sgt i64 %168, 1
  br i1 %170, label %162, label %173

171:                                              ; preds = %105
  %172 = icmp eq i64 %107, 0
  br i1 %172, label %174, label %177

173:                                              ; preds = %167
  store i64 %169, ptr %102, align 8
  br label %174

174:                                              ; preds = %173, %171
  %175 = phi i64 [ %106, %171 ], [ %169, %173 ]
  store i32 0, ptr %101, align 8
  br label %177

176:                                              ; preds = %162
  store i64 %169, ptr %102, align 8
  br label %177

177:                                              ; preds = %176, %157, %171, %174
  %178 = phi i64 [ %175, %174 ], [ %106, %171 ], [ %106, %157 ], [ %169, %176 ]
  %179 = phi i64 [ 0, %174 ], [ %107, %171 ], [ %107, %157 ], [ %169, %176 ]
  %180 = add nuw nsw i32 %108, 31
  br label %105

181:                                              ; preds = %110, %252
  %182 = phi i64 [ %253, %252 ], [ %106, %110 ]
  %183 = phi i64 [ %254, %252 ], [ %106, %110 ]
  %184 = phi i32 [ %255, %252 ], [ %108, %110 ]
  %185 = icmp sgt i64 %183, 0
  br i1 %185, label %186, label %246

186:                                              ; preds = %181
  %187 = load i32, ptr %111, align 4
  %188 = and i32 %187, 1
  %189 = icmp eq i32 %188, 0
  br i1 %189, label %190, label %256

190:                                              ; preds = %186
  %191 = and i64 %183, 1
  %192 = icmp eq i64 %183, 1
  br i1 %192, label %220, label %193

193:                                              ; preds = %190
  %194 = and i64 %183, 9223372036854775806
  br label %195

195:                                              ; preds = %195, %193
  %196 = phi i64 [ 0, %193 ], [ %215, %195 ]
  %197 = phi i64 [ %183, %193 ], [ %207, %195 ]
  %198 = phi i64 [ 0, %193 ], [ %216, %195 ]
  %199 = shl nuw nsw i64 %196, 32
  %200 = getelementptr i32, ptr %111, i64 %197
  %201 = getelementptr i8, ptr %200, i64 -4
  %202 = load i32, ptr %201, align 4
  %203 = zext i32 %202 to i64
  %204 = or disjoint i64 %199, %203
  %205 = lshr i64 %204, 1
  %206 = trunc nuw i64 %205 to i32
  store i32 %206, ptr %201, align 4
  %207 = add nsw i64 %197, -2
  %208 = shl nuw i64 %203, 32
  %209 = getelementptr inbounds nuw i32, ptr %111, i64 %207
  %210 = load i32, ptr %209, align 4
  %211 = zext i32 %210 to i64
  %212 = or disjoint i64 %208, %211
  %213 = lshr i64 %212, 1
  %214 = trunc i64 %213 to i32
  store i32 %214, ptr %209, align 4
  %215 = and i64 %211, 1
  %216 = add i64 %198, 2
  %217 = icmp eq i64 %216, %194
  br i1 %217, label %218, label %195

218:                                              ; preds = %195
  %219 = icmp eq i64 %191, 0
  br i1 %219, label %232, label %220

220:                                              ; preds = %218, %190
  %221 = phi i64 [ 0, %190 ], [ %215, %218 ]
  %222 = phi i64 [ %183, %190 ], [ %207, %218 ]
  %223 = icmp ne i64 %191, 0
  tail call void @llvm.assume(i1 %223)
  %224 = shl nuw nsw i64 %221, 32
  %225 = getelementptr i32, ptr %111, i64 %222
  %226 = getelementptr i8, ptr %225, i64 -4
  %227 = load i32, ptr %226, align 4
  %228 = zext i32 %227 to i64
  %229 = or disjoint i64 %224, %228
  %230 = lshr i64 %229, 1
  %231 = trunc nuw i64 %230 to i32
  store i32 %231, ptr %226, align 4
  br label %232

232:                                              ; preds = %218, %220
  %233 = getelementptr i32, ptr %111, i64 %183
  %234 = getelementptr i8, ptr %233, i64 -4
  %235 = load i32, ptr %234, align 4
  %236 = icmp eq i32 %235, 0
  br i1 %236, label %242, label %252

237:                                              ; preds = %242
  %238 = getelementptr i32, ptr %111, i64 %244
  %239 = getelementptr i8, ptr %238, i64 -4
  %240 = load i32, ptr %239, align 4
  %241 = icmp eq i32 %240, 0
  br i1 %241, label %242, label %251

242:                                              ; preds = %232, %237
  %243 = phi i64 [ %244, %237 ], [ %183, %232 ]
  %244 = add nsw i64 %243, -1
  %245 = icmp sgt i64 %243, 1
  br i1 %245, label %237, label %248

246:                                              ; preds = %181
  %247 = icmp eq i64 %183, 0
  br i1 %247, label %249, label %252

248:                                              ; preds = %242
  store i64 %244, ptr %102, align 8
  br label %249

249:                                              ; preds = %248, %246
  %250 = phi i64 [ %182, %246 ], [ %244, %248 ]
  store i32 0, ptr %101, align 8
  br label %252

251:                                              ; preds = %237
  store i64 %244, ptr %102, align 8
  br label %252

252:                                              ; preds = %251, %232, %246, %249
  %253 = phi i64 [ %250, %249 ], [ %182, %246 ], [ %182, %232 ], [ %244, %251 ]
  %254 = phi i64 [ 0, %249 ], [ %183, %246 ], [ %183, %232 ], [ %244, %251 ]
  %255 = add nuw nsw i32 %184, 1
  br label %181

256:                                              ; preds = %186, %335
  %257 = phi i64 [ %336, %335 ], [ %182, %186 ]
  %258 = phi i64 [ %337, %335 ], [ %182, %186 ]
  %259 = phi i32 [ %338, %335 ], [ 0, %186 ]
  %260 = icmp sgt i64 %258, 0
  br i1 %260, label %261, label %329

261:                                              ; preds = %256
  %262 = and i64 %258, 1
  %263 = icmp eq i64 %258, 1
  br i1 %263, label %288, label %264

264:                                              ; preds = %261
  %265 = and i64 %258, 9223372036854775806
  br label %266

266:                                              ; preds = %266, %264
  %267 = phi i64 [ 0, %264 ], [ %283, %266 ]
  %268 = phi i64 [ %258, %264 ], [ %277, %266 ]
  %269 = phi i64 [ 0, %264 ], [ %284, %266 ]
  %270 = shl nuw nsw i64 %267, 32
  %271 = getelementptr i32, ptr %111, i64 %268
  %272 = getelementptr i8, ptr %271, i64 -4
  %273 = load i32, ptr %272, align 4
  %274 = zext i32 %273 to i64
  %275 = or disjoint i64 %270, %274
  %276 = urem i64 %275, 1220703125
  %277 = add nsw i64 %268, -2
  %278 = shl nuw nsw i64 %276, 32
  %279 = getelementptr inbounds nuw i32, ptr %111, i64 %277
  %280 = load i32, ptr %279, align 4
  %281 = zext i32 %280 to i64
  %282 = or disjoint i64 %278, %281
  %283 = urem i64 %282, 1220703125
  %284 = add i64 %269, 2
  %285 = icmp eq i64 %284, %265
  br i1 %285, label %286, label %266

286:                                              ; preds = %266
  %287 = icmp eq i64 %262, 0
  br i1 %287, label %299, label %288

288:                                              ; preds = %286, %261
  %289 = phi i64 [ 0, %261 ], [ %283, %286 ]
  %290 = phi i64 [ %258, %261 ], [ %277, %286 ]
  %291 = icmp ne i64 %262, 0
  tail call void @llvm.assume(i1 %291)
  %292 = shl nuw nsw i64 %289, 32
  %293 = getelementptr i32, ptr %111, i64 %290
  %294 = getelementptr i8, ptr %293, i64 -4
  %295 = load i32, ptr %294, align 4
  %296 = zext i32 %295 to i64
  %297 = or disjoint i64 %292, %296
  %298 = urem i64 %297, 1220703125
  br label %299

299:                                              ; preds = %286, %288
  %300 = phi i64 [ %283, %286 ], [ %298, %288 ]
  %301 = icmp eq i64 %300, 0
  br i1 %301, label %302, label %339

302:                                              ; preds = %299, %302
  %303 = phi i64 [ %313, %302 ], [ 0, %299 ]
  %304 = phi i64 [ %305, %302 ], [ %258, %299 ]
  %305 = add nsw i64 %304, -1
  %306 = shl nuw nsw i64 %303, 32
  %307 = getelementptr inbounds nuw i32, ptr %111, i64 %305
  %308 = load i32, ptr %307, align 4
  %309 = zext i32 %308 to i64
  %310 = or disjoint i64 %306, %309
  %311 = udiv i64 %310, 1220703125
  %312 = trunc nuw i64 %311 to i32
  store i32 %312, ptr %307, align 4
  %313 = urem i64 %310, 1220703125
  %314 = icmp ugt i64 %304, 1
  br i1 %314, label %302, label %315

315:                                              ; preds = %302
  %316 = getelementptr i32, ptr %111, i64 %258
  %317 = getelementptr i8, ptr %316, i64 -4
  %318 = load i32, ptr %317, align 4
  %319 = icmp eq i32 %318, 0
  br i1 %319, label %325, label %335

320:                                              ; preds = %325
  %321 = getelementptr i32, ptr %111, i64 %327
  %322 = getelementptr i8, ptr %321, i64 -4
  %323 = load i32, ptr %322, align 4
  %324 = icmp eq i32 %323, 0
  br i1 %324, label %325, label %334

325:                                              ; preds = %315, %320
  %326 = phi i64 [ %327, %320 ], [ %258, %315 ]
  %327 = add nsw i64 %326, -1
  %328 = icmp sgt i64 %326, 1
  br i1 %328, label %320, label %331

329:                                              ; preds = %256
  %330 = icmp eq i64 %258, 0
  br i1 %330, label %332, label %335

331:                                              ; preds = %325
  store i64 %327, ptr %102, align 8
  br label %332

332:                                              ; preds = %331, %329
  %333 = phi i64 [ %257, %329 ], [ %327, %331 ]
  store i32 0, ptr %101, align 8
  br label %335

334:                                              ; preds = %320
  store i64 %327, ptr %102, align 8
  br label %335

335:                                              ; preds = %334, %315, %329, %332
  %336 = phi i64 [ %333, %332 ], [ %257, %329 ], [ %257, %315 ], [ %327, %334 ]
  %337 = phi i64 [ 0, %332 ], [ %258, %329 ], [ %258, %315 ], [ %327, %334 ]
  %338 = add nuw nsw i32 %259, 13
  br label %256

339:                                              ; preds = %299, %409
  %340 = phi i64 [ %410, %409 ], [ %257, %299 ]
  %341 = phi i32 [ %411, %409 ], [ %259, %299 ]
  %342 = icmp sgt i64 %340, 0
  br i1 %342, label %343, label %406

343:                                              ; preds = %339
  %344 = and i64 %340, 1
  %345 = icmp eq i64 %340, 1
  br i1 %345, label %370, label %346

346:                                              ; preds = %343
  %347 = and i64 %340, 9223372036854775806
  br label %348

348:                                              ; preds = %348, %346
  %349 = phi i64 [ 0, %346 ], [ %365, %348 ]
  %350 = phi i64 [ %340, %346 ], [ %359, %348 ]
  %351 = phi i64 [ 0, %346 ], [ %366, %348 ]
  %352 = shl nuw nsw i64 %349, 32
  %353 = getelementptr i32, ptr %111, i64 %350
  %354 = getelementptr i8, ptr %353, i64 -4
  %355 = load i32, ptr %354, align 4
  %356 = zext i32 %355 to i64
  %357 = or disjoint i64 %352, %356
  %358 = urem i64 %357, 5
  %359 = add nsw i64 %350, -2
  %360 = shl nuw nsw i64 %358, 32
  %361 = getelementptr inbounds nuw i32, ptr %111, i64 %359
  %362 = load i32, ptr %361, align 4
  %363 = zext i32 %362 to i64
  %364 = or disjoint i64 %360, %363
  %365 = urem i64 %364, 5
  %366 = add i64 %351, 2
  %367 = icmp eq i64 %366, %347
  br i1 %367, label %368, label %348

368:                                              ; preds = %348
  %369 = icmp eq i64 %344, 0
  br i1 %369, label %381, label %370

370:                                              ; preds = %368, %343
  %371 = phi i64 [ 0, %343 ], [ %365, %368 ]
  %372 = phi i64 [ %340, %343 ], [ %359, %368 ]
  %373 = icmp ne i64 %344, 0
  tail call void @llvm.assume(i1 %373)
  %374 = shl nuw nsw i64 %371, 32
  %375 = getelementptr i32, ptr %111, i64 %372
  %376 = getelementptr i8, ptr %375, i64 -4
  %377 = load i32, ptr %376, align 4
  %378 = zext i32 %377 to i64
  %379 = or disjoint i64 %374, %378
  %380 = urem i64 %379, 5
  br label %381

381:                                              ; preds = %368, %370
  %382 = phi i64 [ %365, %368 ], [ %380, %370 ]
  %383 = icmp eq i64 %382, 0
  br i1 %383, label %384, label %412

384:                                              ; preds = %381, %384
  %385 = phi i64 [ %395, %384 ], [ 0, %381 ]
  %386 = phi i64 [ %387, %384 ], [ %340, %381 ]
  %387 = add nsw i64 %386, -1
  %388 = shl nuw nsw i64 %385, 32
  %389 = getelementptr inbounds nuw i32, ptr %111, i64 %387
  %390 = load i32, ptr %389, align 4
  %391 = zext i32 %390 to i64
  %392 = or disjoint i64 %388, %391
  %393 = udiv i64 %392, 5
  %394 = trunc nuw i64 %393 to i32
  store i32 %394, ptr %389, align 4
  %395 = urem i64 %392, 5
  %396 = icmp ugt i64 %386, 1
  br i1 %396, label %384, label %397

397:                                              ; preds = %384, %403
  %398 = phi i64 [ %404, %403 ], [ %340, %384 ]
  %399 = getelementptr i32, ptr %111, i64 %398
  %400 = getelementptr i8, ptr %399, i64 -4
  %401 = load i32, ptr %400, align 4
  %402 = icmp eq i32 %401, 0
  br i1 %402, label %403, label %409

403:                                              ; preds = %397
  %404 = add nsw i64 %398, -1
  store i64 %404, ptr %102, align 8
  %405 = icmp sgt i64 %398, 1
  br i1 %405, label %397, label %408

406:                                              ; preds = %339
  %407 = icmp eq i64 %340, 0
  br i1 %407, label %408, label %409

408:                                              ; preds = %403, %406
  store i32 0, ptr %101, align 8
  br label %409

409:                                              ; preds = %397, %406, %408
  %410 = phi i64 [ 0, %408 ], [ %340, %406 ], [ %398, %397 ]
  %411 = add nuw nsw i32 %341, 1
  br label %339

412:                                              ; preds = %381
  %413 = tail call i32 @__bi_cmp(ptr noundef nonnull %101, ptr noundef %8)
  %414 = icmp eq i32 %413, 0
  br i1 %414, label %415, label %418

415:                                              ; preds = %412
  %416 = tail call i32 @llvm.umax.i32(i32 %184, i32 %341)
  %417 = tail call i32 @llvm.umax.i32(i32 %416, i32 6)
  br label %418

418:                                              ; preds = %415, %412
  %419 = phi i32 [ %417, %415 ], [ 6, %412 ]
  %420 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %421 = tail call ptr @__bi_from_u64(i64 noundef 10)
  br label %422

422:                                              ; preds = %418, %434
  %423 = phi i32 [ %432, %434 ], [ %419, %418 ]
  %424 = phi ptr [ %435, %434 ], [ %421, %418 ]
  %425 = phi ptr [ %431, %434 ], [ %420, %418 ]
  %426 = and i32 %423, 1
  %427 = icmp eq i32 %426, 0
  br i1 %427, label %430, label %428

428:                                              ; preds = %422
  %429 = tail call ptr @__bi_mul(ptr noundef %425, ptr noundef %424)
  br label %430

430:                                              ; preds = %428, %422
  %431 = phi ptr [ %429, %428 ], [ %425, %422 ]
  %432 = lshr i32 %423, 1
  %433 = icmp eq i32 %432, 0
  br i1 %433, label %436, label %434

434:                                              ; preds = %430
  %435 = tail call ptr @__bi_mul(ptr noundef %424, ptr noundef %424)
  br label %422

436:                                              ; preds = %430
  %437 = tail call ptr @__bi_mul(ptr noundef %100, ptr noundef %431)
  %438 = tail call ptr @__bi_div(ptr noundef %437, ptr noundef %99)
  br label %439

439:                                              ; preds = %54, %2, %436
  %440 = phi ptr [ %7, %2 ], [ %438, %436 ], [ %7, %54 ]
  %441 = phi i32 [ 0, %2 ], [ %419, %436 ], [ 0, %54 ]
  %442 = tail call ptr @malloc(i64 noundef 32)
  %443 = tail call i32 @__bi_iszero(ptr noundef %440)
  %444 = icmp eq i32 %443, 0
  %445 = zext i1 %444 to i128
  store i128 %445, ptr %442, align 16
  %446 = getelementptr inbounds nuw i8, ptr %442, i64 16
  store ptr %440, ptr %446, align 16
  %447 = getelementptr inbounds nuw i8, ptr %442, i64 24
  store i32 %441, ptr %447, align 8
  ret ptr %442
}

define dso_local ptr @__dec_pow(ptr noundef readonly %0, i64 noundef %1) local_unnamed_addr {
  %3 = icmp eq i64 %1, 0
  br i1 %3, label %4, label %12

4:                                                ; preds = %2
  %5 = tail call ptr @__bi_from_i128(i128 noundef 1)
  %6 = tail call ptr @malloc(i64 noundef 32)
  %7 = tail call i32 @__bi_iszero(ptr noundef %5)
  %8 = icmp eq i32 %7, 0
  %9 = zext i1 %8 to i128
  store i128 %9, ptr %6, align 16
  %10 = getelementptr inbounds nuw i8, ptr %6, i64 16
  store ptr %5, ptr %10, align 16
  %11 = getelementptr inbounds nuw i8, ptr %6, i64 24
  store i32 0, ptr %11, align 8
  br label %21

12:                                               ; preds = %2
  %13 = icmp slt i64 %1, 0
  %14 = tail call ptr @__bi_from_i128(i128 noundef 1)
  %15 = tail call ptr @malloc(i64 noundef 32)
  %16 = tail call i32 @__bi_iszero(ptr noundef %14)
  %17 = icmp eq i32 %16, 0
  %18 = zext i1 %17 to i128
  store i128 %18, ptr %15, align 16
  %19 = getelementptr inbounds nuw i8, ptr %15, i64 16
  store ptr %14, ptr %19, align 16
  %20 = getelementptr inbounds nuw i8, ptr %15, i64 24
  store i32 0, ptr %20, align 8
  br i1 %13, label %23, label %27

21:                                               ; preds = %4, %50, %23
  %22 = phi ptr [ %26, %23 ], [ %6, %4 ], [ %51, %50 ]
  ret ptr %22

23:                                               ; preds = %12
  %24 = sub nsw i64 0, %1
  %25 = tail call ptr @__dec_pow(ptr noundef %0, i64 noundef %24)
  %26 = tail call ptr @__dec_div(ptr noundef nonnull %15, ptr noundef %25)
  br label %21

27:                                               ; preds = %12, %54
  %28 = phi i64 [ %52, %54 ], [ %1, %12 ]
  %29 = phi ptr [ %61, %54 ], [ %0, %12 ]
  %30 = phi ptr [ %51, %54 ], [ %15, %12 ]
  %31 = and i64 %28, 1
  %32 = icmp eq i64 %31, 0
  br i1 %32, label %50, label %33

33:                                               ; preds = %27
  %34 = getelementptr inbounds nuw i8, ptr %30, i64 16
  %35 = load ptr, ptr %34, align 16
  %36 = getelementptr inbounds nuw i8, ptr %29, i64 16
  %37 = load ptr, ptr %36, align 16
  %38 = tail call ptr @__bi_mul(ptr noundef %35, ptr noundef %37)
  %39 = getelementptr inbounds nuw i8, ptr %30, i64 24
  %40 = load i32, ptr %39, align 8
  %41 = getelementptr inbounds nuw i8, ptr %29, i64 24
  %42 = load i32, ptr %41, align 8
  %43 = add nsw i32 %42, %40
  %44 = tail call ptr @malloc(i64 noundef 32)
  %45 = tail call i32 @__bi_iszero(ptr noundef %38)
  %46 = icmp eq i32 %45, 0
  %47 = zext i1 %46 to i128
  store i128 %47, ptr %44, align 16
  %48 = getelementptr inbounds nuw i8, ptr %44, i64 16
  store ptr %38, ptr %48, align 16
  %49 = getelementptr inbounds nuw i8, ptr %44, i64 24
  store i32 %43, ptr %49, align 8
  br label %50

50:                                               ; preds = %33, %27
  %51 = phi ptr [ %44, %33 ], [ %30, %27 ]
  %52 = lshr i64 %28, 1
  %53 = icmp eq i64 %52, 0
  br i1 %53, label %21, label %54

54:                                               ; preds = %50
  %55 = getelementptr inbounds nuw i8, ptr %29, i64 16
  %56 = load ptr, ptr %55, align 16
  %57 = tail call ptr @__bi_mul(ptr noundef %56, ptr noundef %56)
  %58 = getelementptr inbounds nuw i8, ptr %29, i64 24
  %59 = load i32, ptr %58, align 8
  %60 = shl nsw i32 %59, 1
  %61 = tail call ptr @malloc(i64 noundef 32)
  %62 = tail call i32 @__bi_iszero(ptr noundef %57)
  %63 = icmp eq i32 %62, 0
  %64 = zext i1 %63 to i128
  store i128 %64, ptr %61, align 16
  %65 = getelementptr inbounds nuw i8, ptr %61, i64 16
  store ptr %57, ptr %65, align 16
  %66 = getelementptr inbounds nuw i8, ptr %61, i64 24
  store i32 %60, ptr %66, align 8
  br label %27
}

define dso_local ptr @__dec_bipow(ptr noundef %0, i64 noundef %1) local_unnamed_addr {
  %3 = icmp slt i64 %1, 0
  br i1 %3, label %4, label %6

4:                                                ; preds = %2
  %5 = tail call ptr @__bi_from_u64(i64 noundef 0)
  br label %23

6:                                                ; preds = %2
  %7 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %8 = icmp eq i64 %1, 0
  br i1 %8, label %23, label %9

9:                                                ; preds = %6, %21
  %10 = phi i64 [ %19, %21 ], [ %1, %6 ]
  %11 = phi ptr [ %22, %21 ], [ %0, %6 ]
  %12 = phi ptr [ %18, %21 ], [ %7, %6 ]
  %13 = and i64 %10, 1
  %14 = icmp eq i64 %13, 0
  br i1 %14, label %17, label %15

15:                                               ; preds = %9
  %16 = tail call ptr @__bi_mul(ptr noundef %12, ptr noundef %11)
  br label %17

17:                                               ; preds = %15, %9
  %18 = phi ptr [ %16, %15 ], [ %12, %9 ]
  %19 = lshr i64 %10, 1
  %20 = icmp eq i64 %19, 0
  br i1 %20, label %23, label %21

21:                                               ; preds = %17
  %22 = tail call ptr @__bi_mul(ptr noundef %11, ptr noundef %11)
  br label %9

23:                                               ; preds = %17, %6, %4
  %24 = phi ptr [ %5, %4 ], [ %7, %6 ], [ %18, %17 ]
  ret ptr %24
}

define dso_local ptr @__dec_tostr(ptr noundef readonly %0) local_unnamed_addr {
  %2 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %3 = load ptr, ptr %2, align 16
  %4 = tail call ptr @__bi_tostr(ptr noundef %3)
  %5 = ptrtoint ptr %4 to i64
  %6 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %7 = load i32, ptr %6, align 8
  %8 = icmp slt i32 %7, 1
  br i1 %8, label %243, label %9

9:                                                ; preds = %1
  %10 = tail call i64 @strlen(ptr noundef %4)
  %11 = load i8, ptr %4, align 1
  %12 = icmp eq i8 %11, 45
  %13 = zext i1 %12 to i64
  %14 = sub i64 %10, %13
  %15 = zext i32 %7 to i64
  %16 = icmp ugt i64 %14, %15
  br i1 %16, label %115, label %17

17:                                               ; preds = %9
  %18 = zext i1 %12 to i32
  %19 = sub nuw i64 %15, %14
  %20 = add nuw i32 %7, 2
  %21 = add nuw i32 %20, %18
  %22 = zext i32 %21 to i64
  %23 = add nuw nsw i64 %22, 1
  %24 = tail call ptr @malloc(i64 noundef %23)
  %25 = ptrtoint ptr %24 to i64
  br i1 %12, label %26, label %27

26:                                               ; preds = %17
  store i8 45, ptr %24, align 1
  br label %27

27:                                               ; preds = %26, %17
  %28 = phi i64 [ 1, %26 ], [ 0, %17 ]
  %29 = getelementptr inbounds nuw i8, ptr %24, i64 %28
  store i8 48, ptr %29, align 1
  %30 = or disjoint i64 %28, 2
  %31 = getelementptr inbounds nuw i8, ptr %29, i64 1
  store i8 46, ptr %31, align 1
  %32 = icmp eq i64 %14, %15
  br i1 %32, label %68, label %33

33:                                               ; preds = %27
  %34 = add nuw nsw i64 %28, %19
  %35 = add nuw nsw i64 %34, 2
  %36 = icmp ult i64 %19, 8
  br i1 %36, label %66, label %37

37:                                               ; preds = %33
  %38 = icmp ult i64 %19, 32
  br i1 %38, label %54, label %39

39:                                               ; preds = %37
  %40 = and i64 %19, 24
  %41 = and i64 %19, 2147483616
  %42 = getelementptr inbounds nuw i8, ptr %24, i64 %30
  br label %43

43:                                               ; preds = %43, %39
  %44 = phi i64 [ 0, %39 ], [ %47, %43 ]
  %45 = getelementptr inbounds nuw i8, ptr %42, i64 %44
  %46 = getelementptr inbounds nuw i8, ptr %45, i64 16
  store <16 x i8> splat (i8 48), ptr %45, align 1
  store <16 x i8> splat (i8 48), ptr %46, align 1
  %47 = add nuw i64 %44, 32
  %48 = icmp eq i64 %47, %41
  br i1 %48, label %49, label %43

49:                                               ; preds = %43
  %50 = icmp eq i64 %19, %41
  br i1 %50, label %68, label %51

51:                                               ; preds = %49
  %52 = or disjoint i64 %30, %41
  %53 = icmp eq i64 %40, 0
  br i1 %53, label %66, label %54

54:                                               ; preds = %37, %51
  %55 = phi i64 [ %41, %51 ], [ 0, %37 ]
  %56 = and i64 %19, 2147483640
  %57 = or disjoint i64 %30, %56
  %58 = getelementptr inbounds nuw i8, ptr %24, i64 %30
  br label %59

59:                                               ; preds = %59, %54
  %60 = phi i64 [ %55, %54 ], [ %62, %59 ]
  %61 = getelementptr inbounds nuw i8, ptr %58, i64 %60
  store <8 x i8> splat (i8 48), ptr %61, align 1
  %62 = add nuw i64 %60, 8
  %63 = icmp eq i64 %62, %56
  br i1 %63, label %64, label %59

64:                                               ; preds = %59
  %65 = icmp eq i64 %19, %56
  br i1 %65, label %68, label %66

66:                                               ; preds = %33, %51, %64
  %67 = phi i64 [ %30, %33 ], [ %52, %51 ], [ %57, %64 ]
  br label %98

68:                                               ; preds = %98, %49, %64, %27
  %69 = phi i64 [ %30, %27 ], [ %35, %49 ], [ %35, %64 ], [ %35, %98 ]
  %70 = icmp eq i64 %10, %13
  br i1 %70, label %112, label %71

71:                                               ; preds = %68
  %72 = getelementptr inbounds nuw i8, ptr %4, i64 %13
  %73 = icmp ult i64 %14, 32
  br i1 %73, label %95, label %74

74:                                               ; preds = %71
  %75 = add i64 %69, %25
  %76 = add i64 %5, %13
  %77 = sub i64 %75, %76
  %78 = icmp ult i64 %77, 32
  br i1 %78, label %95, label %79

79:                                               ; preds = %74
  %80 = and i64 %14, -32
  %81 = add i64 %69, %80
  %82 = getelementptr i8, ptr %24, i64 %69
  br label %83

83:                                               ; preds = %83, %79
  %84 = phi i64 [ 0, %79 ], [ %91, %83 ]
  %85 = getelementptr inbounds nuw i8, ptr %72, i64 %84
  %86 = getelementptr inbounds nuw i8, ptr %85, i64 16
  %87 = load <16 x i8>, ptr %85, align 1
  %88 = load <16 x i8>, ptr %86, align 1
  %89 = getelementptr i8, ptr %82, i64 %84
  %90 = getelementptr inbounds nuw i8, ptr %89, i64 16
  store <16 x i8> %87, ptr %89, align 1
  store <16 x i8> %88, ptr %90, align 1
  %91 = add nuw i64 %84, 32
  %92 = icmp eq i64 %91, %80
  br i1 %92, label %93, label %83

93:                                               ; preds = %83
  %94 = icmp eq i64 %14, %80
  br i1 %94, label %112, label %95

95:                                               ; preds = %74, %71, %93
  %96 = phi i64 [ 0, %74 ], [ 0, %71 ], [ %80, %93 ]
  %97 = phi i64 [ %69, %74 ], [ %69, %71 ], [ %81, %93 ]
  br label %103

98:                                               ; preds = %66, %98
  %99 = phi i64 [ %100, %98 ], [ %67, %66 ]
  %100 = add i64 %99, 1
  %101 = getelementptr inbounds nuw i8, ptr %24, i64 %99
  store i8 48, ptr %101, align 1
  %102 = icmp eq i64 %100, %35
  br i1 %102, label %68, label %98

103:                                              ; preds = %95, %103
  %104 = phi i64 [ %110, %103 ], [ %96, %95 ]
  %105 = phi i64 [ %108, %103 ], [ %97, %95 ]
  %106 = getelementptr inbounds nuw i8, ptr %72, i64 %104
  %107 = load i8, ptr %106, align 1
  %108 = add i64 %105, 1
  %109 = getelementptr inbounds nuw i8, ptr %24, i64 %105
  store i8 %107, ptr %109, align 1
  %110 = add nuw nsw i64 %104, 1
  %111 = icmp eq i64 %110, %14
  br i1 %111, label %112, label %103

112:                                              ; preds = %103, %93, %68
  %113 = phi i64 [ %69, %68 ], [ %81, %93 ], [ %108, %103 ]
  %114 = getelementptr inbounds nuw i8, ptr %24, i64 %113
  store i8 0, ptr %114, align 1
  br label %241

115:                                              ; preds = %9
  %116 = sub nuw i64 %14, %15
  %117 = add nuw nsw i64 %15, 2
  %118 = add nuw nsw i64 %117, %13
  %119 = add i64 %118, %116
  %120 = tail call ptr @malloc(i64 noundef %119)
  %121 = ptrtoint ptr %120 to i64
  br i1 %12, label %122, label %123

122:                                              ; preds = %115
  store i8 45, ptr %120, align 1
  br label %123

123:                                              ; preds = %122, %115
  %124 = phi i64 [ 1, %122 ], [ 0, %115 ]
  %125 = icmp eq i64 %14, %15
  br i1 %125, label %162, label %126

126:                                              ; preds = %123
  %127 = getelementptr i8, ptr %4, i64 %13
  %128 = icmp ult i64 %116, 32
  br i1 %128, label %150, label %129

129:                                              ; preds = %126
  %130 = add i64 %124, %121
  %131 = add i64 %5, %13
  %132 = sub i64 %130, %131
  %133 = icmp ult i64 %132, 32
  br i1 %133, label %150, label %134

134:                                              ; preds = %129
  %135 = and i64 %116, -32
  %136 = or disjoint i64 %124, %135
  %137 = getelementptr inbounds nuw i8, ptr %120, i64 %124
  br label %138

138:                                              ; preds = %138, %134
  %139 = phi i64 [ 0, %134 ], [ %146, %138 ]
  %140 = getelementptr i8, ptr %127, i64 %139
  %141 = getelementptr i8, ptr %140, i64 16
  %142 = load <16 x i8>, ptr %140, align 1
  %143 = load <16 x i8>, ptr %141, align 1
  %144 = getelementptr inbounds nuw i8, ptr %137, i64 %139
  %145 = getelementptr inbounds nuw i8, ptr %144, i64 16
  store <16 x i8> %142, ptr %144, align 1
  store <16 x i8> %143, ptr %145, align 1
  %146 = add nuw i64 %139, 32
  %147 = icmp eq i64 %146, %135
  br i1 %147, label %148, label %138

148:                                              ; preds = %138
  %149 = icmp eq i64 %116, %135
  br i1 %149, label %162, label %150

150:                                              ; preds = %129, %126, %148
  %151 = phi i64 [ 0, %129 ], [ 0, %126 ], [ %135, %148 ]
  %152 = phi i64 [ %124, %129 ], [ %124, %126 ], [ %136, %148 ]
  br label %153

153:                                              ; preds = %150, %153
  %154 = phi i64 [ %160, %153 ], [ %151, %150 ]
  %155 = phi i64 [ %158, %153 ], [ %152, %150 ]
  %156 = getelementptr i8, ptr %127, i64 %154
  %157 = load i8, ptr %156, align 1
  %158 = add i64 %155, 1
  %159 = getelementptr inbounds nuw i8, ptr %120, i64 %155
  store i8 %157, ptr %159, align 1
  %160 = add nuw i64 %154, 1
  %161 = icmp eq i64 %160, %116
  br i1 %161, label %162, label %153

162:                                              ; preds = %153, %148, %123
  %163 = phi i64 [ %124, %123 ], [ %136, %148 ], [ %158, %153 ]
  %164 = getelementptr inbounds nuw i8, ptr %120, i64 %163
  store i8 46, ptr %164, align 1
  %165 = getelementptr i8, ptr %4, i64 %13
  %166 = getelementptr i8, ptr %165, i64 %116
  %167 = add i64 %163, 1
  %168 = icmp ult i32 %7, 32
  br i1 %168, label %192, label %169

169:                                              ; preds = %162
  %170 = add i64 %163, %121
  %171 = add i64 %170, %15
  %172 = add i64 %171, 1
  %173 = add i64 %10, %5
  %174 = sub i64 %172, %173
  %175 = icmp ult i64 %174, 32
  br i1 %175, label %192, label %176

176:                                              ; preds = %169
  %177 = and i64 %15, 2147483616
  %178 = add i64 %167, %177
  %179 = getelementptr i8, ptr %120, i64 %167
  br label %180

180:                                              ; preds = %180, %176
  %181 = phi i64 [ 0, %176 ], [ %188, %180 ]
  %182 = getelementptr i8, ptr %166, i64 %181
  %183 = getelementptr i8, ptr %182, i64 16
  %184 = load <16 x i8>, ptr %182, align 1
  %185 = load <16 x i8>, ptr %183, align 1
  %186 = getelementptr i8, ptr %179, i64 %181
  %187 = getelementptr inbounds nuw i8, ptr %186, i64 16
  store <16 x i8> %184, ptr %186, align 1
  store <16 x i8> %185, ptr %187, align 1
  %188 = add nuw i64 %181, 32
  %189 = icmp eq i64 %188, %177
  br i1 %189, label %190, label %180

190:                                              ; preds = %180
  %191 = icmp eq i64 %177, %15
  br i1 %191, label %238, label %192

192:                                              ; preds = %169, %162, %190
  %193 = phi i64 [ %167, %169 ], [ %167, %162 ], [ %178, %190 ]
  %194 = phi i64 [ 0, %169 ], [ 0, %162 ], [ %177, %190 ]
  %195 = and i64 %15, 3
  %196 = icmp eq i64 %195, 0
  br i1 %196, label %208, label %197

197:                                              ; preds = %192, %197
  %198 = phi i64 [ %205, %197 ], [ %193, %192 ]
  %199 = phi i64 [ %204, %197 ], [ %194, %192 ]
  %200 = phi i64 [ %206, %197 ], [ 0, %192 ]
  %201 = getelementptr i8, ptr %166, i64 %199
  %202 = load i8, ptr %201, align 1
  %203 = getelementptr inbounds nuw i8, ptr %120, i64 %198
  store i8 %202, ptr %203, align 1
  %204 = add nuw nsw i64 %199, 1
  %205 = add i64 %198, 1
  %206 = add i64 %200, 1
  %207 = icmp eq i64 %206, %195
  br i1 %207, label %208, label %197

208:                                              ; preds = %197, %192
  %209 = phi i64 [ poison, %192 ], [ %205, %197 ]
  %210 = phi i64 [ %193, %192 ], [ %205, %197 ]
  %211 = phi i64 [ %194, %192 ], [ %204, %197 ]
  %212 = sub nsw i64 %194, %15
  %213 = icmp ugt i64 %212, -4
  br i1 %213, label %238, label %214

214:                                              ; preds = %208, %214
  %215 = phi i64 [ %236, %214 ], [ %210, %208 ]
  %216 = phi i64 [ %235, %214 ], [ %211, %208 ]
  %217 = getelementptr i8, ptr %166, i64 %216
  %218 = load i8, ptr %217, align 1
  %219 = getelementptr inbounds nuw i8, ptr %120, i64 %215
  store i8 %218, ptr %219, align 1
  %220 = getelementptr i8, ptr %166, i64 %216
  %221 = getelementptr i8, ptr %220, i64 1
  %222 = load i8, ptr %221, align 1
  %223 = getelementptr i8, ptr %120, i64 %215
  %224 = getelementptr i8, ptr %223, i64 1
  store i8 %222, ptr %224, align 1
  %225 = getelementptr i8, ptr %166, i64 %216
  %226 = getelementptr i8, ptr %225, i64 2
  %227 = load i8, ptr %226, align 1
  %228 = getelementptr i8, ptr %120, i64 %215
  %229 = getelementptr i8, ptr %228, i64 2
  store i8 %227, ptr %229, align 1
  %230 = getelementptr i8, ptr %166, i64 %216
  %231 = getelementptr i8, ptr %230, i64 3
  %232 = load i8, ptr %231, align 1
  %233 = getelementptr i8, ptr %120, i64 %215
  %234 = getelementptr i8, ptr %233, i64 3
  store i8 %232, ptr %234, align 1
  %235 = add nuw nsw i64 %216, 4
  %236 = add i64 %215, 4
  %237 = icmp eq i64 %235, %15
  br i1 %237, label %238, label %214

238:                                              ; preds = %208, %214, %190
  %239 = phi i64 [ %178, %190 ], [ %209, %208 ], [ %236, %214 ]
  %240 = getelementptr inbounds nuw i8, ptr %120, i64 %239
  store i8 0, ptr %240, align 1
  br label %241

241:                                              ; preds = %238, %112
  %242 = phi ptr [ %24, %112 ], [ %120, %238 ]
  tail call void @free(ptr noundef nonnull %4)
  br label %243

243:                                              ; preds = %1, %241
  %244 = phi ptr [ %242, %241 ], [ %4, %1 ]
  ret ptr %244
}

define dso_local void @__dec_print(ptr noundef readonly %0) local_unnamed_addr {
  %2 = tail call ptr @__dec_tostr(ptr noundef %0)
  %3 = tail call i32 (ptr, ...) @printf(ptr noundef nonnull @.str.1, ptr noundef %2)
  tail call void @free(ptr noundef %2)
  ret void
}

define dso_local i128 @__dec_to_i128(ptr noundef readonly %0) local_unnamed_addr {
  %2 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %3 = load i32, ptr %2, align 8
  %4 = icmp slt i32 %3, 1
  %5 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %6 = load ptr, ptr %5, align 16
  br i1 %4, label %26, label %7

7:                                                ; preds = %1
  %8 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %9 = tail call ptr @__bi_from_u64(i64 noundef 10)
  br label %10

10:                                               ; preds = %7, %22
  %11 = phi i32 [ %20, %22 ], [ %3, %7 ]
  %12 = phi ptr [ %23, %22 ], [ %9, %7 ]
  %13 = phi ptr [ %19, %22 ], [ %8, %7 ]
  %14 = and i32 %11, 1
  %15 = icmp eq i32 %14, 0
  br i1 %15, label %18, label %16

16:                                               ; preds = %10
  %17 = tail call ptr @__bi_mul(ptr noundef %13, ptr noundef %12)
  br label %18

18:                                               ; preds = %16, %10
  %19 = phi ptr [ %17, %16 ], [ %13, %10 ]
  %20 = lshr i32 %11, 1
  %21 = icmp eq i32 %20, 0
  br i1 %21, label %24, label %22

22:                                               ; preds = %18
  %23 = tail call ptr @__bi_mul(ptr noundef %12, ptr noundef %12)
  br label %10

24:                                               ; preds = %18
  %25 = tail call ptr @__bi_div(ptr noundef %6, ptr noundef %19)
  br label %26

26:                                               ; preds = %1, %24
  %27 = phi ptr [ %25, %24 ], [ %6, %1 ]
  %28 = tail call i128 @__bi_to_i128(ptr noundef %27)
  ret i128 %28
}

define dso_local ptr @__dec_to_bi(ptr noundef readonly %0) local_unnamed_addr {
  %2 = getelementptr inbounds nuw i8, ptr %0, i64 24
  %3 = load i32, ptr %2, align 8
  %4 = icmp slt i32 %3, 1
  %5 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %6 = load ptr, ptr %5, align 16
  br i1 %4, label %7, label %9

7:                                                ; preds = %1
  %8 = tail call ptr @__bi_copy(ptr noundef %6)
  br label %28

9:                                                ; preds = %1
  %10 = tail call ptr @__bi_from_u64(i64 noundef 1)
  %11 = tail call ptr @__bi_from_u64(i64 noundef 10)
  br label %12

12:                                               ; preds = %9, %24
  %13 = phi i32 [ %22, %24 ], [ %3, %9 ]
  %14 = phi ptr [ %25, %24 ], [ %11, %9 ]
  %15 = phi ptr [ %21, %24 ], [ %10, %9 ]
  %16 = and i32 %13, 1
  %17 = icmp eq i32 %16, 0
  br i1 %17, label %20, label %18

18:                                               ; preds = %12
  %19 = tail call ptr @__bi_mul(ptr noundef %15, ptr noundef %14)
  br label %20

20:                                               ; preds = %18, %12
  %21 = phi ptr [ %19, %18 ], [ %15, %12 ]
  %22 = lshr i32 %13, 1
  %23 = icmp eq i32 %22, 0
  br i1 %23, label %26, label %24

24:                                               ; preds = %20
  %25 = tail call ptr @__bi_mul(ptr noundef %14, ptr noundef %14)
  br label %12

26:                                               ; preds = %20
  %27 = tail call ptr @__bi_div(ptr noundef %6, ptr noundef %21)
  br label %28

28:                                               ; preds = %26, %7
  %29 = phi ptr [ %8, %7 ], [ %27, %26 ]
  ret ptr %29
}

define dso_local double @__dec_to_f64(ptr noundef readonly %0) local_unnamed_addr {
  %2 = tail call ptr @__dec_tostr(ptr noundef %0)
  %3 = tail call double @strtod(ptr noundef %2, ptr noundef null)
  tail call void @free(ptr noundef %2)
  ret double %3
}
