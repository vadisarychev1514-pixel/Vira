; ModuleID = 'bigint.c'




; Function Attrs: nofree nounwind memory(readwrite, argmem: none) uwtable
define dso_local noalias noundef ptr @__bi_from_u64(i64 noundef %0) local_unnamed_addr #0 {
  %2 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  store i32 0, ptr %2, align 8
  %3 = getelementptr inbounds nuw i8, ptr %2, i64 8
  %4 = call noalias dereferenceable_or_null(8) ptr @calloc(i64 noundef 2, i64 noundef 4) #19
  %5 = getelementptr inbounds nuw i8, ptr %2, i64 16
  store ptr %4, ptr %5, align 8
  store i64 0, ptr %3, align 8
  %6 = icmp eq i64 %0, 0
  br i1 %6, label %25, label %7

7:                                                ; preds = %1, %7
  %8 = phi i64 [ %11, %7 ], [ 0, %1 ]
  %9 = phi i64 [ %13, %7 ], [ %0, %1 ]
  %10 = trunc i64 %9 to i32
  %11 = add nuw nsw i64 %8, 1
  %12 = getelementptr inbounds nuw i32, ptr %4, i64 %8
  store i32 %10, ptr %12, align 4
  %13 = lshr i64 %9, 32
  %14 = icmp eq i64 %13, 0
  br i1 %14, label %15, label %7, !llvm.loop !14

15:                                               ; preds = %7
  store i64 %11, ptr %3, align 8
  br label %16

16:                                               ; preds = %15, %22
  %17 = phi i64 [ %23, %22 ], [ %11, %15 ]
  %18 = getelementptr i32, ptr %4, i64 %17
  %19 = getelementptr i8, ptr %18, i64 -4
  %20 = load i32, ptr %19, align 4
  %21 = icmp eq i32 %20, 0
  br i1 %21, label %22, label %26

22:                                               ; preds = %16
  %23 = add nsw i64 %17, -1
  store i64 %23, ptr %3, align 8
  %24 = icmp eq i64 %23, 0
  br i1 %24, label %25, label %16, !llvm.loop !16

25:                                               ; preds = %22, %1
  store i32 0, ptr %2, align 8
  br label %26

26:                                               ; preds = %16, %25
  ret ptr %2
}

; Function Attrs: nofree nounwind memory(readwrite, argmem: none) uwtable
define dso_local noalias noundef ptr @__bi_from_i64(i64 noundef %0) local_unnamed_addr #0 {
  %2 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  %3 = getelementptr inbounds nuw i8, ptr %2, i64 8
  %4 = call noalias dereferenceable_or_null(8) ptr @calloc(i64 noundef 2, i64 noundef 4) #19
  %5 = getelementptr inbounds nuw i8, ptr %2, i64 16
  store ptr %4, ptr %5, align 8
  store i64 0, ptr %3, align 8
  %6 = icmp eq i64 %0, 0
  br i1 %6, label %27, label %7

7:                                                ; preds = %1
  %8 = call i64 @llvm.abs.i64(i64 %0, i1 false)
  br label %9

9:                                                ; preds = %7, %9
  %10 = phi i64 [ %13, %9 ], [ 0, %7 ]
  %11 = phi i64 [ %15, %9 ], [ %8, %7 ]
  %12 = trunc i64 %11 to i32
  %13 = add nuw nsw i64 %10, 1
  %14 = getelementptr inbounds nuw i32, ptr %4, i64 %10
  store i32 %12, ptr %14, align 4
  %15 = lshr i64 %11, 32
  %16 = icmp eq i64 %15, 0
  br i1 %16, label %17, label %9, !llvm.loop !14

17:                                               ; preds = %9
  store i64 %13, ptr %3, align 8
  br label %18

18:                                               ; preds = %17, %24
  %19 = phi i64 [ %25, %24 ], [ %13, %17 ]
  %20 = getelementptr i32, ptr %4, i64 %19
  %21 = getelementptr i8, ptr %20, i64 -4
  %22 = load i32, ptr %21, align 4
  %23 = icmp eq i32 %22, 0
  br i1 %23, label %24, label %27

24:                                               ; preds = %18
  %25 = add nsw i64 %19, -1
  store i64 %25, ptr %3, align 8
  %26 = icmp eq i64 %25, 0
  br i1 %26, label %27, label %18, !llvm.loop !16

27:                                               ; preds = %18, %24, %1
  %28 = phi i32 [ 0, %1 ], [ 0, %24 ], [ 1, %18 ]
  %29 = icmp slt i64 %0, 0
  %30 = select i1 %29, i32 %28, i32 0
  store i32 %30, ptr %2, align 8
  ret ptr %2
}

; Function Attrs: nofree nounwind memory(readwrite, argmem: none) uwtable
define dso_local noalias noundef ptr @__bi_from_i128(i128 noundef %0) local_unnamed_addr #0 {
  %2 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  %3 = getelementptr inbounds nuw i8, ptr %2, i64 8
  %4 = call noalias dereferenceable_or_null(16) ptr @calloc(i64 noundef 4, i64 noundef 4) #19
  %5 = getelementptr inbounds nuw i8, ptr %2, i64 16
  store ptr %4, ptr %5, align 8
  store i64 0, ptr %3, align 8
  %6 = icmp eq i128 %0, 0
  br i1 %6, label %28, label %7

7:                                                ; preds = %1
  %8 = call i128 @llvm.abs.i128(i128 %0, i1 true)
  br label %9

9:                                                ; preds = %7, %9
  %10 = phi i64 [ 0, %7 ], [ %13, %9 ]
  %11 = phi i128 [ %8, %7 ], [ %15, %9 ]
  %12 = trunc i128 %11 to i32
  %13 = add i64 %10, 1
  %14 = getelementptr inbounds nuw i32, ptr %4, i64 %10
  store i32 %12, ptr %14, align 4
  %15 = lshr i128 %11, 32
  %16 = icmp eq i128 %15, 0
  br i1 %16, label %17, label %9, !llvm.loop !17

17:                                               ; preds = %9
  store i64 %13, ptr %3, align 8
  %18 = icmp eq i64 %13, 0
  br i1 %18, label %28, label %19

19:                                               ; preds = %17, %25
  %20 = phi i64 [ %26, %25 ], [ %13, %17 ]
  %21 = getelementptr i32, ptr %4, i64 %20
  %22 = getelementptr i8, ptr %21, i64 -4
  %23 = load i32, ptr %22, align 4
  %24 = icmp eq i32 %23, 0
  br i1 %24, label %25, label %28

25:                                               ; preds = %19
  %26 = add i64 %20, -1
  store i64 %26, ptr %3, align 8
  %27 = icmp eq i64 %26, 0
  br i1 %27, label %28, label %19, !llvm.loop !16

28:                                               ; preds = %19, %25, %17, %1
  %29 = phi i32 [ 0, %17 ], [ 0, %1 ], [ 0, %25 ], [ 1, %19 ]
  %30 = icmp slt i128 %0, 0
  %31 = select i1 %30, i32 %29, i32 0
  store i32 %31, ptr %2, align 8
  ret ptr %2
}

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none) uwtable
define dso_local i128 @__bi_to_i128(ptr noundef readonly %0) local_unnamed_addr #1 {
  %2 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %3 = load i64, ptr %2, align 8
  %4 = trunc i64 %3 to i32
  %5 = icmp sgt i32 %4, 0
  br i1 %5, label %6, label %10

6:                                                ; preds = %1
  %7 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %8 = load ptr, ptr %7, align 8
  %9 = and i64 %3, 2147483647
  br label %16

10:                                               ; preds = %16, %1
  %11 = phi i128 [ 0, %1 ], [ %24, %16 ]
  %12 = load i32, ptr %0, align 8
  %13 = icmp eq i32 %12, 0
  %14 = sub nsw i128 0, %11
  %15 = select i1 %13, i128 %11, i128 %14
  ret i128 %15

16:                                               ; preds = %6, %16
  %17 = phi i64 [ %9, %6 ], [ %19, %16 ]
  %18 = phi i128 [ 0, %6 ], [ %24, %16 ]
  %19 = add nsw i64 %17, -1
  %20 = shl i128 %18, 32
  %21 = getelementptr inbounds nuw i32, ptr %8, i64 %19
  %22 = load i32, ptr %21, align 4
  %23 = zext i32 %22 to i128
  %24 = or disjoint i128 %20, %23
  %25 = icmp ugt i64 %17, 1
  br i1 %25, label %16, label %10, !llvm.loop !18
}

; Function Attrs: mustprogress nofree norecurse nosync nounwind willreturn memory(argmem: read) uwtable
define dso_local range(i32 0, 2) i32 @__bi_iszero(ptr noundef readonly %0) local_unnamed_addr #2 {
  %2 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %3 = load i64, ptr %2, align 8
  %4 = icmp eq i64 %3, 0
  %5 = zext i1 %4 to i32
  ret i32 %5
}

; Function Attrs: mustprogress nofree nounwind willreturn memory(readwrite) uwtable
define dso_local noalias noundef ptr @__bi_copy(ptr noundef readonly %0) local_unnamed_addr #3 {
  %2 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %3 = load i64, ptr %2, align 8
  %4 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  %5 = getelementptr inbounds nuw i8, ptr %4, i64 8
  %6 = call i64 @llvm.umax.i64(i64 %3, i64 1)
  %7 = call noalias ptr @calloc(i64 noundef %6, i64 noundef 4) #19
  %8 = getelementptr inbounds nuw i8, ptr %4, i64 16
  store ptr %7, ptr %8, align 8
  %9 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %10 = load ptr, ptr %9, align 8
  %11 = shl i64 %3, 2
  call void @llvm.memcpy.p0.p0.i64(ptr align 4 %7, ptr align 4 %10, i64 %11, i1 false)
  store i64 %3, ptr %5, align 8
  %12 = load i32, ptr %0, align 8
  store i32 %12, ptr %4, align 8
  ret ptr %4
}

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: readwrite)
declare void @llvm.memcpy.p0.p0.i64(ptr noalias writeonly, ptr noalias readonly, i64, i1 immarg) #4

; Function Attrs: nofree norecurse nosync nounwind memory(read, inaccessiblemem: none) uwtable
define dso_local range(i32 -1, 2) i32 @__bi_cmp(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr #1 {
  %3 = load i32, ptr %0, align 8
  %4 = load i32, ptr %1, align 8
  %5 = icmp eq i32 %3, %4
  br i1 %5, label %9, label %6

6:                                                ; preds = %2
  %7 = icmp eq i32 %3, 0
  %8 = select i1 %7, i32 1, i32 -1
  br label %43

9:                                                ; preds = %2
  %10 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %11 = load i64, ptr %10, align 8
  %12 = getelementptr inbounds nuw i8, ptr %1, i64 8
  %13 = load i64, ptr %12, align 8
  %14 = icmp eq i64 %11, %13
  br i1 %14, label %18, label %15

15:                                               ; preds = %9
  %16 = icmp ult i64 %11, %13
  %17 = select i1 %16, i32 -1, i32 1
  br label %38

18:                                               ; preds = %9
  %19 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %20 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %21 = and i64 %11, 4294967295
  br label %22

22:                                               ; preds = %26, %18
  %23 = phi i64 [ %27, %26 ], [ %21, %18 ]
  %24 = trunc nuw i64 %23 to i32
  %25 = icmp sgt i32 %24, 0
  br i1 %25, label %26, label %38

26:                                               ; preds = %22
  %27 = add nsw i64 %23, -1
  %28 = load ptr, ptr %19, align 8
  %29 = getelementptr inbounds nuw i32, ptr %28, i64 %27
  %30 = load i32, ptr %29, align 4
  %31 = load ptr, ptr %20, align 8
  %32 = getelementptr inbounds nuw i32, ptr %31, i64 %27
  %33 = load i32, ptr %32, align 4
  %34 = icmp eq i32 %30, %33
  br i1 %34, label %22, label %35, !llvm.loop !19

35:                                               ; preds = %26
  %36 = icmp ult i32 %30, %33
  %37 = select i1 %36, i32 -1, i32 1
  br label %38

38:                                               ; preds = %22, %15, %35
  %39 = phi i32 [ %17, %15 ], [ %37, %35 ], [ 0, %22 ]
  %40 = icmp eq i32 %3, 0
  %41 = sub nsw i32 0, %39
  %42 = select i1 %40, i32 %39, i32 %41
  br label %43

43:                                               ; preds = %38, %6
  %44 = phi i32 [ %8, %6 ], [ %42, %38 ]
  ret i32 %44
}

; Function Attrs: nofree nounwind memory(readwrite) uwtable
define dso_local noalias noundef ptr @__bi_add(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr #5 {
  %3 = load i32, ptr %0, align 8
  %4 = load i32, ptr %1, align 8
  %5 = icmp eq i32 %3, %4
  %6 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %7 = load i64, ptr %6, align 8
  %8 = getelementptr inbounds nuw i8, ptr %1, i64 8
  %9 = load i64, ptr %8, align 8
  br i1 %5, label %10, label %75

10:                                               ; preds = %2
  %11 = call i64 @llvm.umax.i64(i64 %7, i64 %9)
  %12 = add i64 %11, 1
  %13 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  %14 = getelementptr inbounds nuw i8, ptr %13, i64 8
  %15 = call i64 @llvm.umax.i64(i64 %12, i64 1)
  %16 = call noalias ptr @calloc(i64 noundef %15, i64 noundef 4) #19
  %17 = getelementptr inbounds nuw i8, ptr %13, i64 16
  store ptr %16, ptr %17, align 8
  %18 = icmp eq i64 %11, 0
  br i1 %18, label %19, label %20

19:                                               ; preds = %10
  store i64 0, ptr %14, align 8
  br label %295

20:                                               ; preds = %10
  %21 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %22 = getelementptr inbounds nuw i8, ptr %1, i64 16
  br label %25

23:                                               ; preds = %44
  %24 = icmp eq i64 %48, 0
  store i64 %11, ptr %14, align 8
  br i1 %24, label %54, label %51

25:                                               ; preds = %44, %20
  %26 = phi i64 [ 0, %20 ], [ %49, %44 ]
  %27 = phi i64 [ 0, %20 ], [ %48, %44 ]
  %28 = icmp ult i64 %26, %7
  br i1 %28, label %29, label %35

29:                                               ; preds = %25
  %30 = load ptr, ptr %21, align 8
  %31 = getelementptr inbounds nuw i32, ptr %30, i64 %26
  %32 = load i32, ptr %31, align 4
  %33 = zext i32 %32 to i64
  %34 = add nuw nsw i64 %27, %33
  br label %35

35:                                               ; preds = %29, %25
  %36 = phi i64 [ %34, %29 ], [ %27, %25 ]
  %37 = icmp ult i64 %26, %9
  br i1 %37, label %38, label %44

38:                                               ; preds = %35
  %39 = load ptr, ptr %22, align 8
  %40 = getelementptr inbounds nuw i32, ptr %39, i64 %26
  %41 = load i32, ptr %40, align 4
  %42 = zext i32 %41 to i64
  %43 = add nuw nsw i64 %36, %42
  br label %44

44:                                               ; preds = %38, %35
  %45 = phi i64 [ %43, %38 ], [ %36, %35 ]
  %46 = trunc i64 %45 to i32
  %47 = getelementptr inbounds nuw i32, ptr %16, i64 %26
  store i32 %46, ptr %47, align 4
  %48 = lshr i64 %45, 32
  %49 = add nuw i64 %26, 1
  %50 = icmp eq i64 %49, %11
  br i1 %50, label %23, label %25, !llvm.loop !20

51:                                               ; preds = %23
  store i64 %12, ptr %14, align 8
  %52 = getelementptr inbounds nuw i32, ptr %16, i64 %11
  store i32 1, ptr %52, align 4
  %53 = icmp eq i64 %12, 0
  br i1 %53, label %295, label %54

54:                                               ; preds = %51, %23
  %55 = phi i64 [ %11, %23 ], [ %12, %51 ]
  br label %56

56:                                               ; preds = %54, %62
  %57 = phi i64 [ %63, %62 ], [ %55, %54 ]
  %58 = getelementptr i32, ptr %16, i64 %57
  %59 = getelementptr i8, ptr %58, i64 -4
  %60 = load i32, ptr %59, align 4
  %61 = icmp eq i32 %60, 0
  br i1 %61, label %62, label %65

62:                                               ; preds = %56
  %63 = add i64 %57, -1
  store i64 %63, ptr %14, align 8
  %64 = icmp eq i64 %63, 0
  br i1 %64, label %295, label %56, !llvm.loop !16

65:                                               ; preds = %56
  store i32 %3, ptr %13, align 8
  br label %66

66:                                               ; preds = %65, %72
  %67 = phi i64 [ %73, %72 ], [ %57, %65 ]
  %68 = getelementptr i32, ptr %16, i64 %67
  %69 = getelementptr i8, ptr %68, i64 -4
  %70 = load i32, ptr %69, align 4
  %71 = icmp eq i32 %70, 0
  br i1 %71, label %72, label %297

72:                                               ; preds = %66
  %73 = add i64 %67, -1
  store i64 %73, ptr %14, align 8
  %74 = icmp eq i64 %73, 0
  br i1 %74, label %295, label %66, !llvm.loop !16

75:                                               ; preds = %2
  %76 = icmp eq i64 %7, %9
  br i1 %76, label %79, label %77

77:                                               ; preds = %75
  %78 = icmp ult i64 %7, %9
  br i1 %78, label %199, label %103

79:                                               ; preds = %75
  %80 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %81 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %82 = and i64 %7, 4294967295
  br label %83

83:                                               ; preds = %87, %79
  %84 = phi i64 [ %88, %87 ], [ %82, %79 ]
  %85 = trunc nuw i64 %84 to i32
  %86 = icmp sgt i32 %85, 0
  br i1 %86, label %87, label %98

87:                                               ; preds = %83
  %88 = add nsw i64 %84, -1
  %89 = load ptr, ptr %80, align 8
  %90 = getelementptr inbounds nuw i32, ptr %89, i64 %88
  %91 = load i32, ptr %90, align 4
  %92 = load ptr, ptr %81, align 8
  %93 = getelementptr inbounds nuw i32, ptr %92, i64 %88
  %94 = load i32, ptr %93, align 4
  %95 = icmp eq i32 %91, %94
  br i1 %95, label %83, label %96, !llvm.loop !19

96:                                               ; preds = %87
  %97 = icmp ult i32 %91, %94
  br i1 %97, label %199, label %103

98:                                               ; preds = %83
  %99 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  %100 = getelementptr inbounds nuw i8, ptr %99, i64 8
  %101 = call noalias dereferenceable_or_null(8) ptr @calloc(i64 noundef 2, i64 noundef 4) #19
  %102 = getelementptr inbounds nuw i8, ptr %99, i64 16
  store ptr %101, ptr %102, align 8
  store i64 0, ptr %100, align 8
  br label %295

103:                                              ; preds = %96, %77
  %104 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  %105 = getelementptr inbounds nuw i8, ptr %104, i64 8
  %106 = call i64 @llvm.umax.i64(i64 %7, i64 1)
  %107 = call noalias ptr @calloc(i64 noundef %106, i64 noundef 4) #19
  %108 = getelementptr inbounds nuw i8, ptr %104, i64 16
  store ptr %107, ptr %108, align 8
  %109 = icmp eq i64 %7, 0
  br i1 %109, label %110, label %111

110:                                              ; preds = %103
  store i64 0, ptr %105, align 8
  br label %295

111:                                              ; preds = %103
  %112 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %113 = load ptr, ptr %112, align 8
  %114 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %115 = and i64 %7, 1
  %116 = icmp eq i64 %7, 1
  br i1 %116, label %121, label %117

117:                                              ; preds = %111
  %118 = and i64 %7, -2
  br label %149

119:                                              ; preds = %179
  %120 = icmp eq i64 %115, 0
  br i1 %120, label %139, label %121

121:                                              ; preds = %119, %111
  %122 = phi i64 [ 0, %111 ], [ %186, %119 ]
  %123 = phi i64 [ 0, %111 ], [ %183, %119 ]
  %124 = icmp ne i64 %115, 0
  call void @llvm.assume(i1 %124)
  %125 = getelementptr inbounds nuw i32, ptr %113, i64 %122
  %126 = load i32, ptr %125, align 4
  %127 = icmp ult i64 %122, %9
  br i1 %127, label %128, label %133

128:                                              ; preds = %121
  %129 = load ptr, ptr %114, align 8
  %130 = getelementptr inbounds nuw i32, ptr %129, i64 %122
  %131 = load i32, ptr %130, align 4
  %132 = zext i32 %131 to i64
  br label %133

133:                                              ; preds = %128, %121
  %134 = phi i64 [ %132, %128 ], [ 0, %121 ]
  %135 = add nuw nsw i64 %123, %134
  %136 = trunc i64 %135 to i32
  %137 = sub i32 %126, %136
  %138 = getelementptr inbounds nuw i32, ptr %107, i64 %122
  store i32 %137, ptr %138, align 4
  br label %139

139:                                              ; preds = %119, %133
  store i64 %7, ptr %105, align 8
  br label %140

140:                                              ; preds = %146, %139
  %141 = phi i64 [ %147, %146 ], [ %7, %139 ]
  %142 = getelementptr i32, ptr %107, i64 %141
  %143 = getelementptr i8, ptr %142, i64 -4
  %144 = load i32, ptr %143, align 4
  %145 = icmp eq i32 %144, 0
  br i1 %145, label %146, label %189

146:                                              ; preds = %140
  %147 = add i64 %141, -1
  store i64 %147, ptr %105, align 8
  %148 = icmp eq i64 %147, 0
  br i1 %148, label %295, label %140, !llvm.loop !16

149:                                              ; preds = %179, %117
  %150 = phi i64 [ 0, %117 ], [ %186, %179 ]
  %151 = phi i64 [ 0, %117 ], [ %183, %179 ]
  %152 = phi i64 [ 0, %117 ], [ %187, %179 ]
  %153 = getelementptr inbounds nuw i32, ptr %113, i64 %150
  %154 = load i32, ptr %153, align 4
  %155 = zext i32 %154 to i64
  %156 = icmp ult i64 %150, %9
  br i1 %156, label %157, label %162

157:                                              ; preds = %149
  %158 = load ptr, ptr %114, align 8
  %159 = getelementptr inbounds nuw i32, ptr %158, i64 %150
  %160 = load i32, ptr %159, align 4
  %161 = zext i32 %160 to i64
  br label %162

162:                                              ; preds = %157, %149
  %163 = phi i64 [ %161, %157 ], [ 0, %149 ]
  %164 = add nuw nsw i64 %151, %163
  %165 = sub nsw i64 %155, %164
  %166 = lshr i64 %165, 63
  %167 = trunc i64 %165 to i32
  %168 = getelementptr inbounds nuw i32, ptr %107, i64 %150
  store i32 %167, ptr %168, align 4
  %169 = or disjoint i64 %150, 1
  %170 = getelementptr inbounds nuw i32, ptr %113, i64 %169
  %171 = load i32, ptr %170, align 4
  %172 = zext i32 %171 to i64
  %173 = icmp ult i64 %169, %9
  br i1 %173, label %174, label %179

174:                                              ; preds = %162
  %175 = load ptr, ptr %114, align 8
  %176 = getelementptr inbounds nuw i32, ptr %175, i64 %169
  %177 = load i32, ptr %176, align 4
  %178 = zext i32 %177 to i64
  br label %179

179:                                              ; preds = %174, %162
  %180 = phi i64 [ %178, %174 ], [ 0, %162 ]
  %181 = add nuw nsw i64 %166, %180
  %182 = sub nsw i64 %172, %181
  %183 = lshr i64 %182, 63
  %184 = trunc i64 %182 to i32
  %185 = getelementptr inbounds nuw i32, ptr %107, i64 %169
  store i32 %184, ptr %185, align 4
  %186 = add nuw i64 %150, 2
  %187 = add i64 %152, 2
  %188 = icmp eq i64 %187, %118
  br i1 %188, label %119, label %149, !llvm.loop !21

189:                                              ; preds = %140
  store i32 %3, ptr %104, align 8
  br label %190

190:                                              ; preds = %189, %196
  %191 = phi i64 [ %197, %196 ], [ %141, %189 ]
  %192 = getelementptr i32, ptr %107, i64 %191
  %193 = getelementptr i8, ptr %192, i64 -4
  %194 = load i32, ptr %193, align 4
  %195 = icmp eq i32 %194, 0
  br i1 %195, label %196, label %297

196:                                              ; preds = %190
  %197 = add i64 %191, -1
  store i64 %197, ptr %105, align 8
  %198 = icmp eq i64 %197, 0
  br i1 %198, label %295, label %190, !llvm.loop !16

199:                                              ; preds = %77, %96
  %200 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  %201 = getelementptr inbounds nuw i8, ptr %200, i64 8
  %202 = call i64 @llvm.umax.i64(i64 %9, i64 1)
  %203 = call noalias ptr @calloc(i64 noundef %202, i64 noundef 4) #19
  %204 = getelementptr inbounds nuw i8, ptr %200, i64 16
  store ptr %203, ptr %204, align 8
  %205 = icmp eq i64 %9, 0
  br i1 %205, label %206, label %207

206:                                              ; preds = %199
  store i64 0, ptr %201, align 8
  br label %295

207:                                              ; preds = %199
  %208 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %209 = load ptr, ptr %208, align 8
  %210 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %211 = and i64 %9, 1
  %212 = icmp eq i64 %9, 1
  br i1 %212, label %217, label %213

213:                                              ; preds = %207
  %214 = and i64 %9, -2
  br label %245

215:                                              ; preds = %275
  %216 = icmp eq i64 %211, 0
  br i1 %216, label %235, label %217

217:                                              ; preds = %215, %207
  %218 = phi i64 [ 0, %207 ], [ %282, %215 ]
  %219 = phi i64 [ 0, %207 ], [ %279, %215 ]
  %220 = icmp ne i64 %211, 0
  call void @llvm.assume(i1 %220)
  %221 = getelementptr inbounds nuw i32, ptr %209, i64 %218
  %222 = load i32, ptr %221, align 4
  %223 = icmp ult i64 %218, %7
  br i1 %223, label %224, label %229

224:                                              ; preds = %217
  %225 = load ptr, ptr %210, align 8
  %226 = getelementptr inbounds nuw i32, ptr %225, i64 %218
  %227 = load i32, ptr %226, align 4
  %228 = zext i32 %227 to i64
  br label %229

229:                                              ; preds = %224, %217
  %230 = phi i64 [ %228, %224 ], [ 0, %217 ]
  %231 = add nuw nsw i64 %219, %230
  %232 = trunc i64 %231 to i32
  %233 = sub i32 %222, %232
  %234 = getelementptr inbounds nuw i32, ptr %203, i64 %218
  store i32 %233, ptr %234, align 4
  br label %235

235:                                              ; preds = %215, %229
  store i64 %9, ptr %201, align 8
  br label %236

236:                                              ; preds = %242, %235
  %237 = phi i64 [ %243, %242 ], [ %9, %235 ]
  %238 = getelementptr i32, ptr %203, i64 %237
  %239 = getelementptr i8, ptr %238, i64 -4
  %240 = load i32, ptr %239, align 4
  %241 = icmp eq i32 %240, 0
  br i1 %241, label %242, label %285

242:                                              ; preds = %236
  %243 = add i64 %237, -1
  store i64 %243, ptr %201, align 8
  %244 = icmp eq i64 %243, 0
  br i1 %244, label %295, label %236, !llvm.loop !16

245:                                              ; preds = %275, %213
  %246 = phi i64 [ 0, %213 ], [ %282, %275 ]
  %247 = phi i64 [ 0, %213 ], [ %279, %275 ]
  %248 = phi i64 [ 0, %213 ], [ %283, %275 ]
  %249 = getelementptr inbounds nuw i32, ptr %209, i64 %246
  %250 = load i32, ptr %249, align 4
  %251 = zext i32 %250 to i64
  %252 = icmp ult i64 %246, %7
  br i1 %252, label %253, label %258

253:                                              ; preds = %245
  %254 = load ptr, ptr %210, align 8
  %255 = getelementptr inbounds nuw i32, ptr %254, i64 %246
  %256 = load i32, ptr %255, align 4
  %257 = zext i32 %256 to i64
  br label %258

258:                                              ; preds = %253, %245
  %259 = phi i64 [ %257, %253 ], [ 0, %245 ]
  %260 = add nuw nsw i64 %247, %259
  %261 = sub nsw i64 %251, %260
  %262 = lshr i64 %261, 63
  %263 = trunc i64 %261 to i32
  %264 = getelementptr inbounds nuw i32, ptr %203, i64 %246
  store i32 %263, ptr %264, align 4
  %265 = or disjoint i64 %246, 1
  %266 = getelementptr inbounds nuw i32, ptr %209, i64 %265
  %267 = load i32, ptr %266, align 4
  %268 = zext i32 %267 to i64
  %269 = icmp ult i64 %265, %7
  br i1 %269, label %270, label %275

270:                                              ; preds = %258
  %271 = load ptr, ptr %210, align 8
  %272 = getelementptr inbounds nuw i32, ptr %271, i64 %265
  %273 = load i32, ptr %272, align 4
  %274 = zext i32 %273 to i64
  br label %275

275:                                              ; preds = %270, %258
  %276 = phi i64 [ %274, %270 ], [ 0, %258 ]
  %277 = add nuw nsw i64 %262, %276
  %278 = sub nsw i64 %268, %277
  %279 = lshr i64 %278, 63
  %280 = trunc i64 %278 to i32
  %281 = getelementptr inbounds nuw i32, ptr %203, i64 %265
  store i32 %280, ptr %281, align 4
  %282 = add nuw i64 %246, 2
  %283 = add i64 %248, 2
  %284 = icmp eq i64 %283, %214
  br i1 %284, label %215, label %245, !llvm.loop !21

285:                                              ; preds = %236
  store i32 %4, ptr %200, align 8
  br label %286

286:                                              ; preds = %285, %292
  %287 = phi i64 [ %293, %292 ], [ %237, %285 ]
  %288 = getelementptr i32, ptr %203, i64 %287
  %289 = getelementptr i8, ptr %288, i64 -4
  %290 = load i32, ptr %289, align 4
  %291 = icmp eq i32 %290, 0
  br i1 %291, label %292, label %297

292:                                              ; preds = %286
  %293 = add i64 %287, -1
  store i64 %293, ptr %201, align 8
  %294 = icmp eq i64 %293, 0
  br i1 %294, label %295, label %286, !llvm.loop !16

295:                                              ; preds = %146, %196, %242, %292, %62, %72, %206, %110, %19, %51, %98
  %296 = phi ptr [ %13, %62 ], [ %200, %292 ], [ %99, %98 ], [ %104, %196 ], [ %13, %51 ], [ %13, %19 ], [ %13, %72 ], [ %104, %110 ], [ %200, %242 ], [ %200, %206 ], [ %104, %146 ]
  store i32 0, ptr %296, align 8
  br label %297

297:                                              ; preds = %190, %286, %66, %295
  %298 = phi ptr [ %13, %66 ], [ %296, %295 ], [ %200, %286 ], [ %104, %190 ]
  ret ptr %298
}

; Function Attrs: nofree nounwind memory(readwrite) uwtable
define dso_local noalias noundef ptr @__bi_sub(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr #5 {
  %3 = getelementptr inbounds nuw i8, ptr %1, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  %6 = getelementptr inbounds nuw i8, ptr %5, i64 8
  %7 = call i64 @llvm.umax.i64(i64 %4, i64 1)
  %8 = call noalias ptr @calloc(i64 noundef %7, i64 noundef 4) #19
  %9 = getelementptr inbounds nuw i8, ptr %5, i64 16
  store ptr %8, ptr %9, align 8
  %10 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %11 = load ptr, ptr %10, align 8
  %12 = shl i64 %4, 2
  call void @llvm.memcpy.p0.p0.i64(ptr align 4 %8, ptr align 4 %11, i64 %12, i1 false)
  store i64 %4, ptr %6, align 8
  %13 = load i32, ptr %1, align 8
  %14 = icmp eq i32 %13, 0
  %15 = zext i1 %14 to i32
  store i32 %15, ptr %5, align 8
  %16 = call ptr @__bi_add(ptr noundef %0, ptr noundef nonnull %5)
  ret ptr %16
}

; Function Attrs: nofree nounwind memory(readwrite) uwtable
define dso_local noalias noundef ptr @__bi_mul(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr #5 {
  %3 = call fastcc ptr @mulm(ptr noundef %0, ptr noundef %1)
  ret ptr %3
}

; Function Attrs: nofree nounwind memory(readwrite, argmem: read) uwtable
define internal fastcc noalias noundef ptr @mulm(ptr noundef readonly %0, ptr noundef readonly %1) unnamed_addr #6 {
  %3 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %4 = load i64, ptr %3, align 8
  %5 = icmp eq i64 %4, 0
  br i1 %5, label %10, label %6

6:                                                ; preds = %2
  %7 = getelementptr inbounds nuw i8, ptr %1, i64 8
  %8 = load i64, ptr %7, align 8
  %9 = icmp eq i64 %8, 0
  br i1 %9, label %10, label %15

10:                                               ; preds = %6, %2
  %11 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  store i32 0, ptr %11, align 8
  %12 = getelementptr inbounds nuw i8, ptr %11, i64 8
  store i64 1, ptr %12, align 8
  %13 = call noalias dereferenceable_or_null(4) ptr @calloc(i64 noundef 1, i64 noundef 4) #19
  %14 = getelementptr inbounds nuw i8, ptr %11, i64 16
  store ptr %13, ptr %14, align 8
  br label %110

15:                                               ; preds = %6
  %16 = add i64 %8, %4
  %17 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  %18 = getelementptr inbounds nuw i8, ptr %17, i64 8
  %19 = call i64 @llvm.umax.i64(i64 %16, i64 1)
  %20 = call noalias ptr @calloc(i64 noundef %19, i64 noundef 4) #19
  %21 = getelementptr inbounds nuw i8, ptr %17, i64 16
  store ptr %20, ptr %21, align 8
  %22 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %23 = load ptr, ptr %22, align 8
  %24 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %25 = load ptr, ptr %24, align 8
  %26 = getelementptr i32, ptr %20, i64 %8
  %27 = and i64 %8, 1
  %28 = icmp eq i64 %8, 1
  %29 = and i64 %8, -2
  %30 = icmp eq i64 %27, 0
  %31 = icmp ne i64 %27, 0
  br label %32

32:                                               ; preds = %15, %68
  %33 = phi i64 [ 0, %15 ], [ %74, %68 ]
  %34 = getelementptr i32, ptr %20, i64 %33
  %35 = getelementptr inbounds nuw i32, ptr %23, i64 %33
  br i1 %28, label %52, label %76

36:                                               ; preds = %68
  store i64 %16, ptr %18, align 8
  %37 = load i32, ptr %0, align 8
  %38 = load i32, ptr %1, align 8
  %39 = xor i32 %38, %37
  store i32 %39, ptr %17, align 8
  %40 = icmp eq i64 %16, 0
  br i1 %40, label %50, label %41

41:                                               ; preds = %36, %47
  %42 = phi i64 [ %48, %47 ], [ %16, %36 ]
  %43 = getelementptr i32, ptr %20, i64 %42
  %44 = getelementptr i8, ptr %43, i64 -4
  %45 = load i32, ptr %44, align 4
  %46 = icmp eq i32 %45, 0
  br i1 %46, label %47, label %110

47:                                               ; preds = %41
  %48 = add i64 %42, -1
  store i64 %48, ptr %18, align 8
  %49 = icmp eq i64 %48, 0
  br i1 %49, label %50, label %41, !llvm.loop !16

50:                                               ; preds = %47, %36
  store i32 0, ptr %17, align 8
  br label %110

51:                                               ; preds = %76
  br i1 %30, label %68, label %52

52:                                               ; preds = %51, %32
  %53 = phi i64 [ 0, %32 ], [ %107, %51 ]
  %54 = phi i64 [ 0, %32 ], [ %106, %51 ]
  call void @llvm.assume(i1 %31)
  %55 = getelementptr i32, ptr %34, i64 %53
  %56 = load i32, ptr %55, align 4
  %57 = zext i32 %56 to i64
  %58 = add nuw nsw i64 %54, %57
  %59 = load i32, ptr %35, align 4
  %60 = zext i32 %59 to i64
  %61 = getelementptr inbounds nuw i32, ptr %25, i64 %53
  %62 = load i32, ptr %61, align 4
  %63 = zext i32 %62 to i64
  %64 = mul nuw i64 %63, %60
  %65 = add nuw i64 %58, %64
  %66 = trunc i64 %65 to i32
  store i32 %66, ptr %55, align 4
  %67 = lshr i64 %65, 32
  br label %68

68:                                               ; preds = %51, %52
  %69 = phi i64 [ %106, %51 ], [ %67, %52 ]
  %70 = getelementptr i32, ptr %26, i64 %33
  %71 = load i32, ptr %70, align 4
  %72 = trunc nuw i64 %69 to i32
  %73 = add i32 %71, %72
  store i32 %73, ptr %70, align 4
  %74 = add nuw i64 %33, 1
  %75 = icmp eq i64 %74, %4
  br i1 %75, label %36, label %32, !llvm.loop !22

76:                                               ; preds = %32, %76
  %77 = phi i64 [ %107, %76 ], [ 0, %32 ]
  %78 = phi i64 [ %106, %76 ], [ 0, %32 ]
  %79 = phi i64 [ %108, %76 ], [ 0, %32 ]
  %80 = getelementptr i32, ptr %34, i64 %77
  %81 = load i32, ptr %80, align 4
  %82 = zext i32 %81 to i64
  %83 = add nuw nsw i64 %78, %82
  %84 = load i32, ptr %35, align 4
  %85 = zext i32 %84 to i64
  %86 = getelementptr inbounds nuw i32, ptr %25, i64 %77
  %87 = load i32, ptr %86, align 4
  %88 = zext i32 %87 to i64
  %89 = mul nuw i64 %88, %85
  %90 = add nuw i64 %83, %89
  %91 = trunc i64 %90 to i32
  store i32 %91, ptr %80, align 4
  %92 = lshr i64 %90, 32
  %93 = or disjoint i64 %77, 1
  %94 = getelementptr i32, ptr %34, i64 %93
  %95 = load i32, ptr %94, align 4
  %96 = zext i32 %95 to i64
  %97 = add nuw nsw i64 %92, %96
  %98 = load i32, ptr %35, align 4
  %99 = zext i32 %98 to i64
  %100 = getelementptr inbounds nuw i32, ptr %25, i64 %93
  %101 = load i32, ptr %100, align 4
  %102 = zext i32 %101 to i64
  %103 = mul nuw i64 %102, %99
  %104 = add nuw i64 %97, %103
  %105 = trunc i64 %104 to i32
  store i32 %105, ptr %94, align 4
  %106 = lshr i64 %104, 32
  %107 = add nuw i64 %77, 2
  %108 = add i64 %79, 2
  %109 = icmp eq i64 %108, %29
  br i1 %109, label %51, label %76, !llvm.loop !23

110:                                              ; preds = %41, %50, %10
  %111 = phi ptr [ %11, %10 ], [ %17, %50 ], [ %17, %41 ]
  ret ptr %111
}

; Function Attrs: nounwind memory(readwrite) uwtable
define dso_local noalias noundef ptr @__bi_div(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr #7 {
  %3 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  store i32 0, ptr %3, align 8
  %4 = getelementptr inbounds nuw i8, ptr %3, i64 8
  store i64 1, ptr %4, align 8
  %5 = call noalias dereferenceable_or_null(4) ptr @calloc(i64 noundef 1, i64 noundef 4) #19
  %6 = getelementptr inbounds nuw i8, ptr %3, i64 16
  store ptr %5, ptr %6, align 8
  %7 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  store i32 0, ptr %7, align 8
  %8 = getelementptr inbounds nuw i8, ptr %7, i64 8
  store i64 1, ptr %8, align 8
  %9 = call noalias dereferenceable_or_null(4) ptr @calloc(i64 noundef 1, i64 noundef 4) #19
  %10 = getelementptr inbounds nuw i8, ptr %7, i64 16
  store ptr %9, ptr %10, align 8
  call fastcc void @dmag(ptr noundef %0, ptr noundef %1, ptr noundef nonnull %3, ptr noundef nonnull %7)
  %11 = load i32, ptr %0, align 8
  %12 = load i32, ptr %1, align 8
  %13 = xor i32 %12, %11
  store i32 %13, ptr %3, align 8
  %14 = load i64, ptr %4, align 8
  %15 = icmp eq i64 %14, 0
  br i1 %15, label %27, label %16

16:                                               ; preds = %2
  %17 = load ptr, ptr %6, align 8
  br label %18

18:                                               ; preds = %24, %16
  %19 = phi i64 [ %14, %16 ], [ %25, %24 ]
  %20 = getelementptr i32, ptr %17, i64 %19
  %21 = getelementptr i8, ptr %20, i64 -4
  %22 = load i32, ptr %21, align 4
  %23 = icmp eq i32 %22, 0
  br i1 %23, label %24, label %28

24:                                               ; preds = %18
  %25 = add i64 %19, -1
  store i64 %25, ptr %4, align 8
  %26 = icmp eq i64 %25, 0
  br i1 %26, label %27, label %18, !llvm.loop !16

27:                                               ; preds = %24, %2
  store i32 0, ptr %3, align 8
  br label %28

28:                                               ; preds = %18, %27
  ret ptr %3
}

; Function Attrs: nounwind memory(readwrite) uwtable
define internal fastcc void @dmag(ptr noundef readonly %0, ptr noundef readonly %1, ptr noundef initializes((8, 16)) %2, ptr noundef initializes((8, 16)) %3) unnamed_addr #7 {
  %5 = getelementptr inbounds nuw i8, ptr %2, i64 8
  store i64 0, ptr %5, align 8
  %6 = getelementptr inbounds nuw i8, ptr %3, i64 8
  store i64 0, ptr %6, align 8
  %7 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %8 = load i64, ptr %7, align 8
  %9 = trunc i64 %8 to i32
  %10 = icmp sgt i32 %9, 0
  br i1 %10, label %11, label %17

11:                                               ; preds = %4
  %12 = getelementptr inbounds nuw i8, ptr %3, i64 16
  %13 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %14 = getelementptr inbounds nuw i8, ptr %2, i64 16
  %15 = and i64 %8, 2147483647
  %16 = load ptr, ptr %12, align 8
  br label %50

17:                                               ; preds = %263, %4
  %18 = load i64, ptr %5, align 8
  %19 = icmp eq i64 %18, 0
  br i1 %19, label %32, label %20

20:                                               ; preds = %17
  %21 = getelementptr inbounds nuw i8, ptr %2, i64 16
  %22 = load ptr, ptr %21, align 8
  br label %23

23:                                               ; preds = %29, %20
  %24 = phi i64 [ %18, %20 ], [ %30, %29 ]
  %25 = getelementptr i32, ptr %22, i64 %24
  %26 = getelementptr i8, ptr %25, i64 -4
  %27 = load i32, ptr %26, align 4
  %28 = icmp eq i32 %27, 0
  br i1 %28, label %29, label %33

29:                                               ; preds = %23
  %30 = add i64 %24, -1
  store i64 %30, ptr %5, align 8
  %31 = icmp eq i64 %30, 0
  br i1 %31, label %32, label %23, !llvm.loop !16

32:                                               ; preds = %29, %17
  store i32 0, ptr %2, align 8
  br label %33

33:                                               ; preds = %23, %32
  %34 = load i64, ptr %6, align 8
  %35 = icmp eq i64 %34, 0
  br i1 %35, label %48, label %36

36:                                               ; preds = %33
  %37 = getelementptr inbounds nuw i8, ptr %3, i64 16
  %38 = load ptr, ptr %37, align 8
  br label %39

39:                                               ; preds = %45, %36
  %40 = phi i64 [ %34, %36 ], [ %46, %45 ]
  %41 = getelementptr i32, ptr %38, i64 %40
  %42 = getelementptr i8, ptr %41, i64 -4
  %43 = load i32, ptr %42, align 4
  %44 = icmp eq i32 %43, 0
  br i1 %44, label %45, label %49

45:                                               ; preds = %39
  %46 = add i64 %40, -1
  store i64 %46, ptr %6, align 8
  %47 = icmp eq i64 %46, 0
  br i1 %47, label %48, label %39, !llvm.loop !16

48:                                               ; preds = %45, %33
  store i32 0, ptr %3, align 8
  br label %49

49:                                               ; preds = %39, %48
  ret void

50:                                               ; preds = %11, %263
  %51 = phi ptr [ %16, %11 ], [ %169, %263 ]
  %52 = phi i64 [ 0, %11 ], [ %264, %263 ]
  %53 = phi i64 [ %15, %11 ], [ %54, %263 ]
  %54 = add nsw i64 %53, -1
  %55 = add i64 %52, 1
  %56 = shl i64 %55, 2
  %57 = call ptr @realloc(ptr noundef %51, i64 noundef %56) #20
  store ptr %57, ptr %12, align 8
  %58 = icmp eq i64 %52, 0
  br i1 %58, label %59, label %63

59:                                               ; preds = %50
  %60 = load ptr, ptr %13, align 8
  %61 = getelementptr inbounds nuw i32, ptr %60, i64 %54
  %62 = load i32, ptr %61, align 4
  store i32 %62, ptr %57, align 4
  store i64 %55, ptr %6, align 8
  br label %70

63:                                               ; preds = %50
  %64 = getelementptr i8, ptr %57, i64 4
  %65 = shl nuw i64 %52, 2
  call void @llvm.memmove.p0.p0.i64(ptr align 4 %64, ptr align 4 %57, i64 %65, i1 false)
  %66 = load ptr, ptr %13, align 8
  %67 = getelementptr inbounds nuw i32, ptr %66, i64 %54
  %68 = load i32, ptr %67, align 4
  store i32 %68, ptr %57, align 4
  store i64 %55, ptr %6, align 8
  %69 = icmp eq i64 %55, 0
  br i1 %69, label %80, label %70

70:                                               ; preds = %59, %63
  br label %71

71:                                               ; preds = %70, %77
  %72 = phi i64 [ %78, %77 ], [ %55, %70 ]
  %73 = getelementptr i32, ptr %57, i64 %72
  %74 = getelementptr i8, ptr %73, i64 -4
  %75 = load i32, ptr %74, align 4
  %76 = icmp eq i32 %75, 0
  br i1 %76, label %77, label %81

77:                                               ; preds = %71
  %78 = add i64 %72, -1
  store i64 %78, ptr %6, align 8
  %79 = icmp eq i64 %78, 0
  br i1 %79, label %80, label %71, !llvm.loop !16

80:                                               ; preds = %77, %63
  store i32 0, ptr %3, align 8
  br label %81

81:                                               ; preds = %71, %80
  br label %82

82:                                               ; preds = %81, %128
  %83 = phi i32 [ %131, %128 ], [ 0, %81 ]
  %84 = phi i32 [ %130, %128 ], [ -1, %81 ]
  %85 = phi i32 [ %129, %128 ], [ 0, %81 ]
  %86 = sub nuw i32 %84, %83
  %87 = lshr i32 %86, 1
  %88 = add i32 %87, %83
  %89 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  store i32 0, ptr %89, align 8
  %90 = getelementptr inbounds nuw i8, ptr %89, i64 8
  %91 = call noalias dereferenceable_or_null(8) ptr @calloc(i64 noundef 2, i64 noundef 4) #19
  %92 = getelementptr inbounds nuw i8, ptr %89, i64 16
  store ptr %91, ptr %92, align 8
  store i64 0, ptr %90, align 8
  %93 = icmp eq i32 %88, 0
  br i1 %93, label %94, label %95

94:                                               ; preds = %82
  store i32 0, ptr %89, align 8
  br label %96

95:                                               ; preds = %82
  store i32 %88, ptr %91, align 4
  store i64 1, ptr %90, align 8
  br label %96

96:                                               ; preds = %95, %94
  %97 = call fastcc ptr @mulm(ptr noundef %1, ptr noundef nonnull %89)
  %98 = getelementptr inbounds nuw i8, ptr %97, i64 8
  %99 = load i64, ptr %98, align 8
  %100 = load i64, ptr %6, align 8
  %101 = icmp eq i64 %99, %100
  br i1 %101, label %104, label %102

102:                                              ; preds = %96
  %103 = icmp ult i64 %99, %100
  br i1 %103, label %122, label %126

104:                                              ; preds = %96
  %105 = getelementptr inbounds nuw i8, ptr %97, i64 16
  %106 = and i64 %99, 4294967295
  br label %107

107:                                              ; preds = %111, %104
  %108 = phi i64 [ %112, %111 ], [ %106, %104 ]
  %109 = trunc nuw i64 %108 to i32
  %110 = icmp sgt i32 %109, 0
  br i1 %110, label %111, label %122

111:                                              ; preds = %107
  %112 = add nsw i64 %108, -1
  %113 = load ptr, ptr %105, align 8
  %114 = getelementptr inbounds nuw i32, ptr %113, i64 %112
  %115 = load i32, ptr %114, align 4
  %116 = load ptr, ptr %12, align 8
  %117 = getelementptr inbounds nuw i32, ptr %116, i64 %112
  %118 = load i32, ptr %117, align 4
  %119 = icmp eq i32 %115, %118
  br i1 %119, label %107, label %120, !llvm.loop !19

120:                                              ; preds = %111
  %121 = icmp ult i32 %115, %118
  br i1 %121, label %122, label %126

122:                                              ; preds = %107, %120, %102
  %123 = icmp eq i32 %88, -1
  br i1 %123, label %133, label %124

124:                                              ; preds = %122
  %125 = add nuw i32 %88, 1
  br label %128

126:                                              ; preds = %102, %120
  %127 = add i32 %88, -1
  br i1 %93, label %133, label %128

128:                                              ; preds = %126, %124
  %129 = phi i32 [ %88, %124 ], [ %85, %126 ]
  %130 = phi i32 [ %84, %124 ], [ %127, %126 ]
  %131 = phi i32 [ %125, %124 ], [ %83, %126 ]
  %132 = icmp ugt i32 %131, %130
  br i1 %132, label %133, label %82

133:                                              ; preds = %126, %122, %128
  %134 = phi i32 [ %129, %128 ], [ -1, %122 ], [ %85, %126 ]
  %135 = load i64, ptr %5, align 8
  %136 = load ptr, ptr %14, align 8
  %137 = add i64 %135, 1
  %138 = shl i64 %137, 2
  %139 = call ptr @realloc(ptr noundef %136, i64 noundef %138) #20
  store ptr %139, ptr %14, align 8
  %140 = icmp eq i64 %135, 0
  br i1 %140, label %141, label %142

141:                                              ; preds = %133
  store i32 %134, ptr %139, align 4
  store i64 %137, ptr %5, align 8
  br label %146

142:                                              ; preds = %133
  %143 = getelementptr i8, ptr %139, i64 4
  %144 = shl nuw i64 %135, 2
  call void @llvm.memmove.p0.p0.i64(ptr align 4 %143, ptr align 4 %139, i64 %144, i1 false)
  store i32 %134, ptr %139, align 4
  store i64 %137, ptr %5, align 8
  %145 = icmp eq i64 %137, 0
  br i1 %145, label %156, label %146

146:                                              ; preds = %141, %142
  br label %147

147:                                              ; preds = %146, %153
  %148 = phi i64 [ %154, %153 ], [ %137, %146 ]
  %149 = getelementptr i32, ptr %139, i64 %148
  %150 = getelementptr i8, ptr %149, i64 -4
  %151 = load i32, ptr %150, align 4
  %152 = icmp eq i32 %151, 0
  br i1 %152, label %153, label %157

153:                                              ; preds = %147
  %154 = add i64 %148, -1
  store i64 %154, ptr %5, align 8
  %155 = icmp eq i64 %154, 0
  br i1 %155, label %156, label %147, !llvm.loop !16

156:                                              ; preds = %153, %142
  store i32 0, ptr %2, align 8
  br label %157

157:                                              ; preds = %147, %156
  %158 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  store i32 0, ptr %158, align 8
  %159 = getelementptr inbounds nuw i8, ptr %158, i64 8
  %160 = call noalias dereferenceable_or_null(8) ptr @calloc(i64 noundef 2, i64 noundef 4) #19
  %161 = getelementptr inbounds nuw i8, ptr %158, i64 16
  store ptr %160, ptr %161, align 8
  store i64 0, ptr %159, align 8
  %162 = icmp eq i32 %134, 0
  br i1 %162, label %163, label %164

163:                                              ; preds = %157
  store i32 0, ptr %158, align 8
  br label %165

164:                                              ; preds = %157
  store i32 %134, ptr %160, align 4
  store i64 1, ptr %159, align 8
  br label %165

165:                                              ; preds = %164, %163
  %166 = call fastcc ptr @mulm(ptr noundef %1, ptr noundef nonnull %158)
  %167 = load i64, ptr %6, align 8
  %168 = call i64 @llvm.umax.i64(i64 %167, i64 1)
  %169 = call noalias ptr @calloc(i64 noundef %168, i64 noundef 4) #19
  %170 = icmp eq i64 %167, 0
  %171 = load ptr, ptr %12, align 8
  br i1 %170, label %250, label %172

172:                                              ; preds = %165
  %173 = getelementptr inbounds nuw i8, ptr %166, i64 8
  %174 = load i64, ptr %173, align 8
  %175 = getelementptr inbounds nuw i8, ptr %166, i64 16
  %176 = and i64 %167, 1
  %177 = icmp eq i64 %167, 1
  br i1 %177, label %231, label %178

178:                                              ; preds = %172
  %179 = and i64 %167, -2
  br label %189

180:                                              ; preds = %249, %186
  %181 = phi i64 [ %187, %186 ], [ %167, %249 ]
  %182 = getelementptr i32, ptr %169, i64 %181
  %183 = getelementptr i8, ptr %182, i64 -4
  %184 = load i32, ptr %183, align 4
  %185 = icmp eq i32 %184, 0
  br i1 %185, label %186, label %250

186:                                              ; preds = %180
  %187 = add i64 %181, -1
  %188 = icmp eq i64 %187, 0
  br i1 %188, label %250, label %180, !llvm.loop !16

189:                                              ; preds = %219, %178
  %190 = phi i64 [ 0, %178 ], [ %226, %219 ]
  %191 = phi i64 [ 0, %178 ], [ %223, %219 ]
  %192 = phi i64 [ 0, %178 ], [ %227, %219 ]
  %193 = getelementptr inbounds nuw i32, ptr %171, i64 %190
  %194 = load i32, ptr %193, align 4
  %195 = zext i32 %194 to i64
  %196 = icmp ult i64 %190, %174
  br i1 %196, label %197, label %202

197:                                              ; preds = %189
  %198 = load ptr, ptr %175, align 8
  %199 = getelementptr inbounds nuw i32, ptr %198, i64 %190
  %200 = load i32, ptr %199, align 4
  %201 = zext i32 %200 to i64
  br label %202

202:                                              ; preds = %197, %189
  %203 = phi i64 [ %201, %197 ], [ 0, %189 ]
  %204 = add nuw nsw i64 %191, %203
  %205 = sub nsw i64 %195, %204
  %206 = lshr i64 %205, 63
  %207 = trunc i64 %205 to i32
  %208 = getelementptr inbounds nuw i32, ptr %169, i64 %190
  store i32 %207, ptr %208, align 4
  %209 = or disjoint i64 %190, 1
  %210 = getelementptr inbounds nuw i32, ptr %171, i64 %209
  %211 = load i32, ptr %210, align 4
  %212 = zext i32 %211 to i64
  %213 = icmp ult i64 %209, %174
  br i1 %213, label %214, label %219

214:                                              ; preds = %202
  %215 = load ptr, ptr %175, align 8
  %216 = getelementptr inbounds nuw i32, ptr %215, i64 %209
  %217 = load i32, ptr %216, align 4
  %218 = zext i32 %217 to i64
  br label %219

219:                                              ; preds = %214, %202
  %220 = phi i64 [ %218, %214 ], [ 0, %202 ]
  %221 = add nuw nsw i64 %206, %220
  %222 = sub nsw i64 %212, %221
  %223 = lshr i64 %222, 63
  %224 = trunc i64 %222 to i32
  %225 = getelementptr inbounds nuw i32, ptr %169, i64 %209
  store i32 %224, ptr %225, align 4
  %226 = add nuw i64 %190, 2
  %227 = add i64 %192, 2
  %228 = icmp eq i64 %227, %179
  br i1 %228, label %229, label %189, !llvm.loop !21

229:                                              ; preds = %219
  %230 = icmp eq i64 %176, 0
  br i1 %230, label %249, label %231

231:                                              ; preds = %229, %172
  %232 = phi i64 [ 0, %172 ], [ %226, %229 ]
  %233 = phi i64 [ 0, %172 ], [ %223, %229 ]
  %234 = icmp ne i64 %176, 0
  call void @llvm.assume(i1 %234)
  %235 = getelementptr inbounds nuw i32, ptr %171, i64 %232
  %236 = load i32, ptr %235, align 4
  %237 = icmp ult i64 %232, %174
  br i1 %237, label %238, label %243

238:                                              ; preds = %231
  %239 = load ptr, ptr %175, align 8
  %240 = getelementptr inbounds nuw i32, ptr %239, i64 %232
  %241 = load i32, ptr %240, align 4
  %242 = zext i32 %241 to i64
  br label %243

243:                                              ; preds = %238, %231
  %244 = phi i64 [ %242, %238 ], [ 0, %231 ]
  %245 = add nuw nsw i64 %233, %244
  %246 = trunc i64 %245 to i32
  %247 = sub i32 %236, %246
  %248 = getelementptr inbounds nuw i32, ptr %169, i64 %232
  store i32 %247, ptr %248, align 4
  br label %249

249:                                              ; preds = %229, %243
  br label %180

250:                                              ; preds = %180, %186, %165
  %251 = phi i64 [ 0, %165 ], [ %181, %180 ], [ 0, %186 ]
  call void @free(ptr noundef %171) #21
  store ptr %169, ptr %12, align 8
  store i64 %251, ptr %6, align 8
  store i32 0, ptr %3, align 8
  %252 = icmp eq i64 %251, 0
  br i1 %252, label %262, label %253

253:                                              ; preds = %250, %259
  %254 = phi i64 [ %260, %259 ], [ %251, %250 ]
  %255 = getelementptr i32, ptr %169, i64 %254
  %256 = getelementptr i8, ptr %255, i64 -4
  %257 = load i32, ptr %256, align 4
  %258 = icmp eq i32 %257, 0
  br i1 %258, label %259, label %263

259:                                              ; preds = %253
  %260 = add i64 %254, -1
  store i64 %260, ptr %6, align 8
  %261 = icmp eq i64 %260, 0
  br i1 %261, label %262, label %253, !llvm.loop !16

262:                                              ; preds = %259, %250
  store i32 0, ptr %3, align 8
  br label %263

263:                                              ; preds = %253, %262
  %264 = phi i64 [ 0, %262 ], [ %254, %253 ]
  %265 = icmp sgt i64 %53, 1
  br i1 %265, label %50, label %17, !llvm.loop !24
}

; Function Attrs: nounwind memory(readwrite) uwtable
define dso_local noalias noundef ptr @__bi_mod(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr #7 {
  %3 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  store i32 0, ptr %3, align 8
  %4 = getelementptr inbounds nuw i8, ptr %3, i64 8
  store i64 1, ptr %4, align 8
  %5 = call noalias dereferenceable_or_null(4) ptr @calloc(i64 noundef 1, i64 noundef 4) #19
  %6 = getelementptr inbounds nuw i8, ptr %3, i64 16
  store ptr %5, ptr %6, align 8
  %7 = call noalias dereferenceable_or_null(24) ptr @malloc(i64 noundef 24) #18
  store i32 0, ptr %7, align 8
  %8 = getelementptr inbounds nuw i8, ptr %7, i64 8
  store i64 1, ptr %8, align 8
  %9 = call noalias dereferenceable_or_null(4) ptr @calloc(i64 noundef 1, i64 noundef 4) #19
  %10 = getelementptr inbounds nuw i8, ptr %7, i64 16
  store ptr %9, ptr %10, align 8
  call fastcc void @dmag(ptr noundef %0, ptr noundef %1, ptr noundef nonnull %3, ptr noundef nonnull %7)
  %11 = load i32, ptr %0, align 8
  store i32 %11, ptr %7, align 8
  %12 = load i64, ptr %8, align 8
  %13 = icmp eq i64 %12, 0
  br i1 %13, label %25, label %14

14:                                               ; preds = %2
  %15 = load ptr, ptr %10, align 8
  br label %16

16:                                               ; preds = %22, %14
  %17 = phi i64 [ %12, %14 ], [ %23, %22 ]
  %18 = getelementptr i32, ptr %15, i64 %17
  %19 = getelementptr i8, ptr %18, i64 -4
  %20 = load i32, ptr %19, align 4
  %21 = icmp eq i32 %20, 0
  br i1 %21, label %22, label %26

22:                                               ; preds = %16
  %23 = add i64 %17, -1
  store i64 %23, ptr %8, align 8
  %24 = icmp eq i64 %23, 0
  br i1 %24, label %25, label %16, !llvm.loop !16

25:                                               ; preds = %22, %2
  store i32 0, ptr %7, align 8
  br label %26

26:                                               ; preds = %16, %25
  ret ptr %7
}

; Function Attrs: nounwind memory(readwrite) uwtable
define dso_local noalias noundef ptr @__bi_tostr(ptr noundef readonly %0) local_unnamed_addr #7 {
  %2 = getelementptr inbounds nuw i8, ptr %0, i64 8
  %3 = load i64, ptr %2, align 8
  %4 = icmp eq i64 %3, 0
  br i1 %4, label %5, label %8

5:                                                ; preds = %1
  %6 = call noalias dereferenceable_or_null(2) ptr @malloc(i64 noundef 2) #18
  store i8 48, ptr %6, align 1
  %7 = getelementptr inbounds nuw i8, ptr %6, i64 1
  store i8 0, ptr %7, align 1
  br label %72

8:                                                ; preds = %1
  %9 = call noalias ptr @calloc(i64 noundef %3, i64 noundef 4) #19
  %10 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %11 = load ptr, ptr %10, align 8
  %12 = shl i64 %3, 2
  call void @llvm.memcpy.p0.p0.i64(ptr align 4 %9, ptr align 4 %11, i64 %12, i1 false)
  %13 = load i32, ptr %0, align 8
  %cap_est = mul i64 %3, 10
  %cap_pad = add i64 %cap_est, 16
  %cap_lt = icmp ult i64 %cap_pad, 4096
  %buf_cap = select i1 %cap_lt, i64 4096, i64 %cap_pad
  %buf_last = add nsw i64 %buf_cap, -1
  %14 = call noalias ptr @malloc(i64 noundef %buf_cap) #18
  br label %15

15:                                               ; preds = %38, %8
  %16 = phi i64 [ %39, %38 ], [ %buf_last, %8 ]
  %17 = phi i8 [ %28, %38 ], [ 0, %8 ]
  %18 = phi i64 [ %30, %38 ], [ %3, %8 ]
  %19 = getelementptr inbounds i8, ptr %14, i64 %16
  store i8 %17, ptr %19, align 1
  %20 = trunc i64 %18 to i32
  %21 = icmp sgt i32 %20, 0
  br i1 %21, label %22, label %27

22:                                               ; preds = %15
  %23 = and i64 %18, 2147483647
  br label %40

24:                                               ; preds = %40
  %25 = trunc nuw nsw i64 %51 to i8
  %26 = or disjoint i8 %25, 48
  br label %27

27:                                               ; preds = %24, %15
  %28 = phi i8 [ 48, %15 ], [ %26, %24 ]
  br label %29

29:                                               ; preds = %27, %35
  %30 = phi i64 [ %36, %35 ], [ %18, %27 ]
  %31 = getelementptr i32, ptr %9, i64 %30
  %32 = getelementptr i8, ptr %31, i64 -4
  %33 = load i32, ptr %32, align 4
  %34 = icmp eq i32 %33, 0
  br i1 %34, label %35, label %38

35:                                               ; preds = %29
  %36 = add i64 %30, -1
  %37 = icmp eq i64 %36, 0
  br i1 %37, label %53, label %29, !llvm.loop !16

38:                                               ; preds = %29
  %39 = add nsw i64 %16, -1
  br label %15, !llvm.loop !26

40:                                               ; preds = %22, %40
  %41 = phi i64 [ %23, %22 ], [ %43, %40 ]
  %42 = phi i64 [ 0, %22 ], [ %51, %40 ]
  %43 = add nsw i64 %41, -1
  %44 = shl nuw nsw i64 %42, 32
  %45 = getelementptr inbounds nuw i32, ptr %9, i64 %43
  %46 = load i32, ptr %45, align 4
  %47 = zext i32 %46 to i64
  %48 = or disjoint i64 %44, %47
  %49 = udiv i64 %48, 10
  %50 = trunc nuw i64 %49 to i32
  store i32 %50, ptr %45, align 4
  %51 = urem i64 %48, 10
  %52 = icmp ugt i64 %41, 1
  br i1 %52, label %40, label %24, !llvm.loop !27

53:                                               ; preds = %35
  %54 = add nsw i64 %16, -1
  %55 = getelementptr inbounds i8, ptr %14, i64 %54
  store i8 %28, ptr %55, align 1
  %56 = trunc nsw i64 %54 to i32
  %57 = icmp eq i32 %13, 0
  br i1 %57, label %58, label %61

58:                                               ; preds = %53
  %59 = shl i64 %54, 32
  %60 = ashr exact i64 %59, 32
  br label %65

61:                                               ; preds = %53
  %62 = add nsw i32 %56, -1
  %63 = sext i32 %62 to i64
  %64 = getelementptr inbounds i8, ptr %14, i64 %63
  store i8 45, ptr %64, align 1
  br label %65

65:                                               ; preds = %58, %61
  %66 = phi i64 [ %60, %58 ], [ %63, %61 ]
  %67 = phi i32 [ %56, %58 ], [ %62, %61 ]
  %cap_i32 = trunc i64 %buf_cap to i32
  %68 = sub nsw i32 %cap_i32, %67
  %69 = sext i32 %68 to i64
  %70 = call noalias ptr @malloc(i64 noundef %69) #18
  %71 = getelementptr inbounds i8, ptr %14, i64 %66
  call void @llvm.memcpy.p0.p0.i64(ptr align 1 %70, ptr align 1 %71, i64 %69, i1 false)
  call void @free(ptr noundef nonnull %14) #21
  call void @free(ptr noundef nonnull %9) #21
  br label %72

72:                                               ; preds = %65, %5
  %73 = phi ptr [ %6, %5 ], [ %70, %65 ]
  ret ptr %73
}

; Function Attrs: mustprogress nofree nounwind willreturn allockind("alloc,uninitialized") allocsize(0) memory(inaccessiblemem: readwrite)

; Function Attrs: mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite)

; Function Attrs: nounwind uwtable
define dso_local void @__bi_print(ptr noundef readonly %0) local_unnamed_addr #10 {
  %2 = call ptr @__bi_tostr(ptr noundef %0)
  %3 = call i32 @puts(ptr nonnull dereferenceable(1) %2)
  call void @free(ptr noundef %2) #21
  ret void
}

; Function Attrs: mustprogress nounwind willreturn allockind("realloc") allocsize(1) memory(argmem: readwrite, inaccessiblemem: readwrite)

; Function Attrs: nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare i128 @llvm.abs.i128(i128, i1 immarg) #13

; Function Attrs: nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare i64 @llvm.umax.i64(i64, i64) #14

; Function Attrs: nofree nounwind
declare noundef i32 @puts(ptr noundef readonly) local_unnamed_addr #15

; Function Attrs: nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare i64 @llvm.abs.i64(i64, i1 immarg) #13

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: readwrite)
declare void @llvm.memmove.p0.p0.i64(ptr writeonly, ptr readonly, i64, i1 immarg) #16

; Function Attrs: nocallback nofree nosync nounwind willreturn memory(inaccessiblemem: write)
declare void @llvm.assume(i1 noundef) #17

attributes #0 = { nofree nounwind memory(readwrite, argmem: none) uwtable "disable-tail-calls"="true" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #1 = { nofree norecurse nosync nounwind memory(read, inaccessiblemem: none) uwtable "disable-tail-calls"="true" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #2 = { mustprogress nofree norecurse nosync nounwind willreturn memory(argmem: read) uwtable "disable-tail-calls"="true" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #3 = { mustprogress nofree nounwind willreturn memory(readwrite) uwtable "disable-tail-calls"="true" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #4 = { mustprogress nocallback nofree nounwind willreturn memory(argmem: readwrite) }
attributes #5 = { nofree nounwind memory(readwrite) uwtable "disable-tail-calls"="true" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #6 = { nofree nounwind memory(readwrite, argmem: read) uwtable "disable-tail-calls"="true" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #7 = { nounwind memory(readwrite) uwtable "disable-tail-calls"="true" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #8 = { mustprogress nofree nounwind willreturn allockind("alloc,uninitialized") allocsize(0) memory(inaccessiblemem: readwrite) "alloc-family"="malloc" "disable-tail-calls"="true" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #9 = { mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite) "alloc-family"="malloc" "disable-tail-calls"="true" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #10 = { nounwind uwtable "disable-tail-calls"="true" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #11 = { mustprogress nofree nounwind willreturn allockind("alloc,zeroed") allocsize(0,1) memory(inaccessiblemem: readwrite) "alloc-family"="malloc" "disable-tail-calls"="true" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #12 = { mustprogress nounwind willreturn allockind("realloc") allocsize(1) memory(argmem: readwrite, inaccessiblemem: readwrite) "alloc-family"="malloc" "disable-tail-calls"="true" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #13 = { nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #14 = { nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #15 = { nofree nounwind }
attributes #16 = { nocallback nofree nounwind willreturn memory(argmem: readwrite) }
attributes #17 = { nocallback nofree nosync nounwind willreturn memory(inaccessiblemem: write) }
attributes #18 = { nounwind allocsize(0) }
attributes #19 = { nounwind allocsize(0,1) }
attributes #20 = { nounwind allocsize(1) }
attributes #21 = { nounwind }

!llvm.module.flags = !{!0, !1}
!llvm.ident = !{!2}
!llvm.errno.tbaa = !{!3}

!0 = !{i32 1, !"wchar_size", i32 4}
!1 = !{i32 7, !"uwtable", i32 2}
!2 = !{!"clang version 22.1.8 (Fedora 22.1.8-4.fc44)"}
!3 = !{!4, !4, i64 0}
!4 = !{!"int", !5, i64 0}
!5 = !{!"omnipotent char", !6, i64 0}
!6 = !{!"Simple C/C++ TBAA"}
!7 = !{!8, !4, i64 0}
!8 = !{!"", !4, i64 0, !9, i64 8, !10, i64 16}
!9 = !{!"long", !5, i64 0}
!10 = !{!"p1 int", !11, i64 0}
!11 = !{!"any pointer", !5, i64 0}
!12 = !{!8, !10, i64 16}
!13 = !{!8, !9, i64 8}
!14 = distinct !{!14, !15}
!15 = !{!"llvm.loop.mustprogress"}
!16 = distinct !{!16, !15}
!17 = distinct !{!17, !15}
!18 = distinct !{!18, !15}
!19 = distinct !{!19, !15}
!20 = distinct !{!20, !15}
!21 = distinct !{!21, !15}
!22 = distinct !{!22, !15}
!23 = distinct !{!23, !15}
!24 = distinct !{!24, !15}
!25 = !{!5, !5, i64 0}
!26 = distinct !{!26, !15}
!27 = distinct !{!27, !15}


; --- Побитовые операции и сдвиги (двухкомплементная семантика) ---
define dso_local noalias noundef ptr @__bi_bitop(ptr noundef readonly %0, ptr noundef readonly %1, i64 noundef %2) local_unnamed_addr {
entry:
  %as = load i32, ptr %0, align 8
  %ap = getelementptr inbounds nuw i8, ptr %0, i64 8
  %na = load i64, ptr %ap, align 8
  %alp0 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %al = load ptr, ptr %alp0, align 8
  %bs = load i32, ptr %1, align 8
  %bp = getelementptr inbounds nuw i8, ptr %1, i64 8
  %nb = load i64, ptr %bp, align 8
  %blp0 = getelementptr inbounds nuw i8, ptr %1, i64 16
  %bl = load ptr, ptr %blp0, align 8
  %mx = icmp ugt i64 %na, %nb
  %maxl = select i1 %mx, i64 %na, i64 %nb
  %n = add i64 %maxl, 1
  %buf = call noalias ptr @calloc(i64 %n, i64 4)
  br label %loop

loop:
  %i = phi i64 [ 0, %entry ], [ %inext, %joinb ]
  %ca = phi i64 [ 1, %entry ], [ %ca2s, %joinb ]
  %cb = phi i64 [ 1, %entry ], [ %cb2s, %joinb ]
  %more = icmp ult i64 %i, %n
  br i1 %more, label %body, label %conv

body:
  %ain = icmp ult i64 %i, %na
  br i1 %ain, label %loada, label %zeroa

loada:
  %pa = getelementptr inbounds i32, ptr %al, i64 %i
  %la = load i32, ptr %pa, align 4
  %ma0 = zext i32 %la to i64
  br label %joina

zeroa:
  br label %joina

joina:
  %ma = phi i64 [ %ma0, %loada ], [ 0, %zeroa ]
  %bin = icmp ult i64 %i, %nb
  br i1 %bin, label %loadb, label %zerob

loadb:
  %pb = getelementptr inbounds i32, ptr %bl, i64 %i
  %lb = load i32, ptr %pb, align 4
  %mb0 = zext i32 %lb to i64
  br label %joinb

zerob:
  br label %joinb

joinb:
  %mb = phi i64 [ %mb0, %loadb ], [ 0, %zerob ]
  %sa1 = icmp eq i32 %as, 1
  %nma = sub i64 4294967295, %ma
  %sma = add i64 %nma, %ca
  %tca = select i1 %sa1, i64 %sma, i64 %ma
  %ta = trunc i64 %tca to i32
  %ca2 = lshr i64 %sma, 32
  %ca2s = select i1 %sa1, i64 %ca2, i64 0
  %sb1 = icmp eq i32 %bs, 1
  %nmb = sub i64 4294967295, %mb
  %smb = add i64 %nmb, %cb
  %tcb = select i1 %sb1, i64 %smb, i64 %mb
  %tb = trunc i64 %tcb to i32
  %cb2 = lshr i64 %smb, 32
  %cb2s = select i1 %sb1, i64 %cb2, i64 0
  %rand = and i32 %ta, %tb
  %ror = or i32 %ta, %tb
  %rxor = xor i32 %ta, %tb
  %is0 = icmp eq i64 %2, 0
  %is1 = icmp eq i64 %2, 1
  %r12 = select i1 %is1, i32 %ror, i32 %rxor
  %res = select i1 %is0, i32 %rand, i32 %r12
  %dst = getelementptr inbounds i32, ptr %buf, i64 %i
  store i32 %res, ptr %dst, align 4
  %inext = add i64 %i, 1
  br label %loop

conv:
  %topi = sub i64 %n, 1
  %tpp = getelementptr inbounds i32, ptr %buf, i64 %topi
  %top = load i32, ptr %tpp, align 4
  %neg = icmp slt i32 %top, 0
  br i1 %neg, label %cvt, label %trim0

trim0:
  br label %trimhead

cvt:
  %k = phi i64 [ 0, %conv ], [ %knext, %cvtbody ]
  %cc = phi i64 [ 1, %conv ], [ %ccnext, %cvtbody ]
  %km = icmp ult i64 %k, %n
  br i1 %km, label %cvtbody, label %trim1

cvtbody:
  %kp = getelementptr inbounds i32, ptr %buf, i64 %k
  %rv = load i32, ptr %kp, align 4
  %rv64 = zext i32 %rv to i64
  %nrv = sub i64 4294967295, %rv64
  %sm = add i64 %nrv, %cc
  %mv = trunc i64 %sm to i32
  store i32 %mv, ptr %kp, align 4
  %ccnext = lshr i64 %sm, 32
  %knext = add i64 %k, 1
  br label %cvt

trim1:
  br label %trimhead

trimhead:
  %sg = phi i32 [ 0, %trim0 ], [ 1, %trim1 ]
  br label %trimloop

trimloop:
  %tl = phi i64 [ %n, %trimhead ], [ %tlm1, %tdec ]
  %isz = icmp ule i64 %tl, 1
  br i1 %isz, label %alloc, label %tcheck

tcheck:
  %tlm1 = sub i64 %tl, 1
  %tp = getelementptr inbounds i32, ptr %buf, i64 %tlm1
  %tv = load i32, ptr %tp, align 4
  %tis0 = icmp eq i32 %tv, 0
  br i1 %tis0, label %tdec, label %alloc

tdec:
  br label %trimloop

alloc:
  %fin = phi i64 [ %tl, %trimloop ], [ %tl, %tcheck ]
  %out = call noalias ptr @malloc(i64 24)
  store i32 %sg, ptr %out, align 8
  %op = getelementptr inbounds nuw i8, ptr %out, i64 8
  store i64 %fin, ptr %op, align 8
  %olp = getelementptr inbounds nuw i8, ptr %out, i64 16
  store ptr %buf, ptr %olp, align 8
  ret ptr %out
}

define dso_local noalias noundef ptr @__bi_and(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %r = call ptr @__bi_bitop(ptr %0, ptr %1, i64 0)
  ret ptr %r
}

define dso_local noalias noundef ptr @__bi_or(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %r = call ptr @__bi_bitop(ptr %0, ptr %1, i64 1)
  ret ptr %r
}

define dso_local noalias noundef ptr @__bi_xor(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
  %r = call ptr @__bi_bitop(ptr %0, ptr %1, i64 2)
  ret ptr %r
}

define dso_local noalias noundef ptr @__bi_shl(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
entry:
  %k128 = call i128 @__bi_to_i128(ptr %1)
  %k = trunc i128 %k128 to i64
  %kn = icmp slt i64 %k, 0
  br i1 %kn, label %copy, label %main

copy:
  %cp = call ptr @__bi_copy(ptr %0)
  ret ptr %cp

main:
  %sg = load i32, ptr %0, align 8
  %lp = getelementptr inbounds nuw i8, ptr %0, i64 8
  %na = load i64, ptr %lp, align 8
  %alp0 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %al = load ptr, ptr %alp0, align 8
  %ws = lshr i64 %k, 5
  %bs = and i64 %k, 31
  %inv = sub i64 32, %bs
  %n0 = add i64 %na, %ws
  %n = add i64 %n0, 1
  %buf = call noalias ptr @calloc(i64 %n, i64 4)
  br label %loop

loop:
  %i = phi i64 [ 0, %main ], [ %inext, %body ]
  %more = icmp ult i64 %i, %na
  br i1 %more, label %body, label %trimhead

body:
  %pp = getelementptr inbounds i32, ptr %al, i64 %i
  %v32 = load i32, ptr %pp, align 4
  %v = zext i32 %v32 to i64
  %lo = shl i64 %v, %bs
  %hi = lshr i64 %v, %inv
  %d1 = add i64 %i, %ws
  %p1 = getelementptr inbounds i32, ptr %buf, i64 %d1
  %o1 = load i32, ptr %p1, align 4
  %o1z = zext i32 %o1 to i64
  %s1 = add i64 %o1z, %lo
  %s1t = trunc i64 %s1 to i32
  store i32 %s1t, ptr %p1, align 4
  %d2 = add i64 %d1, 1
  %p2 = getelementptr inbounds i32, ptr %buf, i64 %d2
  %o2 = load i32, ptr %p2, align 4
  %o2z = zext i32 %o2 to i64
  %s2 = add i64 %o2z, %hi
  %s2t = trunc i64 %s2 to i32
  store i32 %s2t, ptr %p2, align 4
  %inext = add i64 %i, 1
  br label %loop

trimhead:
  br label %trimloop

trimloop:
  %tl = phi i64 [ %n, %trimhead ], [ %tlm1, %tdec ]
  %isz = icmp ule i64 %tl, 1
  br i1 %isz, label %alloc, label %tcheck

tcheck:
  %tlm1 = sub i64 %tl, 1
  %tp = getelementptr inbounds i32, ptr %buf, i64 %tlm1
  %tv = load i32, ptr %tp, align 4
  %tis0 = icmp eq i32 %tv, 0
  br i1 %tis0, label %tdec, label %alloc

tdec:
  br label %trimloop

alloc:
  %fin = phi i64 [ %tl, %trimloop ], [ %tl, %tcheck ]
  %sgz = icmp eq i64 %fin, 0
  %sgf = select i1 %sgz, i32 0, i32 %sg
  %out = call noalias ptr @malloc(i64 24)
  store i32 %sgf, ptr %out, align 8
  %op = getelementptr inbounds nuw i8, ptr %out, i64 8
  store i64 %fin, ptr %op, align 8
  %olp = getelementptr inbounds nuw i8, ptr %out, i64 16
  store ptr %buf, ptr %olp, align 8
  ret ptr %out
}

define dso_local noalias noundef ptr @__bi_shr(ptr noundef readonly %0, ptr noundef readonly %1) local_unnamed_addr {
entry:
  %k128 = call i128 @__bi_to_i128(ptr %1)
  %k = trunc i128 %k128 to i64
  %kn = icmp slt i64 %k, 0
  br i1 %kn, label %copy, label %main

copy:
  %cp = call ptr @__bi_copy(ptr %0)
  ret ptr %cp

main:
  %sg = load i32, ptr %0, align 8
  %lp = getelementptr inbounds nuw i8, ptr %0, i64 8
  %na = load i64, ptr %lp, align 8
  %alp0 = getelementptr inbounds nuw i8, ptr %0, i64 16
  %al = load ptr, ptr %alp0, align 8
  %ws = lshr i64 %k, 5
  %bs = and i64 %k, 31
  %inv = sub i64 32, %bs
  %nsub = sub i64 %na, %ws
  %nle = icmp sle i64 %nsub, 0
  br i1 %nle, label %zero, label %go

zero:
  %zbuf = call noalias ptr @calloc(i64 1, i64 4)
  %zout = call noalias ptr @malloc(i64 24)
  store i32 0, ptr %zout, align 8
  %zop = getelementptr inbounds nuw i8, ptr %zout, i64 8
  store i64 1, ptr %zop, align 8
  %zolp = getelementptr inbounds nuw i8, ptr %zout, i64 16
  store ptr %zbuf, ptr %zolp, align 8
  ret ptr %zout

go:
  %npad = add i64 %na, 1
  %src = call noalias ptr @calloc(i64 %npad, i64 4)
  %bytes = shl i64 %na, 2
  call void @llvm.memcpy.p0.p0.i64(ptr align 4 %src, ptr align 4 %al, i64 %bytes, i1 false)
  %buf = call noalias ptr @calloc(i64 %nsub, i64 4)
  br label %loop

loop:
  %i = phi i64 [ 0, %go ], [ %inext, %body ]
  %more = icmp ult i64 %i, %nsub
  br i1 %more, label %body, label %disc

body:
  %s1 = add i64 %i, %ws
  %p1 = getelementptr inbounds i32, ptr %src, i64 %s1
  %v1 = load i32, ptr %p1, align 4
  %v1z = zext i32 %v1 to i64
  %s2 = add i64 %s1, 1
  %p2 = getelementptr inbounds i32, ptr %src, i64 %s2
  %v2 = load i32, ptr %p2, align 4
  %v2z = zext i32 %v2 to i64
  %lo = lshr i64 %v1z, %bs
  %hi = lshr i64 %v2z, %inv
  %r = or i64 %lo, %hi
  %rt = trunc i64 %r to i32
  %dst = getelementptr inbounds i32, ptr %buf, i64 %i
  store i32 %rt, ptr %dst, align 4
  %inext = add i64 %i, 1
  br label %loop

disc:
  %lim = add i64 %ws, 1
  br label %loop2

loop2:
  %d = phi i64 [ 0, %disc ], [ %dnext, %body2 ]
  %acc = phi i64 [ 0, %disc ], [ %acc2, %body2 ]
  %dm = icmp ult i64 %d, %lim
  br i1 %dm, label %body2, label %dcmp

body2:
  %pd = getelementptr inbounds i32, ptr %src, i64 %d
  %vd = load i32, ptr %pd, align 4
  %vdz = zext i32 %vd to i64
  %islast = icmp eq i64 %d, %ws
  %mask = shl i64 1, %bs
  %mm = sub i64 %mask, 1
  %vm = and i64 %vdz, %mm
  %vv = select i1 %islast, i64 %vm, i64 %vdz
  %acc2 = or i64 %acc, %vv
  %dnext = add i64 %d, 1
  br label %loop2

dcmp:
  %discnz = icmp ne i64 %acc, 0
  %sneg = icmp eq i32 %sg, 1
  %doinc = and i1 %discnz, %sneg
  br i1 %doinc, label %incloop, label %trimhead

incloop:
  %j = phi i64 [ 0, %dcmp ], [ %jnext, %incbody ]
  %car = phi i64 [ 1, %dcmp ], [ %carnext, %incbody ]
  %jm = icmp ult i64 %j, %nsub
  br i1 %jm, label %incbody, label %trimhead

incbody:
  %pj = getelementptr inbounds i32, ptr %buf, i64 %j
  %vj = load i32, ptr %pj, align 4
  %vjz = zext i32 %vj to i64
  %sj = add i64 %vjz, %car
  %sjt = trunc i64 %sj to i32
  store i32 %sjt, ptr %pj, align 4
  %carnext = lshr i64 %sj, 32
  %jnext = add i64 %j, 1
  br label %incloop

trimhead:
  br label %trimloop

trimloop:
  %tl = phi i64 [ %nsub, %trimhead ], [ %tlm1, %tdec ]
  %isz = icmp ule i64 %tl, 1
  br i1 %isz, label %alloc, label %tcheck

tcheck:
  %tlm1 = sub i64 %tl, 1
  %tp = getelementptr inbounds i32, ptr %buf, i64 %tlm1
  %tv = load i32, ptr %tp, align 4
  %tis0 = icmp eq i32 %tv, 0
  br i1 %tis0, label %tdec, label %alloc

tdec:
  br label %trimloop

alloc:
  %fin = phi i64 [ %tl, %trimloop ], [ %tl, %tcheck ]
  %sgz = icmp eq i64 %fin, 0
  %sgf = select i1 %sgz, i32 0, i32 %sg
  %out = call noalias ptr @malloc(i64 24)
  store i32 %sgf, ptr %out, align 8
  %op = getelementptr inbounds nuw i8, ptr %out, i64 8
  store i64 %fin, ptr %op, align 8
  %olp = getelementptr inbounds nuw i8, ptr %out, i64 16
  store ptr %buf, ptr %olp, align 8
  ret ptr %out
}
