# Полный справочник команд модулей Vira (синтаксис + назначение)

Сгенерировано по актуальным файлам `runtime/prelude/*.lang` и `std/*.va` (после чистки модулей).

- **Канонических модулей:** 31 (+ составной `math` = `scalar` + `float`, зеркала `floatlib` → `float`, `strlib` → `str`)
- **Всего объявлений (с учётом пересечений):** 1140
- **Уникальных имён команд:** 1139 (пересечений между модулями: 1)
- Краткий обзор модулей: [MODULES.md](MODULES.md)

> **Примечание о типах:** в Vira `dyn i32[]`, `dyn i64[]`, `dyn str[]` — это тип **динамического массива** (а не боксинг каждого элемента в `dyn`).

### Пересечения имён между модулями

| Имя | Модули |
|---|---|
| `get` | `http`, `json` |

## Оглавление

- [arr_i32](#arr_i32) — 45 (`import arr_i32`)
- [arr_i64](#arr_i64) — 75 (`import arr_i64`)
- [bytes](#bytes) — 22 (`import bytes`)
- [date](#date) — 31 (`import date`)
- [float](#float) — 28 (`import float`)
- [frac](#frac) — 6 (`import frac`)
- [geom](#geom) — 53 (`import geom`)
- [graph](#graph) — 75 (`import graph`)
- [icplx](#icplx) — 5 (`import icplx`)
- [iset](#iset) — 29 (`import iset`)
- [mat](#mat) — 57 (`import mat`)
- [polynomial](#polynomial) — 5 (`import polynomial`)
- [prob](#prob) — 13 (`import prob`)
- [scalar](#scalar) — 168 (`import scalar`)
- [set](#set) — 11 (`import set`)
- [stats](#stats) — 22 (`import stats`)
- [str](#str) — 270 (`import str`)
- [strarr](#strarr) — 36 (`import strarr`)
- [utf8](#utf8) — 6 (`import utf8`)
- [collections](#collections) — 6 (`import "std/collections.va"`)
- [fs](#fs) — 13 (`import "std/fs.va"`)
- [http](#http) — 10 (`import "std/http.va"`)
- [json](#json) — 3 (`import "std/json.va"`)
- [logic](#logic) — 26 (`import "std/logic.va"`)
- [mathanalysis](#mathanalysis) — 44 (`import "std/mathanalysis.va"`)
- [olymp](#olymp) — 17 (`import "std/olymp.va"`)
- [path](#path) — 4 (`import "std/path.va"`)
- [process](#process) — 2 (`import "std/process.va"`)
- [regex](#regex) — 15 (`import "std/regex.va"`)
- [time](#time) — 3 (`import "std/time.va"`)
- [worm_vira](#worm_vira) — 40 (`import "std/worm_vira.va"`)

## arr_i32

Подключение: `import arr_i32` · Функций/объявлений: **45**

| Имя | Сигнатура |
|---|---|
| `i32arr_sum` | `i32 i32arr_sum(dyn i32[] a)` |
| `i32arr_min` | `i32 i32arr_min(dyn i32[] a)` |
| `i32arr_max` | `i32 i32arr_max(dyn i32[] a)` |
| `i32arr_avg_floor` | `i32 i32arr_avg_floor(dyn i32[] a)` |
| `i32arr_count` | `i32 i32arr_count(dyn i32[] a, i32 v)` |
| `i32arr_index_of` | `i32 i32arr_index_of(dyn i32[] a, i32 v)` |
| `i32arr_contains` | `i32 i32arr_contains(dyn i32[] a, i32 v)` |
| `i32arr_prefix_sums` | `dyn i32[] i32arr_prefix_sums(dyn i32[] a)` |
| `i32arr_deltas` | `dyn i32[] i32arr_deltas(dyn i32[] a)` |
| `i32arr_is_sorted` | `i32 i32arr_is_sorted(dyn i32[] a)` |
| `i32arr_reversed` | `dyn i32[] i32arr_reversed(dyn i32[] a)` |
| `i32arr_sorted_copy` | `dyn i32[] i32arr_sorted_copy(dyn i32[] a)` |
| `i32arr_sort_desc` | `dyn i32[] i32arr_sort_desc(dyn i32[] a)` |
| `i32arr_dedupe` | `dyn i32[] i32arr_dedupe(dyn i32[] a)` |
| `i32arr_median` | `i32 i32arr_median(dyn i32[] a)` |
| `i32arr_mode` | `i32 i32arr_mode(dyn i32[] a)` |
| `i32arr_dot` | `i32 i32arr_dot(dyn i32[] a, dyn i32[] b)` |
| `i32arr_rotate_left` | `dyn i32[] i32arr_rotate_left(dyn i32[] a, i64 k)` |
| `i32arr_kth_smallest` | `i32 i32arr_kth_smallest(dyn i32[] a, i64 k)` |
| `i32arr_kth_largest` | `i32 i32arr_kth_largest(dyn i32[] a, i64 k)` |
| `i32arr_sum_sq` | `i32 i32arr_sum_sq(dyn i32[] a)` |
| `i32arr_prod` | `i32 i32arr_prod(dyn i32[] a)` |
| `i32arr_has_duplicate` | `i32 i32arr_has_duplicate(dyn i32[] a)` |
| `i32arr_max_subarray_sum` | `i32 i32arr_max_subarray_sum(dyn i32[] a)` |
| `i32arr_two_sum_index` | `dyn i64[] i32arr_two_sum_index(dyn i32[] a, i32 target)` |
| `i32arr_majority_element` | `i32 i32arr_majority_element(dyn i32[] a)` |
| `i32arr_count_distinct` | `i64 i32arr_count_distinct(dyn i32[] a)` |
| `i32arr_range_sum` | `i32 i32arr_range_sum(dyn i32[] a, i64 lo, i64 hi)` |
| `i32arr_subarray_copy` | `dyn i32[] i32arr_subarray_copy(dyn i32[] a, i64 lo, i64 hi)` |
| `i32arr_insert_at` | `dyn i32[] i32arr_insert_at(dyn i32[] a, i64 idx, i32 v)` |
| `i32arr_remove_at` | `dyn i32[] i32arr_remove_at(dyn i32[] a, i64 idx)` |
| `i32arr_replace_all` | `dyn i32[] i32arr_replace_all(dyn i32[] a, i32 old_v, i32 new_v)` |
| `i32arr_lis_length` | `i64 i32arr_lis_length(dyn i32[] a)` |
| `i32arr_count_inversions` | `i64 i32arr_count_inversions(dyn i32[] a)` |
| `i32arr_is_sorted_desc` | `i32 i32arr_is_sorted_desc(dyn i32[] a)` |
| `i32arr_merge_sorted_copy` | `dyn i32[] i32arr_merge_sorted_copy(dyn i32[] a, dyn i32[] b)` |
| `i32arr_smallest_missing_positive` | `i32 i32arr_smallest_missing_positive(dyn i32[] a)` |
| `i32arr_last_index_of` | `i64 i32arr_last_index_of(dyn i32[] a, i32 v)` |
| `i32arr_take` | `dyn i32[] i32arr_take(dyn i32[] a, i64 n)` |
| `i32arr_drop` | `dyn i32[] i32arr_drop(dyn i32[] a, i64 n)` |
| `i32arr_concat_array_copy` | `dyn i32[] i32arr_concat_array_copy(dyn i32[] a, dyn i32[] b)` |
| `i32arr_lower_bound_sorted` | `i64 i32arr_lower_bound_sorted(dyn i32[] a, i32 v)` |
| `i32arr_upper_bound_sorted` | `i64 i32arr_upper_bound_sorted(dyn i32[] a, i32 v)` |
| `i32arr_binary_search_sorted` | `i64 i32arr_binary_search_sorted(dyn i32[] a, i32 v)` |
| `i32arr_sort_unique_copy` | `dyn i32[] i32arr_sort_unique_copy(dyn i32[] a)` |

## arr_i64

Подключение: `import arr_i64` · Функций/объявлений: **75**

| Имя | Сигнатура |
|---|---|
| `i64arr_sum` | `i64 i64arr_sum(dyn i64[] a)` |
| `i64arr_min` | `i64 i64arr_min(dyn i64[] a)` |
| `i64arr_max` | `i64 i64arr_max(dyn i64[] a)` |
| `i64arr_avg_floor` | `i64 i64arr_avg_floor(dyn i64[] a)` |
| `i64arr_count` | `i64 i64arr_count(dyn i64[] a, i64 v)` |
| `i64arr_index_of` | `i64 i64arr_index_of(dyn i64[] a, i64 v)` |
| `i64arr_contains` | `i32 i64arr_contains(dyn i64[] a, i64 v)` |
| `i64arr_prefix_sums` | `dyn i64[] i64arr_prefix_sums(dyn i64[] a)` |
| `i64arr_deltas` | `dyn i64[] i64arr_deltas(dyn i64[] a)` |
| `i64arr_window_sums` | `dyn i64[] i64arr_window_sums(dyn i64[] a, i64 k)` |
| `i64arr_is_sorted` | `i32 i64arr_is_sorted(dyn i64[] a)` |
| `i64arr_reversed` | `dyn i64[] i64arr_reversed(dyn i64[] a)` |
| `i64arr_sorted_copy` | `dyn i64[] i64arr_sorted_copy(dyn i64[] a)` |
| `i64arr_sort_desc` | `dyn i64[] i64arr_sort_desc(dyn i64[] a)` |
| `i64arr_dedupe` | `dyn i64[] i64arr_dedupe(dyn i64[] a)` |
| `i64arr_median` | `i64 i64arr_median(dyn i64[] a)` |
| `i64arr_mode` | `i64 i64arr_mode(dyn i64[] a)` |
| `i64arr_dot` | `i64 i64arr_dot(dyn i64[] a, dyn i64[] b)` |
| `i64arr_zip_sum` | `dyn i64[] i64arr_zip_sum(dyn i64[] a, dyn i64[] b)` |
| `i64arr_rotate_left` | `dyn i64[] i64arr_rotate_left(dyn i64[] a, i64 k)` |
| `i64arr_kth_smallest` | `i64 i64arr_kth_smallest(dyn i64[] a, i64 k)` |
| `i64arr_kth_largest` | `i64 i64arr_kth_largest(dyn i64[] a, i64 k)` |
| `i64arr_sum_sq` | `i64 i64arr_sum_sq(dyn i64[] a)` |
| `i64arr_prod` | `i64 i64arr_prod(dyn i64[] a)` |
| `i64arr_has_duplicate` | `i32 i64arr_has_duplicate(dyn i64[] a)` |
| `i64arr_max_subarray_sum` | `i64 i64arr_max_subarray_sum(dyn i64[] a)` |
| `i64arr_two_sum_index` | `dyn i64[] i64arr_two_sum_index(dyn i64[] a, i64 target)` |
| `i64arr_majority_element` | `i64 i64arr_majority_element(dyn i64[] a)` |
| `i64arr_is_palindrome_arr` | `i32 i64arr_is_palindrome_arr(dyn i64[] a)` |
| `i64arr_rotate_right_copy` | `dyn i64[] i64arr_rotate_right_copy(dyn i64[] a, i64 k)` |
| `i64arr_count_distinct` | `i64 i64arr_count_distinct(dyn i64[] a)` |
| `i64arr_range_sum` | `i64 i64arr_range_sum(dyn i64[] a, i64 lo, i64 hi)` |
| `i64arr_subarray_copy` | `dyn i64[] i64arr_subarray_copy(dyn i64[] a, i64 lo, i64 hi)` |
| `i64arr_insert_at` | `dyn i64[] i64arr_insert_at(dyn i64[] a, i64 idx, i64 v)` |
| `i64arr_remove_at` | `dyn i64[] i64arr_remove_at(dyn i64[] a, i64 idx)` |
| `i64arr_replace_all` | `dyn i64[] i64arr_replace_all(dyn i64[] a, i64 old_v, i64 new_v)` |
| `i64arr_prefix_xor` | `dyn i64[] i64arr_prefix_xor(dyn i64[] a)` |
| `i64arr_suffix_sums` | `dyn i64[] i64arr_suffix_sums(dyn i64[] a)` |
| `i64arr_djb2_hash` | `i64 i64arr_djb2_hash(dyn i64[] a)` |
| `i64arr_crc32_hash` | `i64 i64arr_crc32_hash(dyn i64[] a)` |
| `i64arr_fnv1a64_hash` | `i64 i64arr_fnv1a64_hash(dyn i64[] a)` |
| `i64arr_lis_length` | `i64 i64arr_lis_length(dyn i64[] a)` |
| `i64arr_count_inversions` | `i64 i64arr_count_inversions(dyn i64[] a)` |
| `i64arr_is_sorted_desc` | `i32 i64arr_is_sorted_desc(dyn i64[] a)` |
| `i64arr_merge_sorted_copy` | `dyn i64[] i64arr_merge_sorted_copy(dyn i64[] a, dyn i64[] b)` |
| `i64arr_intersect_sorted_copy` | `dyn i64[] i64arr_intersect_sorted_copy(dyn i64[] a, dyn i64[] b)` |
| `i64arr_union_sorted_copy` | `dyn i64[] i64arr_union_sorted_copy(dyn i64[] a, dyn i64[] b)` |
| `i64arr_difference_sorted_copy` | `dyn i64[] i64arr_difference_sorted_copy(dyn i64[] a, dyn i64[] b)` |
| `i64arr_smallest_missing_positive` | `i64 i64arr_smallest_missing_positive(dyn i64[] a)` |
| `i64arr_last_index_of` | `i64 i64arr_last_index_of(dyn i64[] a, i64 v)` |
| `i64arr_map_add` | `dyn i64[] i64arr_map_add(dyn i64[] a, i64 k)` |
| `i64arr_map_mul` | `dyn i64[] i64arr_map_mul(dyn i64[] a, i64 k)` |
| `i64arr_map_abs` | `dyn i64[] i64arr_map_abs(dyn i64[] a)` |
| `i64arr_map_square` | `dyn i64[] i64arr_map_square(dyn i64[] a)` |
| `i64arr_filter_even` | `dyn i64[] i64arr_filter_even(dyn i64[] a)` |
| `i64arr_filter_odd` | `dyn i64[] i64arr_filter_odd(dyn i64[] a)` |
| `i64arr_filter_pos` | `dyn i64[] i64arr_filter_pos(dyn i64[] a)` |
| `i64arr_filter_neg` | `dyn i64[] i64arr_filter_neg(dyn i64[] a)` |
| `i64arr_take` | `dyn i64[] i64arr_take(dyn i64[] a, i64 n)` |
| `i64arr_drop` | `dyn i64[] i64arr_drop(dyn i64[] a, i64 n)` |
| `i64arr_take_last` | `dyn i64[] i64arr_take_last(dyn i64[] a, i64 n)` |
| `i64arr_drop_last` | `dyn i64[] i64arr_drop_last(dyn i64[] a, i64 n)` |
| `i64arr_concat_array_copy` | `dyn i64[] i64arr_concat_array_copy(dyn i64[] a, dyn i64[] b)` |
| `i64arr_lower_bound_sorted` | `i64 i64arr_lower_bound_sorted(dyn i64[] a, i64 v)` |
| `i64arr_upper_bound_sorted` | `i64 i64arr_upper_bound_sorted(dyn i64[] a, i64 v)` |
| `i64arr_binary_search_sorted` | `i64 i64arr_binary_search_sorted(dyn i64[] a, i64 v)` |
| `i64arr_sort_unique_copy` | `dyn i64[] i64arr_sort_unique_copy(dyn i64[] a)` |
| `i64arr_rle_encode_flat` | `dyn i64[] i64arr_rle_encode_flat(dyn i64[] a)` |
| `i64arr_rle_decode_flat` | `dyn i64[] i64arr_rle_decode_flat(dyn i64[] a)` |
| `i64arr_is_permutation_of_i64` | `i64 i64arr_is_permutation_of_i64(dyn i64[] a, dyn i64[] b)` |
| `i64arr_dedupe_sorted_copy_i64` | `dyn i64[] i64arr_dedupe_sorted_copy_i64(dyn i64[] a)` |
| `i64arr_zip_sum_copy_i64` | `dyn i64[] i64arr_zip_sum_copy_i64(dyn i64[] a, dyn i64[] b)` |
| `i64arr_kth_smallest_i64` | `i64 i64arr_kth_smallest_i64(dyn i64[] a, i64 k)` |
| `i64arr_median2_two_sorted_i64` | `i64 i64arr_median2_two_sorted_i64(dyn i64[] a, dyn i64[] b)` |
| `i64arr_max_gap_sorted_i64` | `i64 i64arr_max_gap_sorted_i64(dyn i64[] a)` |

## bytes

Подключение: `import bytes` · Функций/объявлений: **22**

| Имя | Сигнатура |
|---|---|
| `bytes_sum_i64` | `i64 bytes_sum_i64(dyn i64[] a)` |
| `bytes_xor_all_i64` | `i64 bytes_xor_all_i64(dyn i64[] a)` |
| `bytes_to_hex_str_i64` | `str bytes_to_hex_str_i64(dyn i64[] a)` |
| `bytes_from_hex_str_i64` | `dyn i64[] bytes_from_hex_str_i64(str s)` |
| `bytes_histogram_i64` | `dyn i64[] bytes_histogram_i64(dyn i64[] a)` |
| `bytes_count_distinct_i64` | `i64 bytes_count_distinct_i64(dyn i64[] a)` |
| `bytes_most_frequent_i64` | `i64 bytes_most_frequent_i64(dyn i64[] a)` |
| `bytes_rle_encode_i64` | `dyn i64[] bytes_rle_encode_i64(dyn i64[] a)` |
| `bytes_rle_decode_i64` | `dyn i64[] bytes_rle_decode_i64(dyn i64[] a)` |
| `bytes_rotate_left_copy_i64` | `dyn i64[] bytes_rotate_left_copy_i64(dyn i64[] a, i64 k)` |
| `bytes_rotate_right_copy_i64` | `dyn i64[] bytes_rotate_right_copy_i64(dyn i64[] a, i64 k)` |
| `bytes_reverse_copy_i64` | `dyn i64[] bytes_reverse_copy_i64(dyn i64[] a)` |
| `bytes_count_byte_i64` | `i64 bytes_count_byte_i64(dyn i64[] a, i64 v)` |
| `bytes_index_of_i64` | `i64 bytes_index_of_i64(dyn i64[] a, i64 v)` |
| `bytes_last_index_of_i64` | `i64 bytes_last_index_of_i64(dyn i64[] a, i64 v)` |
| `bytes_take_i64` | `dyn i64[] bytes_take_i64(dyn i64[] a, i64 n)` |
| `bytes_drop_i64` | `dyn i64[] bytes_drop_i64(dyn i64[] a, i64 n)` |
| `bytes_take_last_i64` | `dyn i64[] bytes_take_last_i64(dyn i64[] a, i64 n)` |
| `bytes_drop_last_i64` | `dyn i64[] bytes_drop_last_i64(dyn i64[] a, i64 n)` |
| `bytes_concat_i64` | `dyn i64[] bytes_concat_i64(dyn i64[] a, dyn i64[] b)` |
| `bytes_slice_i64` | `dyn i64[] bytes_slice_i64(dyn i64[] a, i64 x, i64 y)` |
| `bytes_is_valid_i64` | `i32 bytes_is_valid_i64(dyn i64[] a)` |

## date

Подключение: `import date` · Функций/объявлений: **31**

| Имя | Сигнатура |
|---|---|
| `is_leap_year` | `i32 is_leap_year(i64 y)` |
| `days_in_month` | `i64 days_in_month(i64 y, i64 m)` |
| `days_from_civil` | `i64 days_from_civil(i64 y, i64 m, i64 d)` |
| `civil_from_days` | `dyn i64[] civil_from_days(i64 z)` |
| `weekday_from_days` | `i64 weekday_from_days(i64 z)` |
| `day_of_year` | `i64 day_of_year(i64 y, i64 m, i64 d)` |
| `date_add_days` | `dyn i64[] date_add_days(i64 y, i64 m, i64 d, i64 n)` |
| `format_iso_date` | `str format_iso_date(i64 y, i64 m, i64 d)` |
| `parse_iso_date` | `dyn i64[] parse_iso_date(str s)` |
| `weekday_name` | `str weekday_name(i64 z)` |
| `str_is_valid_time_str` | `i32 str_is_valid_time_str(str s)` |
| `str_parse_time_hms` | `dyn i64[] str_parse_time_hms(str s)` |
| `hms_to_seconds_i64` | `i64 hms_to_seconds_i64(i64 h, i64 m, i64 s)` |
| `seconds_to_hms_i64` | `dyn i64[] seconds_to_hms_i64(i64 sec)` |
| `time_add_seconds_str` | `str time_add_seconds_str(str s, i64 delta)` |
| `time_seconds_between_str` | `i64 time_seconds_between_str(str a, str b)` |
| `date_is_valid_ymd` | `i32 date_is_valid_ymd(i64 y, i64 m, i64 d)` |
| `date_days_between_iso` | `i64 date_days_between_iso(str a, str b)` |
| `date_add_days_iso` | `str date_add_days_iso(str s, i64 n)` |
| `date_add_months_ymd` | `dyn i64[] date_add_months_ymd(i64 y, i64 m, i64 d, i64 months)` |
| `date_add_months_iso` | `str date_add_months_iso(str s, i64 months)` |
| `date_add_years_ymd` | `dyn i64[] date_add_years_ymd(i64 y, i64 m, i64 d, i64 years)` |
| `date_quarter_i64` | `i64 date_quarter_i64(i64 m)` |
| `date_age_years_iso` | `i64 date_age_years_iso(str birth, str on)` |
| `str_format_duration_hms` | `str str_format_duration_hms(i64 sec)` |
| `ordinal_from_ymd` | `i64 ordinal_from_ymd(i64 y, i64 m, i64 d)` |
| `weekday_ymd` | `i64 weekday_ymd(i64 y, i64 m, i64 d)` |
| `days_in_year_i64` | `i64 days_in_year_i64(i64 y)` |
| `easter_ymd` | `dyn i64[] easter_ymd(i64 y)` |
| `date_sub_days_iso` | `str date_sub_days_iso(str s, i64 n)` |
| `date_is_weekend_iso` | `i32 date_is_weekend_iso(str s)` |

## float

Подключение: `import float` · Функций/объявлений: **28**

| Имя | Сигнатура |
|---|---|
| `f_is_nan` | `i32 f_is_nan(double x)` |
| `f_sigmoid` | `double f_sigmoid(double x)` |
| `f_softplus` | `double f_softplus(double x)` |
| `f_smoothstep` | `double f_smoothstep(double x)` |
| `f_angle_norm` | `double f_angle_norm(double x)` |
| `f_dist` | `double f_dist(double x1, double y1, double x2, double y2)` |
| `f_dist3` | `double f_dist3(double x1, double y1, double z1, double x2, double y2, double z2)` |
| `f_quadratic_disc` | `double f_quadratic_disc(double a, double b, double c)` |
| `f_circle_area` | `double f_circle_area(double r)` |
| `f_sphere_volume` | `double f_sphere_volume(double r)` |
| `f_lerp_d` | `double f_lerp_d(double a, double b, double t)` |
| `f_clamp_d` | `double f_clamp_d(double x, double lo, double hi)` |
| `f_inverse_lerp_d` | `double f_inverse_lerp_d(double a, double b, double x)` |
| `f_remap_d` | `double f_remap_d(double x, double in0, double in1, double out0, double out1)` |
| `f_sign_d` | `double f_sign_d(double x)` |
| `f_abs_d` | `double f_abs_d(double x)` |
| `f_min_d` | `double f_min_d(double a, double b)` |
| `f_max_d` | `double f_max_d(double a, double b)` |
| `f_deg_to_rad_d` | `double f_deg_to_rad_d(double x)` |
| `f_rad_to_deg_d` | `double f_rad_to_deg_d(double x)` |
| `f_hypot2d_d` | `double f_hypot2d_d(double x, double y)` |
| `f_frac_part_d` | `double f_frac_part_d(double x)` |
| `f_is_integer_d` | `i32 f_is_integer_d(double x)` |
| `f_nearly_equal_d` | `i32 f_nearly_equal_d(double a, double b, double eps)` |
| `f_wrap_degrees_d` | `double f_wrap_degrees_d(double x)` |
| `f_shortest_angle_diff_deg_d` | `double f_shortest_angle_diff_deg_d(double a, double b)` |
| `f_smootherstep_d` | `double f_smootherstep_d(double x)` |
| `f_gaussian_d` | `double f_gaussian_d(double x, double mu, double sigma)` |

## frac

Подключение: `import frac` · Функций/объявлений: **6**

| Имя | Сигнатура |
|---|---|
| `frac_make_i64` | `dyn i64[] frac_make_i64(i64 n, i64 d)` |
| `frac_add_i64` | `dyn i64[] frac_add_i64(dyn i64[] a, dyn i64[] b)` |
| `frac_sub_i64` | `dyn i64[] frac_sub_i64(dyn i64[] a, dyn i64[] b)` |
| `frac_mul_i64` | `dyn i64[] frac_mul_i64(dyn i64[] a, dyn i64[] b)` |
| `frac_div_i64` | `dyn i64[] frac_div_i64(dyn i64[] a, dyn i64[] b)` |
| `frac_cmp_i64` | `i64 frac_cmp_i64(dyn i64[] a, dyn i64[] b)` |

## geom

Подключение: `import geom` · Функций/объявлений: **53**

| Имя | Сигнатура |
|---|---|
| `rect_area_i64` | `i64 rect_area_i64(i64 w, i64 h)` |
| `rect_perimeter_i64` | `i64 rect_perimeter_i64(i64 w, i64 h)` |
| `grid_max_subrect_sum_i64` | `i64 grid_max_subrect_sum_i64(dyn i64[] grid, i64 r, i64 c)` |
| `pt_dx_i64` | `i64 pt_dx_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `pt_dy_i64` | `i64 pt_dy_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `pt_manhattan_i64` | `i64 pt_manhattan_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `pt_dist_sq_i64` | `i64 pt_dist_sq_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `pt_mid_x_i64` | `i64 pt_mid_x_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `pt_mid_y_i64` | `i64 pt_mid_y_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `pt_rot90_ccw_x_i64` | `i64 pt_rot90_ccw_x_i64(i64 x, i64 y)` |
| `pt_rot90_ccw_y_i64` | `i64 pt_rot90_ccw_y_i64(i64 x, i64 y)` |
| `pt_rot90_cw_x_i64` | `i64 pt_rot90_cw_x_i64(i64 x, i64 y)` |
| `pt_rot90_cw_y_i64` | `i64 pt_rot90_cw_y_i64(i64 x, i64 y)` |
| `pt_dot_i64` | `i64 pt_dot_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `pt_cross_i64` | `i64 pt_cross_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `seg_len_sq_i64` | `i64 seg_len_sq_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `seg_manhattan_i64` | `i64 seg_manhattan_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `seg_orientation_i64` | `i64 seg_orientation_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3)` |
| `seg_dot_i64` | `i64 seg_dot_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3)` |
| `seg_parallel_i64` | `i64 seg_parallel_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3, i64 x4, i64 y4)` |
| `seg_perpendicular_i64` | `i64 seg_perpendicular_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3, i64 x4, i64 y4)` |
| `seg_point_on_i64` | `i64 seg_point_on_i64(i64 px, i64 py, i64 x1, i64 y1, i64 x2, i64 y2)` |
| `seg_intersects_i64` | `i64 seg_intersects_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3, i64 x4, i64 y4)` |
| `seg_proper_intersects_i64` | `i64 seg_proper_intersects_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3, i64 x4, i64 y4)` |
| `seg_lattice_count_i64` | `i64 seg_lattice_count_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `tri_area2_signed_i64` | `i64 tri_area2_signed_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3)` |
| `tri_area2_abs_i64` | `i64 tri_area2_abs_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3)` |
| `tri_is_right_i64` | `i64 tri_is_right_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3)` |
| `tri_centroid_x_i64` | `i64 tri_centroid_x_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3)` |
| `tri_centroid_y_i64` | `i64 tri_centroid_y_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3)` |
| `tri_point_on_side_i64` | `i64 tri_point_on_side_i64(i64 px, i64 py, i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3)` |
| `tri_point_inside_i64` | `i64 tri_point_inside_i64(i64 px, i64 py, i64 x1, i64 y1, i64 x2, i64 y2, i64 x3, i64 y3)` |
| `poly_area2_signed_i64` | `i64 poly_area2_signed_i64(dyn i64[] p)` |
| `poly_area2_abs_i64` | `i64 poly_area2_abs_i64(dyn i64[] p)` |
| `poly_is_convex_i64` | `i64 poly_is_convex_i64(dyn i64[] p)` |
| `poly_point_on_boundary_i64` | `i64 poly_point_on_boundary_i64(dyn i64[] p, i64 px, i64 py)` |
| `poly_point_inside_i64` | `i64 poly_point_inside_i64(dyn i64[] p, i64 px, i64 py)` |
| `rect_contains_point_i64` | `i64 rect_contains_point_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 px, i64 py)` |
| `rect_contains_rect_i64` | `i64 rect_contains_rect_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2)` |
| `rect_intersects_i64` | `i64 rect_intersects_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2)` |
| `rect_intersection_width_i64` | `i64 rect_intersection_width_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2)` |
| `rect_intersection_height_i64` | `i64 rect_intersection_height_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2)` |
| `rect_intersection_area_i64` | `i64 rect_intersection_area_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2)` |
| `rect_union_area_i64` | `i64 rect_union_area_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2)` |
| `rect_center_x_i64` | `i64 rect_center_x_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `rect_center_y_i64` | `i64 rect_center_y_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `rect_diagonal_sq_i64` | `i64 rect_diagonal_sq_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `rect_adjacent_i64` | `i64 rect_adjacent_i64(i64 x1, i64 y1, i64 x2, i64 y2, i64 a1, i64 b1, i64 a2, i64 b2)` |
| `circle_point_class_i64` | `i64 circle_point_class_i64(i64 cx, i64 cy, i64 r, i64 px, i64 py)` |
| `circle_chord_len_sq_i64` | `i64 circle_chord_len_sq_i64(i64 cx, i64 cy, i64 r, i64 d)` |
| `circle_lattice_on_count_i64` | `i64 circle_lattice_on_count_i64(i64 cx, i64 cy, i64 r)` |
| `circle_lattice_inside_count_i64` | `i64 circle_lattice_inside_count_i64(i64 cx, i64 cy, i64 r)` |
| `circle_intersect_count_i64` | `i64 circle_intersect_count_i64(i64 c1x, i64 c1y, i64 r1, i64 c2x, i64 c2y, i64 r2)` |

## graph

Подключение: `import graph` · Функций/объявлений: **75**

| Имя | Сигнатура |
|---|---|
| `graph_bfs_distances_i64` | `dyn i64[] graph_bfs_distances_i64(dyn i64[] adj, i64 n, i64 src)` |
| `graph_bfs_order_i64` | `dyn i64[] graph_bfs_order_i64(dyn i64[] adj, i64 n, i64 start)` |
| `graph_dfs_order_i64` | `dyn i64[] graph_dfs_order_i64(dyn i64[] adj, i64 n, i64 start)` |
| `graph_shortest_path_len_i64` | `i64 graph_shortest_path_len_i64(dyn i64[] adj, i64 n, i64 src, i64 dst)` |
| `graph_count_components_i64` | `i64 graph_count_components_i64(dyn i64[] adj, i64 n)` |
| `graph_is_connected_i64` | `i32 graph_is_connected_i64(dyn i64[] adj, i64 n)` |
| `graph_edge_count_i64` | `i64 graph_edge_count_i64(dyn i64[] adj, i64 n)` |
| `graph_out_degrees_i64` | `dyn i64[] graph_out_degrees_i64(dyn i64[] adj, i64 n)` |
| `graph_in_degrees_i64` | `dyn i64[] graph_in_degrees_i64(dyn i64[] adj, i64 n)` |
| `graph_topo_order_i64` | `dyn i64[] graph_topo_order_i64(dyn i64[] adj, i64 n)` |
| `graph_has_cycle_directed_i64` | `i32 graph_has_cycle_directed_i64(dyn i64[] adj, i64 n)` |
| `graph_is_bipartite_i64` | `i32 graph_is_bipartite_i64(dyn i64[] adj, i64 n)` |
| `graph_diameter_i64` | `i64 graph_diameter_i64(dyn i64[] adj, i64 n)` |
| `graph_reachable_pairs_i64` | `i64 graph_reachable_pairs_i64(dyn i64[] adj, i64 n)` |
| `graph_is_tree_i64` | `i32 graph_is_tree_i64(dyn i64[] adj, i64 n)` |
| `graph_has_cycle_undirected_i64` | `i32 graph_has_cycle_undirected_i64(dyn i64[] adj, i64 n)` |
| `graph_dijkstra_distances_i64` | `dyn i64[] graph_dijkstra_distances_i64(dyn i64[] wmat, i64 n, i64 src)` |
| `graph_dijkstra_path_i64` | `dyn i64[] graph_dijkstra_path_i64(dyn i64[] wmat, i64 n, i64 src, i64 dst)` |
| `graph_bellman_ford_i64` | `dyn i64[] graph_bellman_ford_i64(dyn i64[] wmat, i64 n, i64 src)` |
| `graph_floyd_warshall_i64` | `dyn i64[] graph_floyd_warshall_i64(dyn i64[] wmat, i64 n)` |
| `graph_floyd_distance_i64` | `i64 graph_floyd_distance_i64(dyn i64[] wmat, i64 n, i64 src, i64 dst)` |
| `graph_prim_parents_i64` | `dyn i64[] graph_prim_parents_i64(dyn i64[] wmat, i64 n)` |
| `graph_prim_mst_cost_i64` | `i64 graph_prim_mst_cost_i64(dyn i64[] wmat, i64 n)` |
| `graph_kruskal_mst_cost_i64` | `i64 graph_kruskal_mst_cost_i64(dyn i64[] wmat, i64 n)` |
| `graph_weighted_edge_sum_i64` | `i64 graph_weighted_edge_sum_i64(dyn i64[] wmat, i64 n)` |
| `graph_min_edge_weight_i64` | `i64 graph_min_edge_weight_i64(dyn i64[] wmat, i64 n)` |
| `graph_max_edge_weight_i64` | `i64 graph_max_edge_weight_i64(dyn i64[] wmat, i64 n)` |
| `graph_is_strongly_connected_i64` | `i32 graph_is_strongly_connected_i64(dyn i64[] adj, i64 n)` |
| `graph_transitive_closure_i64` | `dyn i64[] graph_transitive_closure_i64(dyn i64[] adj, i64 n)` |
| `graph_shortest_path_count_i64` | `i64 graph_shortest_path_count_i64(dyn i64[] adj, i64 n, i64 src, i64 dst)` |
| `graph_multi_bfs_distances_i64` | `dyn i64[] graph_multi_bfs_distances_i64(dyn i64[] adj, i64 n, dyn i64[] sources)` |
| `graph_longest_path_dag_i64` | `i64 graph_longest_path_dag_i64(dyn i64[] wmat, i64 n, i64 src)` |
| `graph_reverse_edges_copy_i64` | `dyn i64[] graph_reverse_edges_copy_i64(dyn i64[] adj, i64 n)` |
| `graph_is_symmetric_adj_i64` | `i32 graph_is_symmetric_adj_i64(dyn i64[] adj, i64 n)` |
| `graph_has_self_loop_i64` | `i32 graph_has_self_loop_i64(dyn i64[] adj, i64 n)` |
| `graph_self_loop_count_i64` | `i64 graph_self_loop_count_i64(dyn i64[] adj, i64 n)` |
| `graph_leaves_i64` | `dyn i64[] graph_leaves_i64(dyn i64[] adj, i64 n)` |
| `graph_isolated_vertices_i64` | `dyn i64[] graph_isolated_vertices_i64(dyn i64[] adj, i64 n)` |
| `graph_vertices_by_degree_desc_i64` | `dyn i64[] graph_vertices_by_degree_desc_i64(dyn i64[] adj, i64 n)` |
| `graph_eulerian_circuit_undirected_i64` | `i32 graph_eulerian_circuit_undirected_i64(dyn i64[] adj, i64 n)` |
| `graph_eulerian_path_undirected_i64` | `i32 graph_eulerian_path_undirected_i64(dyn i64[] adj, i64 n)` |
| `graph_eulerian_circuit_directed_i64` | `i32 graph_eulerian_circuit_directed_i64(dyn i64[] adj, i64 n)` |
| `graph_eulerian_path_directed_i64` | `i32 graph_eulerian_path_directed_i64(dyn i64[] adj, i64 n)` |
| `graph_triangle_count_undirected_i64` | `i64 graph_triangle_count_undirected_i64(dyn i64[] adj, i64 n)` |
| `graph_triangles_flat_i64` | `dyn i64[] graph_triangles_flat_i64(dyn i64[] adj, i64 n)` |
| `graph_bridges_flat_i64` | `dyn i64[] graph_bridges_flat_i64(dyn i64[] adj, i64 n)` |
| `graph_articulation_points_i64` | `dyn i64[] graph_articulation_points_i64(dyn i64[] adj, i64 n)` |
| `graph_greedy_coloring_i64` | `dyn i64[] graph_greedy_coloring_i64(dyn i64[] adj, i64 n)` |
| `graph_color_by_degree_i64` | `dyn i64[] graph_color_by_degree_i64(dyn i64[] adj, i64 n)` |
| `graph_chromatic_upper_i64` | `i64 graph_chromatic_upper_i64(dyn i64[] adj, i64 n)` |
| `graph_is_valid_coloring_i64` | `i32 graph_is_valid_coloring_i64(dyn i64[] adj, i64 n, dyn i64[] colors)` |
| `graph_eccentricities_i64` | `dyn i64[] graph_eccentricities_i64(dyn i64[] adj, i64 n)` |
| `graph_radius_i64` | `i64 graph_radius_i64(dyn i64[] adj, i64 n)` |
| `graph_center_vertices_i64` | `dyn i64[] graph_center_vertices_i64(dyn i64[] adj, i64 n)` |
| `graph_all_pairs_distances_flat_i64` | `dyn i64[] graph_all_pairs_distances_flat_i64(dyn i64[] adj, i64 n)` |
| `graph_reachable_set_i64` | `dyn i64[] graph_reachable_set_i64(dyn i64[] adj, i64 n, i64 src)` |
| `graph_scc_ids_i64` | `dyn i64[] graph_scc_ids_i64(dyn i64[] adj, i64 n)` |
| `graph_condensation_edge_count_i64` | `i64 graph_condensation_edge_count_i64(dyn i64[] adj, i64 n)` |
| `graph_topological_levels_i64` | `dyn i64[] graph_topological_levels_i64(dyn i64[] adj, i64 n)` |
| `graph_hamiltonian_path_exists_i64` | `i32 graph_hamiltonian_path_exists_i64(dyn i64[] adj, i64 n)` |
| `graph_tsp_bruteforce_i64` | `i64 graph_tsp_bruteforce_i64(dyn i64[] wmat, i64 n)` |
| `graph_tsp_path_bruteforce_i64` | `dyn i64[] graph_tsp_path_bruteforce_i64(dyn i64[] wmat, i64 n)` |
| `graph_tsp_cycle_path_i64` | `dyn i64[] graph_tsp_cycle_path_i64(dyn i64[] wmat, i64 n)` |
| `graph_common_neighbors_i64` | `dyn i64[] graph_common_neighbors_i64(dyn i64[] adj, i64 n, i64 u, i64 v)` |
| `graph_common_neighbor_count_i64` | `i64 graph_common_neighbor_count_i64(dyn i64[] adj, i64 n, i64 u, i64 v)` |
| `graph_neighbors_flat_i64` | `dyn i64[] graph_neighbors_flat_i64(dyn i64[] adj, i64 n, i64 v)` |
| `graph_in_neighbors_flat_i64` | `dyn i64[] graph_in_neighbors_flat_i64(dyn i64[] adj, i64 n, i64 v)` |
| `graph_distance_sum_i64` | `i64 graph_distance_sum_i64(dyn i64[] adj, i64 n, i64 src)` |
| `graph_undirected_edge_count_i64` | `i64 graph_undirected_edge_count_i64(dyn i64[] adj, i64 n)` |
| `graph_bfs_path_i64` | `dyn i64[] graph_bfs_path_i64(dyn i64[] adj, i64 n, i64 src, i64 dst)` |
| `graph_component_labels_i64` | `dyn i64[] graph_component_labels_i64(dyn i64[] adj, i64 n)` |
| `graph_min_degree_vertex_i64` | `i64 graph_min_degree_vertex_i64(dyn i64[] adj, i64 n)` |
| `graph_max_degree_vertex_i64` | `i64 graph_max_degree_vertex_i64(dyn i64[] adj, i64 n)` |
| `graph_is_complete_undirected_i64` | `i64 graph_is_complete_undirected_i64(dyn i64[] adj, i64 n)` |
| `graph_edges_flat_i64` | `dyn i64[] graph_edges_flat_i64(dyn i64[] adj, i64 n)` |

## icplx

Подключение: `import icplx` · Функций/объявлений: **5**

| Имя | Сигнатура |
|---|---|
| `icplx_add_i64` | `dyn i64[] icplx_add_i64(dyn i64[] a, dyn i64[] b)` |
| `icplx_sub_i64` | `dyn i64[] icplx_sub_i64(dyn i64[] a, dyn i64[] b)` |
| `icplx_mul_i64` | `dyn i64[] icplx_mul_i64(dyn i64[] a, dyn i64[] b)` |
| `icplx_conj_i64` | `dyn i64[] icplx_conj_i64(dyn i64[] a)` |
| `icplx_pow_i64` | `dyn i64[] icplx_pow_i64(dyn i64[] a, i64 k)` |

## iset

Подключение: `import iset` · Функций/объявлений: **29**

| Имя | Сигнатура |
|---|---|
| `iset_normalize_copy_i64` | `dyn i64[] iset_normalize_copy_i64(dyn i64[] a)` |
| `iset_contains_i64` | `i32 iset_contains_i64(dyn i64[] a, i64 v)` |
| `iset_union_copy_i64` | `dyn i64[] iset_union_copy_i64(dyn i64[] a, dyn i64[] b)` |
| `iset_intersect_copy_i64` | `dyn i64[] iset_intersect_copy_i64(dyn i64[] a, dyn i64[] b)` |
| `iset_diff_copy_i64` | `dyn i64[] iset_diff_copy_i64(dyn i64[] a, dyn i64[] b)` |
| `iset_symdiff_copy_i64` | `dyn i64[] iset_symdiff_copy_i64(dyn i64[] a, dyn i64[] b)` |
| `iset_subset_i64` | `i32 iset_subset_i64(dyn i64[] a, dyn i64[] b)` |
| `iset_superset_i64` | `i32 iset_superset_i64(dyn i64[] a, dyn i64[] b)` |
| `iset_equals_i64` | `i32 iset_equals_i64(dyn i64[] a, dyn i64[] b)` |
| `iset_disjoint_i64` | `i32 iset_disjoint_i64(dyn i64[] a, dyn i64[] b)` |
| `iset_insert_copy_i64` | `dyn i64[] iset_insert_copy_i64(dyn i64[] a, i64 v)` |
| `iset_remove_copy_i64` | `dyn i64[] iset_remove_copy_i64(dyn i64[] a, i64 v)` |
| `iset_toggle_copy_i64` | `dyn i64[] iset_toggle_copy_i64(dyn i64[] a, i64 v)` |
| `iset_from_range_i64` | `dyn i64[] iset_from_range_i64(i64 lo, i64 hi)` |
| `iset_to_bitmask_i64` | `i64 iset_to_bitmask_i64(dyn i64[] a)` |
| `iset_from_bitmask_i64` | `dyn i64[] iset_from_bitmask_i64(i64 mask)` |
| `iset_complement_copy_i64` | `dyn i64[] iset_complement_copy_i64(dyn i64[] a, dyn i64[] universe)` |
| `iset_cardinality_i64` | `i64 iset_cardinality_i64(dyn i64[] a)` |
| `iset_sum_i64` | `i64 iset_sum_i64(dyn i64[] a)` |
| `iset_min_i64` | `i64 iset_min_i64(dyn i64[] a)` |
| `iset_max_i64` | `i64 iset_max_i64(dyn i64[] a)` |
| `iset_cartesian_flat_i64` | `dyn i64[] iset_cartesian_flat_i64(dyn i64[] a, dyn i64[] b)` |
| `iset_powerset_flat_i64` | `dyn i64[] iset_powerset_flat_i64(dyn i64[] a)` |
| `iset_median_i64` | `i64 iset_median_i64(dyn i64[] a)` |
| `iset_is_empty_i64` | `i32 iset_is_empty_i64(dyn i64[] a)` |
| `iset_count_missing_i64` | `i64 iset_count_missing_i64(dyn i64[] a, i64 lo, i64 hi)` |
| `iset_smallest_missing_nonneg_i64` | `i64 iset_smallest_missing_nonneg_i64(dyn i64[] a)` |
| `iset_largest_gap_i64` | `i64 iset_largest_gap_i64(dyn i64[] a)` |
| `iset_sum_between_i64` | `i64 iset_sum_between_i64(dyn i64[] a, i64 lo, i64 hi)` |

## mat

Подключение: `import mat` · Функций/объявлений: **57**

| Имя | Сигнатура |
|---|---|
| `mat_transpose_i64` | `dyn i64[] mat_transpose_i64(dyn i64[] a, i64 r, i64 c)` |
| `mat_add_i64` | `dyn i64[] mat_add_i64(dyn i64[] a, dyn i64[] b)` |
| `mat_sub_i64` | `dyn i64[] mat_sub_i64(dyn i64[] a, dyn i64[] b)` |
| `mat_scale_i64` | `dyn i64[] mat_scale_i64(dyn i64[] a, i64 k)` |
| `mat_mul_vec_i64` | `dyn i64[] mat_mul_vec_i64(dyn i64[] a, i64 r, i64 c, dyn i64[] v)` |
| `mat_row_sum_i64` | `i64 mat_row_sum_i64(dyn i64[] a, i64 r, i64 c, i64 row)` |
| `mat_col_sum_i64` | `i64 mat_col_sum_i64(dyn i64[] a, i64 r, i64 c, i64 col)` |
| `mat_diag_sum_i64` | `i64 mat_diag_sum_i64(dyn i64[] a, i64 n)` |
| `mat_trace_i64` | `i64 mat_trace_i64(dyn i64[] a, i64 n)` |
| `mat_is_symmetric_i64` | `i32 mat_is_symmetric_i64(dyn i64[] a, i64 n)` |
| `mat_identity_i64` | `dyn i64[] mat_identity_i64(i64 n)` |
| `mat_rotate_cw_i64` | `dyn i64[] mat_rotate_cw_i64(dyn i64[] a, i64 n)` |
| `mat_flip_h_i64` | `dyn i64[] mat_flip_h_i64(dyn i64[] a, i64 r, i64 c)` |
| `mat_flip_v_i64` | `dyn i64[] mat_flip_v_i64(dyn i64[] a, i64 r, i64 c)` |
| `mat_mul_i64` | `dyn i64[] mat_mul_i64(dyn i64[] a, dyn i64[] b, i64 n)` |
| `mat_det2_i64` | `i64 mat_det2_i64(dyn i64[] a)` |
| `mat_det3_i64` | `i64 mat_det3_i64(dyn i64[] a)` |
| `mat_det4_i64` | `i64 mat_det4_i64(dyn i64[] a)` |
| `mat_rotate_ccw_i64` | `dyn i64[] mat_rotate_ccw_i64(dyn i64[] a, i64 n)` |
| `mat_swap_rows_copy_i64` | `dyn i64[] mat_swap_rows_copy_i64(dyn i64[] a, i64 r, i64 c, i64 r1, i64 r2)` |
| `mat_swap_cols_copy_i64` | `dyn i64[] mat_swap_cols_copy_i64(dyn i64[] a, i64 r, i64 c, i64 c1, i64 c2)` |
| `mat_add_scalar_i64` | `dyn i64[] mat_add_scalar_i64(dyn i64[] a, i64 k)` |
| `mat_submatrix_sum_i64` | `i64 mat_submatrix_sum_i64(dyn i64[] a, i64 r, i64 c, i64 r1, i64 c1, i64 r2, i64 c2)` |
| `mat_row_max_i64` | `i64 mat_row_max_i64(dyn i64[] a, i64 r, i64 c, i64 row)` |
| `mat_col_min_i64` | `i64 mat_col_min_i64(dyn i64[] a, i64 r, i64 c, i64 col)` |
| `mat_is_diagonal_i64` | `i32 mat_is_diagonal_i64(dyn i64[] a, i64 n)` |
| `mat_is_identity_i64` | `i32 mat_is_identity_i64(dyn i64[] a, i64 n)` |
| `mat_anti_diagonal_sum_i64` | `i64 mat_anti_diagonal_sum_i64(dyn i64[] a, i64 n)` |
| `mat_diagonal_product_i64` | `i64 mat_diagonal_product_i64(dyn i64[] a, i64 n)` |
| `mat_col_max_i64` | `i64 mat_col_max_i64(dyn i64[] a, i64 r, i64 c, i64 col)` |
| `mat_row_min_i64` | `i64 mat_row_min_i64(dyn i64[] a, i64 r, i64 c, i64 row)` |
| `mat_sum_all_i64` | `i64 mat_sum_all_i64(dyn i64[] a)` |
| `mat_sum_sq_entries_i64` | `i64 mat_sum_sq_entries_i64(dyn i64[] a)` |
| `mat_is_upper_triangular_i64` | `i32 mat_is_upper_triangular_i64(dyn i64[] a, i64 n)` |
| `mat_is_lower_triangular_i64` | `i32 mat_is_lower_triangular_i64(dyn i64[] a, i64 n)` |
| `mat_is_antisymmetric_i64` | `i32 mat_is_antisymmetric_i64(dyn i64[] a, i64 n)` |
| `mat_hadamard_product_i64` | `dyn i64[] mat_hadamard_product_i64(dyn i64[] a, dyn i64[] b)` |
| `mat_transpose_mul_self_i64` | `dyn i64[] mat_transpose_mul_self_i64(dyn i64[] a, i64 n)` |
| `mat_mul_transpose_self_i64` | `dyn i64[] mat_mul_transpose_self_i64(dyn i64[] a, i64 n)` |
| `mat_extract_row_i64` | `dyn i64[] mat_extract_row_i64(dyn i64[] a, i64 r, i64 c, i64 row)` |
| `mat_extract_col_i64` | `dyn i64[] mat_extract_col_i64(dyn i64[] a, i64 r, i64 c, i64 col)` |
| `mat_replace_row_copy_i64` | `dyn i64[] mat_replace_row_copy_i64(dyn i64[] a, i64 r, i64 c, i64 row, dyn i64[] repl)` |
| `mat_replace_col_copy_i64` | `dyn i64[] mat_replace_col_copy_i64(dyn i64[] a, i64 r, i64 c, i64 col, dyn i64[] repl)` |
| `mat_delete_row_copy_i64` | `dyn i64[] mat_delete_row_copy_i64(dyn i64[] a, i64 r, i64 c, i64 row)` |
| `mat_delete_col_copy_i64` | `dyn i64[] mat_delete_col_copy_i64(dyn i64[] a, i64 r, i64 c, i64 col)` |
| `mat_submatrix_copy_i64` | `dyn i64[] mat_submatrix_copy_i64(dyn i64[] a, i64 r, i64 c, i64 r1, i64 c1, i64 r2, i64 c2)` |
| `mat_determinant_bareiss_i64` | `i64 mat_determinant_bareiss_i64(dyn i64[] a, i64 n)` |
| `mat_cofactor_i64` | `i64 mat_cofactor_i64(dyn i64[] a, i64 n, i64 row, i64 col)` |
| `mat_adjugate2_i64` | `dyn i64[] mat_adjugate2_i64(dyn i64[] a)` |
| `mat_adjugate3_i64` | `dyn i64[] mat_adjugate3_i64(dyn i64[] a)` |
| `mat_laplacian_i64` | `dyn i64[] mat_laplacian_i64(dyn i64[] adj, i64 n)` |
| `mat_clamp_values_copy_i64` | `dyn i64[] mat_clamp_values_copy_i64(dyn i64[] a, i64 lo, i64 hi)` |
| `mat_abs_copy_i64` | `dyn i64[] mat_abs_copy_i64(dyn i64[] a)` |
| `mat_kronecker_i64` | `dyn i64[] mat_kronecker_i64(dyn i64[] a, i64 r1, i64 c1, dyn i64[] b, i64 r2, i64 c2)` |
| `mat_is_orthogonal_i64` | `i64 mat_is_orthogonal_i64(dyn i64[] a, i64 n)` |
| `mat_is_permutation_matrix_i64` | `i64 mat_is_permutation_matrix_i64(dyn i64[] a, i64 n)` |
| `mat_sum_abs_i64` | `i64 mat_sum_abs_i64(dyn i64[] a, i64 r, i64 c)` |

## polynomial

Подключение: `import polynomial` · Функций/объявлений: **5**

| Имя | Сигнатура |
|---|---|
| `polynomial_eval_i64` | `i64 polynomial_eval_i64(dyn i64[] c, i64 x)` |
| `polynomial_derivative_copy_i64` | `dyn i64[] polynomial_derivative_copy_i64(dyn i64[] c)` |
| `polynomial_add_copy_i64` | `dyn i64[] polynomial_add_copy_i64(dyn i64[] a, dyn i64[] b)` |
| `polynomial_mul_copy_i64` | `dyn i64[] polynomial_mul_copy_i64(dyn i64[] a, dyn i64[] b)` |
| `polynomial_trim_copy_i64` | `dyn i64[] polynomial_trim_copy_i64(dyn i64[] c)` |

## prob

Подключение: `import prob` · Функций/объявлений: **13**

| Имя | Сигнатура |
|---|---|
| `prob_mul_overflows_i64` | `i32 prob_mul_overflows_i64(i64 a, i64 b)` |
| `prob_pow_overflows_i64` | `i32 prob_pow_overflows_i64(i64 base, i64 n)` |
| `prob_binomial_pmf_x1000000_i64` | `i64 prob_binomial_pmf_x1000000_i64(i64 n, i64 k, i64 pn, i64 pd)` |
| `prob_binomial_cdf_le_x1000000_i64` | `i64 prob_binomial_cdf_le_x1000000_i64(i64 n, i64 k, i64 pn, i64 pd)` |
| `prob_at_least_one_success_x1000000_i64` | `i64 prob_at_least_one_success_x1000000_i64(i64 n, i64 pn, i64 pd)` |
| `prob_binomial_expected_x1000_i64` | `i64 prob_binomial_expected_x1000_i64(i64 n, i64 pn, i64 pd)` |
| `prob_binomial_variance_x1000000_i64` | `i64 prob_binomial_variance_x1000000_i64(i64 n, i64 pn, i64 pd)` |
| `prob_fraction_to_percent_x100_i64` | `i64 prob_fraction_to_percent_x100_i64(i64 num, i64 den)` |
| `prob_and_independent_x1000000_i64` | `i64 prob_and_independent_x1000000_i64(i64 pn1, i64 pd1, i64 pn2, i64 pd2)` |
| `prob_or_independent_x1000000_i64` | `i64 prob_or_independent_x1000000_i64(i64 pn1, i64 pd1, i64 pn2, i64 pd2)` |
| `prob_conditional_x1000000_i64` | `i64 prob_conditional_x1000000_i64(i64 an, i64 ad, i64 bn, i64 bd)` |
| `prob_hypergeometric_expected_x1000_i64` | `i64 prob_hypergeometric_expected_x1000_i64(i64 N, i64 K, i64 n)` |
| `prob_negative_binomial_expected_x1000_i64` | `i64 prob_negative_binomial_expected_x1000_i64(i64 r, i64 pn, i64 pd)` |

## scalar

Подключение: `import scalar` · Функций/объявлений: **168**

| Имя | Сигнатура |
|---|---|
| `num_is_prime` | `i32 num_is_prime(i64 n)` |
| `primes_upto` | `dyn i64[] primes_upto(i64 n)` |
| `prime_pi` | `i64 prime_pi(i64 n)` |
| `nth_prime` | `i64 nth_prime(i64 k)` |
| `fib_i64` | `i64 fib_i64(i64 n)` |
| `fib_mod` | `i64 fib_mod(i64 n, i64 mod)` |
| `fib` | `bdecimal fib(i64 n)` |
| `bpow` | `bdecimal bpow(bdecimal base, i64 exp)` |
| `binomial` | `bdecimal binomial(i64 n, i64 k)` |
| `binomial_i64` | `i64 binomial_i64(i64 n, i64 k)` |
| `catalan_i64` | `i64 catalan_i64(i64 n)` |
| `modpow_i64` | `i64 modpow_i64(i64 base, i64 exp, i64 mod)` |
| `bezout_i64` | `dyn i64[] bezout_i64(i64 a, i64 b)` |
| `modinv_i64` | `i64 modinv_i64(i64 a, i64 mod)` |
| `gcd_arr_i64` | `i64 gcd_arr_i64(dyn i64[] a)` |
| `lcm_arr_i64` | `i64 lcm_arr_i64(dyn i64[] a)` |
| `icbrt_i64` | `i64 icbrt_i64(i64 n)` |
| `digit_count_i64` | `i64 digit_count_i64(i64 n)` |
| `digit_sum_i64` | `i64 digit_sum_i64(i64 n)` |
| `digit_reverse_i64` | `i64 digit_reverse_i64(i64 n)` |
| `num_is_palindrome` | `i32 num_is_palindrome(i64 n)` |
| `sum_1_to_n` | `i64 sum_1_to_n(i64 n)` |
| `is_square_i64` | `i32 is_square_i64(i64 n)` |
| `divisors_i64` | `dyn i64[] divisors_i64(i64 n)` |
| `divisor_count_i64` | `i64 divisor_count_i64(i64 n)` |
| `divisor_sum_i64` | `i64 divisor_sum_i64(i64 n)` |
| `aliquot_sum_i64` | `i64 aliquot_sum_i64(i64 n)` |
| `factorial_zeros` | `i64 factorial_zeros(i64 n)` |
| `trailing_zeros_num` | `i64 trailing_zeros_num(i64 n)` |
| `log2_floor_i64` | `i64 log2_floor_i64(i64 n)` |
| `log10_floor_i64` | `i64 log10_floor_i64(i64 n)` |
| `highest_set_bit` | `i64 highest_set_bit(i64 n)` |
| `lowest_set_bit` | `i64 lowest_set_bit(i64 n)` |
| `is_pow2_i64` | `i32 is_pow2_i64(i64 n)` |
| `next_pow2_i64` | `i64 next_pow2_i64(i64 n)` |
| `prev_pow2_i64` | `i64 prev_pow2_i64(i64 n)` |
| `reverse_bits_i64` | `i64 reverse_bits_i64(i64 x, i64 width)` |
| `gray_encode_i64` | `i64 gray_encode_i64(i64 x)` |
| `gray_decode_i64` | `i64 gray_decode_i64(i64 g)` |
| `clear_bit_i64` | `i64 clear_bit_i64(i64 x, i64 b)` |
| `toggle_bit_i64` | `i64 toggle_bit_i64(i64 x, i64 b)` |
| `test_bit_i64` | `i32 test_bit_i64(i64 x, i64 b)` |
| `math_pi` | `double math_pi()` |
| `math_e` | `double math_e()` |
| `manhattan_i64` | `i64 manhattan_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `chebyshev_i64` | `i64 chebyshev_i64(i64 x1, i64 y1, i64 x2, i64 y2)` |
| `rng_lcg_next` | `i64 rng_lcg_next(i64 x)` |
| `rng_create` | `dyn i64[] rng_create(i64 seed)` |
| `rng_int` | `i64 rng_int(dyn i64[] box, i64 lo, i64 hi)` |
| `splitmix64_next` | `i64 splitmix64_next(i64 x)` |
| `format_int_pad` | `str format_int_pad(i64 v, i64 width)` |
| `format_int_commas` | `str format_int_commas(i64 v)` |
| `pad_int_left` | `str pad_int_left(i64 v, i64 width, i32 c)` |
| `parse_i64_list` | `dyn i64[] parse_i64_list(str s)` |
| `join_i64_list` | `str join_i64_list(dyn i64[] a, str sep)` |
| `join_i32_list` | `str join_i32_list(dyn i32[] a, str sep)` |
| `int_to_base_str_i64` | `str int_to_base_str_i64(i64 x, i64 base)` |
| `hex_digit_val_i64` | `i64 hex_digit_val_i64(i32 c)` |
| `euler_phi_i64` | `i64 euler_phi_i64(i64 n)` |
| `mobius_i64` | `i64 mobius_i64(i64 n)` |
| `prime_factorization_flat_i64` | `dyn i64[] prime_factorization_flat_i64(i64 n)` |
| `smallest_prime_factor_i64` | `i64 smallest_prime_factor_i64(i64 n)` |
| `largest_prime_factor_i64` | `i64 largest_prime_factor_i64(i64 n)` |
| `next_prime_i64` | `i64 next_prime_i64(i64 n)` |
| `prev_prime_i64` | `i64 prev_prime_i64(i64 n)` |
| `jacobi_symbol_i64` | `i64 jacobi_symbol_i64(i64 a, i64 n)` |
| `legendre_symbol_i64` | `i64 legendre_symbol_i64(i64 a, i64 p)` |
| `smallest_primitive_root_i64` | `i64 smallest_primitive_root_i64(i64 p)` |
| `multiplicative_order_i64` | `i64 multiplicative_order_i64(i64 a, i64 m)` |
| `multinomial_i64` | `i64 multinomial_i64(dyn i64[] counts)` |
| `stirling2_i64` | `i64 stirling2_i64(i64 n, i64 k)` |
| `bell_number_i64` | `i64 bell_number_i64(i64 n)` |
| `derangements_i64` | `i64 derangements_i64(i64 n)` |
| `partitions_i64` | `i64 partitions_i64(i64 n)` |
| `partitions_distinct_i64` | `i64 partitions_distinct_i64(i64 n)` |
| `fib_array_i64` | `dyn i64[] fib_array_i64(i64 n)` |
| `tribonacci_i64` | `i64 tribonacci_i64(i64 n)` |
| `lucas_i64` | `i64 lucas_i64(i64 n)` |
| `pell_i64` | `i64 pell_i64(i64 n)` |
| `tri_number_i64` | `i64 tri_number_i64(i64 k)` |
| `pascal_row_i64` | `dyn i64[] pascal_row_i64(i64 n)` |
| `central_binomial_i64` | `i64 central_binomial_i64(i64 n)` |
| `falling_factorial_i64` | `i64 falling_factorial_i64(i64 n, i64 k)` |
| `rising_factorial_i64` | `i64 rising_factorial_i64(i64 n, i64 k)` |
| `double_factorial_i64` | `i64 double_factorial_i64(i64 n)` |
| `popcount_i64` | `i64 popcount_i64(i64 x)` |
| `leading_zero_bits_i64` | `i64 leading_zero_bits_i64(i64 x)` |
| `bit_length_i64` | `i64 bit_length_i64(i64 x)` |
| `byteswap_i64` | `i64 byteswap_i64(i64 x)` |
| `rotate_left_bits_i64` | `i64 rotate_left_bits_i64(i64 x, i64 n)` |
| `rotate_right_bits_i64` | `i64 rotate_right_bits_i64(i64 x, i64 n)` |
| `isolate_lowest_bit_i64` | `i64 isolate_lowest_bit_i64(i64 x)` |
| `clear_lowest_bit_i64` | `i64 clear_lowest_bit_i64(i64 x)` |
| `next_combination_bits_i64` | `i64 next_combination_bits_i64(i64 x)` |
| `highest_bit_mask_i64` | `i64 highest_bit_mask_i64(i64 x)` |
| `coin_change_min_coins_i64` | `i64 coin_change_min_coins_i64(dyn i64[] coins, i64 amount)` |
| `coin_change_ways_i64` | `i64 coin_change_ways_i64(dyn i64[] coins, i64 amount)` |
| `knapsack_01_value_i64` | `i64 knapsack_01_value_i64(dyn i64[] weights, dyn i64[] values, i64 cap)` |
| `knapsack_01_items_i64` | `dyn i64[] knapsack_01_items_i64(dyn i64[] weights, dyn i64[] values, i64 cap)` |
| `min_path_sum_grid_i64` | `i64 min_path_sum_grid_i64(dyn i64[] grid, i64 r, i64 c)` |
| `max_path_sum_grid_i64` | `i64 max_path_sum_grid_i64(dyn i64[] grid, i64 r, i64 c)` |
| `max_nonoverlap_intervals_i64` | `i64 max_nonoverlap_intervals_i64(dyn i64[] starts, dyn i64[] ends)` |
| `interval_union_length_i64` | `i64 interval_union_length_i64(dyn i64[] starts, dyn i64[] ends)` |
| `lis_length_i64` | `i64 lis_length_i64(dyn i64[] a)` |
| `lds_length_i64` | `i64 lds_length_i64(dyn i64[] a)` |
| `lcs_length_str` | `i64 lcs_length_str(str a, str b)` |
| `lcs_str` | `str lcs_str(str a, str b)` |
| `edit_distance_str` | `i64 edit_distance_str(str a, str b)` |
| `longest_common_substring_len_str` | `i64 longest_common_substring_len_str(str a, str b)` |
| `longest_common_substring_str` | `str longest_common_substring_str(str a, str b)` |
| `wang_hash_i64` | `i64 wang_hash_i64(i64 x)` |
| `knuth_hash_32_i64` | `i64 knuth_hash_32_i64(i64 x)` |
| `gcd2_i64` | `i64 gcd2_i64(i64 a, i64 b)` |
| `lcm2_i64` | `i64 lcm2_i64(i64 a, i64 b)` |
| `factorial_i64` | `i64 factorial_i64(i64 n)` |
| `multifactorial_i64` | `i64 multifactorial_i64(i64 n, i64 k)` |
| `primorial_i64` | `i64 primorial_i64(i64 n)` |
| `pow_limit_i64` | `i64 pow_limit_i64(i64 base, i64 exp, i64 limit)` |
| `isqrt_i64` | `i64 isqrt_i64(i64 n)` |
| `int_nth_root_i64` | `i64 int_nth_root_i64(i64 n, i64 k)` |
| `perfect_power_parts_i64` | `dyn i64[] perfect_power_parts_i64(i64 n)` |
| `int_log_base_floor_i64` | `i64 int_log_base_floor_i64(i64 n, i64 base)` |
| `log2_ceil_i64` | `i64 log2_ceil_i64(i64 n)` |
| `addmod_i64` | `i64 addmod_i64(i64 a, i64 b, i64 mod)` |
| `mulmod_i64` | `i64 mulmod_i64(i64 a, i64 b, i64 mod)` |
| `powmod_i64` | `i64 powmod_i64(i64 base, i64 exp, i64 mod)` |
| `egcd_coeffs_i64` | `dyn i64[] egcd_coeffs_i64(i64 a, i64 b)` |
| `crt_i64` | `i64 crt_i64(i64 r1, i64 m1, i64 r2, i64 m2)` |
| `solve_congruence_i64` | `dyn i64[] solve_congruence_i64(i64 a, i64 b, i64 mod)` |
| `inv_mod_prime_i64` | `i64 inv_mod_prime_i64(i64 a, i64 p)` |
| `factorial_mod_prime_i64` | `i64 factorial_mod_prime_i64(i64 n, i64 p)` |
| `binomial_mod_prime_i64` | `i64 binomial_mod_prime_i64(i64 n, i64 k, i64 p)` |
| `sqrt_mod_prime_i64p3` | `i64 sqrt_mod_prime_i64p3(i64 a, i64 p)` |
| `tonelli_shanks_i64` | `i64 tonelli_shanks_i64(i64 a, i64 p)` |
| `discrete_log_i64` | `i64 discrete_log_i64(i64 g, i64 h, i64 p)` |
| `is_strong_pseudoprime_base_i64` | `i32 is_strong_pseudoprime_base_i64(i64 n, i64 a)` |
| `miller_rabin_i64` | `i32 miller_rabin_i64(i64 n)` |
| `order_mod_prime_i64` | `i64 order_mod_prime_i64(i64 g, i64 p)` |
| `prime_factors_with_exp_i64` | `dyn i64[] prime_factors_with_exp_i64(i64 n)` |
| `lcm_range_i64` | `i64 lcm_range_i64(i64 n)` |
| `digital_root_i64` | `i64 digital_root_i64(i64 n)` |
| `pow10_i64` | `i64 pow10_i64(i64 e)` |
| `exponent_of_two_i64` | `i64 exponent_of_two_i64(i64 n)` |
| `valuation_p_i64` | `i64 valuation_p_i64(i64 n, i64 p)` |
| `stirling1_i64` | `i64 stirling1_i64(i64 n, i64 k)` |
| `floor_sum_i64` | `i64 floor_sum_i64(i64 n, i64 m, i64 a, i64 b)` |
| `arith_series_sum_i64` | `i64 arith_series_sum_i64(i64 first, i64 last, i64 count)` |
| `geom_series_sum_i64` | `i64 geom_series_sum_i64(i64 first, i64 ratio, i64 count)` |
| `geom_series_mod_i64` | `i64 geom_series_mod_i64(i64 first, i64 ratio, i64 count, i64 mod)` |
| `sum_squares_upto_i64` | `i64 sum_squares_upto_i64(i64 n)` |
| `sum_cubes_upto_i64` | `i64 sum_cubes_upto_i64(i64 n)` |
| `sum_kth_powers_upto_i64` | `i64 sum_kth_powers_upto_i64(i64 n, i64 k)` |
| `codepoints_to_utf8_str_i64` | `str codepoints_to_utf8_str_i64(dyn i64[] cps)` |
| `int_to_binary_str_i64` | `str int_to_binary_str_i64(i64 v)` |
| `int_to_octal_str_i64` | `str int_to_octal_str_i64(i64 v)` |
| `int_to_hex_str_i64` | `str int_to_hex_str_i64(i64 v)` |
| `parse_binary_str_i64` | `i64 parse_binary_str_i64(str s)` |
| `parse_octal_str_i64` | `i64 parse_octal_str_i64(str s)` |
| `parse_hex_str_i64` | `i64 parse_hex_str_i64(str s)` |
| `parse_bool_str_i32` | `i32 parse_bool_str_i32(str s)` |
| `ymd_from_ordinal` | `dyn i64[] ymd_from_ordinal(i64 ord)` |
| `julian_day_number_ymd` | `i64 julian_day_number_ymd(i64 y, i64 m, i64 d)` |
| `ymd_from_julian_day_number` | `dyn i64[] ymd_from_julian_day_number(i64 jdn)` |
| `yyyymmdd_to_ordinal_i64` | `i64 yyyymmdd_to_ordinal_i64(i64 v)` |
| `yyyymmdd_from_ymd_i64` | `i64 yyyymmdd_from_ymd_i64(i64 y, i64 m, i64 d)` |
| `is_weekend_ymd` | `i32 is_weekend_ymd(i64 y, i64 m, i64 d)` |
| `sub_days_ymd` | `dyn i64[] sub_days_ymd(i64 y, i64 m, i64 d, i64 n)` |
| `month_name_str` | `str month_name_str(i64 m)` |

## set

Подключение: `import set` · Функций/объявлений: **11**

| Имя | Сигнатура |
|---|---|
| `set_bit_i64` | `i64 set_bit_i64(i64 x, i64 b)` |
| `set_from_i64` | `dyn i64[] set_from_i64(dyn i64[] a)` |
| `set_contains_i64` | `i32 set_contains_i64(dyn i64[] s, i64 v)` |
| `set_union_i64` | `dyn i64[] set_union_i64(dyn i64[] a, dyn i64[] b)` |
| `set_intersect_i64` | `dyn i64[] set_intersect_i64(dyn i64[] a, dyn i64[] b)` |
| `set_diff_i64` | `dyn i64[] set_diff_i64(dyn i64[] a, dyn i64[] b)` |
| `set_symdiff_i64` | `dyn i64[] set_symdiff_i64(dyn i64[] a, dyn i64[] b)` |
| `set_insert_i64` | `dyn i64[] set_insert_i64(dyn i64[] s, i64 v)` |
| `set_remove_i64` | `dyn i64[] set_remove_i64(dyn i64[] s, i64 v)` |
| `set_equals_i64` | `i32 set_equals_i64(dyn i64[] a, dyn i64[] b)` |
| `set_subset_i64` | `i32 set_subset_i64(dyn i64[] a, dyn i64[] b)` |

## stats

Подключение: `import stats` · Функций/объявлений: **22**

| Имя | Сигнатура |
|---|---|
| `stats_mean_trunc_i64` | `i64 stats_mean_trunc_i64(dyn i64[] a)` |
| `stats_median_low_i64` | `i64 stats_median_low_i64(dyn i64[] a)` |
| `stats_percentile_i64` | `i64 stats_percentile_i64(dyn i64[] a, i64 p)` |
| `stats_q1_i64` | `i64 stats_q1_i64(dyn i64[] a)` |
| `stats_q3_i64` | `i64 stats_q3_i64(dyn i64[] a)` |
| `stats_iqr_i64` | `i64 stats_iqr_i64(dyn i64[] a)` |
| `stats_mad_i64` | `i64 stats_mad_i64(dyn i64[] a)` |
| `stats_variance_sample_floor_i64` | `i64 stats_variance_sample_floor_i64(dyn i64[] a)` |
| `stats_stddev_pop_floor_i64` | `i64 stats_stddev_pop_floor_i64(dyn i64[] a)` |
| `stats_stddev_sample_floor_i64` | `i64 stats_stddev_sample_floor_i64(dyn i64[] a)` |
| `stats_rms_floor_i64` | `i64 stats_rms_floor_i64(dyn i64[] a)` |
| `stats_covariance_pop_x1000_i64` | `i64 stats_covariance_pop_x1000_i64(dyn i64[] a, dyn i64[] b)` |
| `stats_covariance_sample_x1000_i64` | `i64 stats_covariance_sample_x1000_i64(dyn i64[] a, dyn i64[] b)` |
| `stats_regression_slope_x1000000_i64` | `i64 stats_regression_slope_x1000000_i64(dyn i64[] a, dyn i64[] b)` |
| `stats_regression_intercept_x1000000_i64` | `i64 stats_regression_intercept_x1000000_i64(dyn i64[] a, dyn i64[] b)` |
| `stats_entropy_bits_x1000_i64` | `i64 stats_entropy_bits_x1000_i64(dyn i64[] a)` |
| `stats_harmonic_mean_x1000_i64` | `i64 stats_harmonic_mean_x1000_i64(dyn i64[] a)` |
| `stats_geometric_mean_x1000_i64` | `i64 stats_geometric_mean_x1000_i64(dyn i64[] a)` |
| `stats_skewness_x1000_i64` | `i64 stats_skewness_x1000_i64(dyn i64[] a)` |
| `stats_kurtosis_excess_x1000_i64` | `i64 stats_kurtosis_excess_x1000_i64(dyn i64[] a)` |
| `stats_range_i64` | `i64 stats_range_i64(dyn i64[] a)` |
| `stats_mode_smallest_i64` | `i64 stats_mode_smallest_i64(dyn i64[] a)` |

## str

Подключение: `import str` · Функций/объявлений: **270**

| Имя | Сигнатура |
|---|---|
| `str_contains` | `i32 str_contains(str s, str sub)` |
| `str_rfind` | `i64 str_rfind(str s, str sub)` |
| `str_count_occ` | `i64 str_count_occ(str s, str sub)` |
| `str_slice` | `str str_slice(str s, i64 a, i64 b)` |
| `str_take` | `str str_take(str s, i64 n)` |
| `str_drop` | `str str_drop(str s, i64 n)` |
| `str_take_last` | `str str_take_last(str s, i64 n)` |
| `str_drop_last` | `str str_drop_last(str s, i64 n)` |
| `str_trim_left` | `str str_trim_left(str s)` |
| `str_trim_right` | `str str_trim_right(str s)` |
| `str_trim_char` | `str str_trim_char(str s, i32 c)` |
| `str_trim_prefix` | `str str_trim_prefix(str s, str p)` |
| `str_trim_suffix` | `str str_trim_suffix(str s, str p)` |
| `str_ljust_c` | `str str_ljust_c(str s, i64 w, i32 c)` |
| `str_rjust_c` | `str str_rjust_c(str s, i64 w, i32 c)` |
| `str_center_c` | `str str_center_c(str s, i64 w, i32 c)` |
| `str_cmp` | `i64 str_cmp(str a, str b)` |
| `str_lower_code` | `i32 str_lower_code(i32 c)` |
| `str_upper_code` | `i32 str_upper_code(i32 c)` |
| `str_cmp_ci` | `i64 str_cmp_ci(str a, str b)` |
| `str_is_blank` | `i32 str_is_blank(str s)` |
| `str_is_lowercase` | `i32 str_is_lowercase(str s)` |
| `str_is_uppercase` | `i32 str_is_uppercase(str s)` |
| `str_count_char` | `i64 str_count_char(str s, i32 c)` |
| `str_index_char` | `i64 str_index_char(str s, i32 c)` |
| `str_rindex_char` | `i64 str_rindex_char(str s, i32 c)` |
| `str_remove_char` | `str str_remove_char(str s, i32 c)` |
| `str_replace_char` | `str str_replace_char(str s, i32 from_c, i32 to_c)` |
| `str_keep_range` | `str str_keep_range(str s, i32 lo, i32 hi)` |
| `str_digits_only` | `str str_digits_only(str s)` |
| `str_words` | `dyn str[] str_words(str s)` |
| `str_word_count` | `i64 str_word_count(str s)` |
| `str_nth_word` | `str str_nth_word(str s, i64 k)` |
| `str_reverse_words` | `str str_reverse_words(str s)` |
| `str_cap_first` | `str str_cap_first(str s)` |
| `str_lower_first` | `str str_lower_first(str s)` |
| `str_title` | `str str_title(str s)` |
| `str_trunc` | `str str_trunc(str s, i64 n)` |
| `str_to_codes` | `dyn i32[] str_to_codes(str s)` |
| `str_from_codes` | `str str_from_codes(dyn i32[] codes)` |
| `str_is_palindrome` | `i32 str_is_palindrome(str s)` |
| `str_longest_word` | `str str_longest_word(str s)` |
| `str_lines` | `dyn str[] str_lines(str s)` |
| `str_join_lines` | `str str_join_lines(dyn str[] lines)` |
| `str_hex_encode` | `str str_hex_encode(str s)` |
| `str_hex_decode` | `str str_hex_decode(str s)` |
| `str_base64_encode` | `str str_base64_encode(str s)` |
| `str_base64_val` | `i32 str_base64_val(i32 c)` |
| `str_base64_decode` | `str str_base64_decode(str s)` |
| `str_xor_byte` | `str str_xor_byte(str s, i32 k)` |
| `str_percent_encode` | `str str_percent_encode(str s)` |
| `str_percent_decode` | `str str_percent_decode(str s)` |
| `str_escape` | `str str_escape(str s)` |
| `str_unescape` | `str str_unescape(str s)` |
| `str_djb2` | `i64 str_djb2(str s)` |
| `str_sdbm` | `i64 str_sdbm(str s)` |
| `str_fnv1a64` | `i64 str_fnv1a64(str s)` |
| `str_fnv1a32` | `i64 str_fnv1a32(str s)` |
| `str_crc32` | `i64 str_crc32(str s)` |
| `str_adler32` | `i64 str_adler32(str s)` |
| `str_reverse` | `str str_reverse(str s)` |
| `str_count_upper` | `i64 str_count_upper(str s)` |
| `str_count_lower` | `i64 str_count_lower(str s)` |
| `str_is_all_digits` | `i32 str_is_all_digits(str s)` |
| `str_is_all_alpha` | `i32 str_is_all_alpha(str s)` |
| `str_is_all_alnum` | `i32 str_is_all_alnum(str s)` |
| `str_is_all_space` | `i32 str_is_all_space(str s)` |
| `str_has_digit` | `i32 str_has_digit(str s)` |
| `str_has_alpha` | `i32 str_has_alpha(str s)` |
| `str_starts_with_at` | `i32 str_starts_with_at(str s, i64 pos, str sub)` |
| `str_starts_with` | `i32 str_starts_with(str s, str sub)` |
| `str_ends_with` | `i32 str_ends_with(str s, str sub)` |
| `str_index_of_sub` | `i64 str_index_of_sub(str s, str sub)` |
| `str_last_index_of_sub` | `i64 str_last_index_of_sub(str s, str sub)` |
| `str_count_sub` | `i64 str_count_sub(str s, str sub)` |
| `str_replace_sub` | `str str_replace_sub(str s, str from, str to)` |
| `str_trim_ws` | `str str_trim_ws(str s)` |
| `str_repeat_str` | `str str_repeat_str(str s, i64 n)` |
| `str_is_valid_ident` | `i32 str_is_valid_ident(str s)` |
| `str_is_valid_int_str` | `i32 str_is_valid_int_str(str s)` |
| `str_to_snake` | `str str_to_snake(str s)` |
| `str_to_camel` | `str str_to_camel(str s)` |
| `str_slugify` | `str str_slugify(str s)` |
| `str_to_int_base_i64` | `i64 str_to_int_base_i64(str s, i64 base)` |
| `str_base32_encode` | `str str_base32_encode(str s)` |
| `str_base32_decode` | `str str_base32_decode(str s)` |
| `str_is_valid_ipv4` | `i32 str_is_valid_ipv4(str s)` |
| `str_ipv4_to_i64` | `i64 str_ipv4_to_i64(str s)` |
| `str_i64_to_ipv4` | `str str_i64_to_ipv4(i64 x)` |
| `str_is_valid_email` | `i32 str_is_valid_email(str s)` |
| `str_is_valid_hex_color` | `i32 str_is_valid_hex_color(str s)` |
| `str_parse_hex_color` | `dyn i64[] str_parse_hex_color(str s)` |
| `str_is_valid_uuid` | `i32 str_is_valid_uuid(str s)` |
| `str_parse_csv_line` | `dyn str[] str_parse_csv_line(str s)` |
| `str_quote` | `str str_quote(str s)` |
| `str_is_subsequence` | `i32 str_is_subsequence(str sub, str s)` |
| `str_is_anagram` | `i32 str_is_anagram(str a, str b)` |
| `str_rle_encode` | `str str_rle_encode(str s)` |
| `str_rle_decode` | `str str_rle_decode(str s)` |
| `str_min_rotation_index` | `i64 str_min_rotation_index(str s)` |
| `str_min_rotation` | `str str_min_rotation(str s)` |
| `str_is_rotation_str` | `i32 str_is_rotation_str(str a, str b)` |
| `str_count_overlapping` | `i64 str_count_overlapping(str s, str sub)` |
| `str_longest_unique_substring_len` | `i64 str_longest_unique_substring_len(str s)` |
| `str_first_unique_char` | `i64 str_first_unique_char(str s)` |
| `str_is_palindrome_range` | `i32 str_is_palindrome_range(str s, i64 lo, i64 hi)` |
| `str_longest_palindromic_substring` | `str str_longest_palindromic_substring(str s)` |
| `str_count_palindromic_substrings` | `i64 str_count_palindromic_substrings(str s)` |
| `str_min_palindrome_cuts` | `i64 str_min_palindrome_cuts(str s)` |
| `str_word_break_possible` | `i32 str_word_break_possible(str s, dyn str[] words)` |
| `str_common_prefix_len` | `i64 str_common_prefix_len(str a, str b)` |
| `str_common_suffix_len` | `i64 str_common_suffix_len(str a, str b)` |
| `str_common_prefix_str` | `str str_common_prefix_str(str a, str b)` |
| `str_common_suffix_str` | `str str_common_suffix_str(str a, str b)` |
| `str_fnv1_32` | `i64 str_fnv1_32(str s)` |
| `str_crc32c` | `i64 str_crc32c(str s)` |
| `str_jenkins_hash` | `i64 str_jenkins_hash(str s)` |
| `str_elf_hash` | `i64 str_elf_hash(str s)` |
| `str_bkdr_hash` | `i64 str_bkdr_hash(str s)` |
| `str_ap_hash` | `i64 str_ap_hash(str s)` |
| `str_js_hash` | `i64 str_js_hash(str s)` |
| `str_rs_hash` | `i64 str_rs_hash(str s)` |
| `str_fx_hash` | `i64 str_fx_hash(str s)` |
| `str_fnv64_rotate_hash` | `i64 str_fnv64_rotate_hash(str s)` |
| `str_first_digits_index` | `i64 str_first_digits_index(str s)` |
| `str_last_digits_index` | `i64 str_last_digits_index(str s)` |
| `str_nth_digits_index` | `i64 str_nth_digits_index(str s, i64 k)` |
| `str_has_digits` | `i32 str_has_digits(str s)` |
| `str_remove_digits_chars` | `str str_remove_digits_chars(str s)` |
| `str_keep_digits_chars` | `str str_keep_digits_chars(str s)` |
| `str_first_letters_index` | `i64 str_first_letters_index(str s)` |
| `str_last_letters_index` | `i64 str_last_letters_index(str s)` |
| `str_nth_letters_index` | `i64 str_nth_letters_index(str s, i64 k)` |
| `str_has_letters` | `i32 str_has_letters(str s)` |
| `str_remove_letters_chars` | `str str_remove_letters_chars(str s)` |
| `str_keep_letters_chars` | `str str_keep_letters_chars(str s)` |
| `str_first_alnum_index` | `i64 str_first_alnum_index(str s)` |
| `str_last_alnum_index` | `i64 str_last_alnum_index(str s)` |
| `str_nth_alnum_index` | `i64 str_nth_alnum_index(str s, i64 k)` |
| `str_has_alnum` | `i32 str_has_alnum(str s)` |
| `str_remove_alnum_chars` | `str str_remove_alnum_chars(str s)` |
| `str_keep_alnum_chars` | `str str_keep_alnum_chars(str s)` |
| `str_first_spaces_index` | `i64 str_first_spaces_index(str s)` |
| `str_last_spaces_index` | `i64 str_last_spaces_index(str s)` |
| `str_nth_spaces_index` | `i64 str_nth_spaces_index(str s, i64 k)` |
| `str_has_spaces` | `i32 str_has_spaces(str s)` |
| `str_remove_spaces_chars` | `str str_remove_spaces_chars(str s)` |
| `str_keep_spaces_chars` | `str str_keep_spaces_chars(str s)` |
| `str_first_punct_index` | `i64 str_first_punct_index(str s)` |
| `str_last_punct_index` | `i64 str_last_punct_index(str s)` |
| `str_nth_punct_index` | `i64 str_nth_punct_index(str s, i64 k)` |
| `str_has_punct` | `i32 str_has_punct(str s)` |
| `str_remove_punct_chars` | `str str_remove_punct_chars(str s)` |
| `str_keep_punct_chars` | `str str_keep_punct_chars(str s)` |
| `str_first_hexdigits_index` | `i64 str_first_hexdigits_index(str s)` |
| `str_last_hexdigits_index` | `i64 str_last_hexdigits_index(str s)` |
| `str_nth_hexdigits_index` | `i64 str_nth_hexdigits_index(str s, i64 k)` |
| `str_has_hexdigits` | `i32 str_has_hexdigits(str s)` |
| `str_remove_hexdigits_chars` | `str str_remove_hexdigits_chars(str s)` |
| `str_keep_hexdigits_chars` | `str str_keep_hexdigits_chars(str s)` |
| `str_first_bindigits_index` | `i64 str_first_bindigits_index(str s)` |
| `str_last_bindigits_index` | `i64 str_last_bindigits_index(str s)` |
| `str_nth_bindigits_index` | `i64 str_nth_bindigits_index(str s, i64 k)` |
| `str_has_bindigits` | `i32 str_has_bindigits(str s)` |
| `str_remove_bindigits_chars` | `str str_remove_bindigits_chars(str s)` |
| `str_keep_bindigits_chars` | `str str_keep_bindigits_chars(str s)` |
| `str_first_octdigits_index` | `i64 str_first_octdigits_index(str s)` |
| `str_last_octdigits_index` | `i64 str_last_octdigits_index(str s)` |
| `str_nth_octdigits_index` | `i64 str_nth_octdigits_index(str s, i64 k)` |
| `str_has_octdigits` | `i32 str_has_octdigits(str s)` |
| `str_remove_octdigits_chars` | `str str_remove_octdigits_chars(str s)` |
| `str_keep_octdigits_chars` | `str str_keep_octdigits_chars(str s)` |
| `str_first_newlines_index` | `i64 str_first_newlines_index(str s)` |
| `str_last_newlines_index` | `i64 str_last_newlines_index(str s)` |
| `str_nth_newlines_index` | `i64 str_nth_newlines_index(str s, i64 k)` |
| `str_has_newlines` | `i32 str_has_newlines(str s)` |
| `str_remove_newlines_chars` | `str str_remove_newlines_chars(str s)` |
| `str_keep_newlines_chars` | `str str_keep_newlines_chars(str s)` |
| `str_first_tabs_index` | `i64 str_first_tabs_index(str s)` |
| `str_last_tabs_index` | `i64 str_last_tabs_index(str s)` |
| `str_nth_tabs_index` | `i64 str_nth_tabs_index(str s, i64 k)` |
| `str_has_tabs` | `i32 str_has_tabs(str s)` |
| `str_remove_tabs_chars` | `str str_remove_tabs_chars(str s)` |
| `str_keep_tabs_chars` | `str str_keep_tabs_chars(str s)` |
| `str_first_uppercase_letters_index` | `i64 str_first_uppercase_letters_index(str s)` |
| `str_last_uppercase_letters_index` | `i64 str_last_uppercase_letters_index(str s)` |
| `str_nth_uppercase_letters_index` | `i64 str_nth_uppercase_letters_index(str s, i64 k)` |
| `str_has_uppercase_letters` | `i32 str_has_uppercase_letters(str s)` |
| `str_remove_uppercase_letters_chars` | `str str_remove_uppercase_letters_chars(str s)` |
| `str_keep_uppercase_letters_chars` | `str str_keep_uppercase_letters_chars(str s)` |
| `str_first_lowercase_letters_index` | `i64 str_first_lowercase_letters_index(str s)` |
| `str_last_lowercase_letters_index` | `i64 str_last_lowercase_letters_index(str s)` |
| `str_nth_lowercase_letters_index` | `i64 str_nth_lowercase_letters_index(str s, i64 k)` |
| `str_has_lowercase_letters` | `i32 str_has_lowercase_letters(str s)` |
| `str_remove_lowercase_letters_chars` | `str str_remove_lowercase_letters_chars(str s)` |
| `str_keep_lowercase_letters_chars` | `str str_keep_lowercase_letters_chars(str s)` |
| `str_first_vowel_index` | `i64 str_first_vowel_index(str s)` |
| `str_last_vowel_index` | `i64 str_last_vowel_index(str s)` |
| `str_first_consonant_index` | `i64 str_first_consonant_index(str s)` |
| `str_last_consonant_index` | `i64 str_last_consonant_index(str s)` |
| `str_remove_vowels` | `str str_remove_vowels(str s)` |
| `str_remove_consonants` | `str str_remove_consonants(str s)` |
| `str_reverse_vowels` | `str str_reverse_vowels(str s)` |
| `str_vowels_to_upper` | `str str_vowels_to_upper(str s)` |
| `str_longest_char_run_len` | `i64 str_longest_char_run_len(str s)` |
| `str_most_frequent_char` | `i32 str_most_frequent_char(str s)` |
| `str_rarest_char` | `i32 str_rarest_char(str s)` |
| `str_longest_consecutive_letters_len` | `i64 str_longest_consecutive_letters_len(str s)` |
| `str_longest_consecutive_digits_len` | `i64 str_longest_consecutive_digits_len(str s)` |
| `str_first_word_of_len` | `str str_first_word_of_len(str s, i64 n)` |
| `str_is_mixed_case` | `i32 str_is_mixed_case(str s)` |
| `str_is_all_hex_str` | `i32 str_is_all_hex_str(str s)` |
| `str_is_all_binary_str` | `i32 str_is_all_binary_str(str s)` |
| `str_is_all_octal_str` | `i32 str_is_all_octal_str(str s)` |
| `str_is_unsigned_decimal_str` | `i32 str_is_unsigned_decimal_str(str s)` |
| `str_is_valid_username` | `i32 str_is_valid_username(str s)` |
| `str_is_valid_slug_str` | `i32 str_is_valid_slug_str(str s)` |
| `str_is_ascii_str` | `i32 str_is_ascii_str(str s)` |
| `str_is_printable_ascii_str` | `i32 str_is_printable_ascii_str(str s)` |
| `str_is_valid_port_str` | `i32 str_is_valid_port_str(str s)` |
| `str_is_valid_ipv6_simple` | `i32 str_is_valid_ipv6_simple(str s)` |
| `str_insert_at` | `str str_insert_at(str s, i64 pos, str ins)` |
| `str_replace_range` | `str str_replace_range(str s, i64 a, i64 b, str repl)` |
| `str_rotate_left` | `str str_rotate_left(str s, i64 k)` |
| `str_rotate_right` | `str str_rotate_right(str s, i64 k)` |
| `str_sort_chars_asc` | `str str_sort_chars_asc(str s)` |
| `str_sort_chars_desc` | `str str_sort_chars_desc(str s)` |
| `str_remove_all_spaces` | `str str_remove_all_spaces(str s)` |
| `str_remove_all_ws` | `str str_remove_all_ws(str s)` |
| `str_repeat_with_sep` | `str str_repeat_with_sep(str s, str sep, i64 n)` |
| `str_insert_sep_between_chars` | `str str_insert_sep_between_chars(str s, str sep)` |
| `str_swap_adjacent_chars` | `str str_swap_adjacent_chars(str s)` |
| `str_duplicate_each_char` | `str str_duplicate_each_char(str s)` |
| `str_shuffle_chars_seed` | `str str_shuffle_chars_seed(str s, i64 seed)` |
| `str_add_byte` | `str str_add_byte(str s, i32 k)` |
| `str_sub_byte` | `str str_sub_byte(str s, i32 k)` |
| `str_to_kebab` | `str str_to_kebab(str s)` |
| `str_to_pascal` | `str str_to_pascal(str s)` |
| `str_strip_tags` | `str str_strip_tags(str s)` |
| `str_html_escape` | `str str_html_escape(str s)` |
| `str_html_unescape` | `str str_html_unescape(str s)` |
| `str_escape_regex` | `str str_escape_regex(str s)` |
| `str_truncate_ellipsis` | `str str_truncate_ellipsis(str s, i64 n)` |
| `str_find_all_indices` | `dyn i64[] str_find_all_indices(str s, str pat)` |
| `str_nth_occurrence_index` | `i64 str_nth_occurrence_index(str s, str pat, i64 k)` |
| `str_index_of_from` | `i64 str_index_of_from(str s, str sub, i64 start)` |
| `str_kmp_prefix_function` | `dyn i64[] str_kmp_prefix_function(str s)` |
| `str_split_by_char` | `dyn str[] str_split_by_char(str s, i32 delim)` |
| `str_split_by_newline` | `dyn str[] str_split_by_newline(str s)` |
| `str_split_by_comma` | `dyn str[] str_split_by_comma(str s)` |
| `str_hamming_distance` | `i64 str_hamming_distance(str a, str b)` |
| `str_base64url_encode` | `str str_base64url_encode(str s)` |
| `str_base64url_decode` | `str str_base64url_decode(str s)` |
| `str_csv_join_fields` | `str str_csv_join_fields(dyn str[] fields)` |
| `str_csv_escape_field` | `str str_csv_escape_field(str f)` |
| `str_parse_semver` | `dyn i64[] str_parse_semver(str s)` |
| `str_compare_semver` | `i64 str_compare_semver(str a, str b)` |
| `str_to_bytes_i64` | `dyn i64[] str_to_bytes_i64(str s)` |
| `str_utf8_from_bytes_i64` | `str str_utf8_from_bytes_i64(dyn i64[] bs)` |
| `str_utf8_codepoints_i64` | `dyn i64[] str_utf8_codepoints_i64(str s)` |
| `str_utf8_char_count_i64` | `i64 str_utf8_char_count_i64(str s)` |
| `str_utf8_is_valid_i64` | `i32 str_utf8_is_valid_i64(str s)` |
| `str_utf8_byte_offset_of_char_i64` | `i64 str_utf8_byte_offset_of_char_i64(str s, i64 n)` |
| `str_utf8_slice_i64` | `str str_utf8_slice_i64(str s, i64 a, i64 b)` |
| `str_utf8_reverse_i64` | `str str_utf8_reverse_i64(str s)` |
| `str_utf8_take_i64` | `str str_utf8_take_i64(str s, i64 n)` |
| `str_utf8_drop_i64` | `str str_utf8_drop_i64(str s, i64 n)` |
| `str_utf8_index_of_cp_i64` | `i64 str_utf8_index_of_cp_i64(str s, i64 cp)` |
| `str_extract_ints_i64` | `dyn i64[] str_extract_ints_i64(str s)` |
| `str_natural_cmp_i64` | `i64 str_natural_cmp_i64(str a, str b)` |

## strarr

Подключение: `import strarr` · Функций/объявлений: **36**

| Имя | Сигнатура |
|---|---|
| `strarr_dedupe` | `dyn str[] strarr_dedupe(dyn str[] a)` |
| `strarr_reversed` | `dyn str[] strarr_reversed(dyn str[] a)` |
| `strarr_sorted_copy` | `dyn str[] strarr_sorted_copy(dyn str[] a)` |
| `strarr_index_of_maxlen` | `i64 strarr_index_of_maxlen(dyn str[] a)` |
| `strarr_join_uniq` | `str strarr_join_uniq(dyn str[] a, str sep)` |
| `strarr_contains_str` | `i32 strarr_contains_str(dyn str[] a, str v)` |
| `strarr_count_value` | `i64 strarr_count_value(dyn str[] a, str v)` |
| `strarr_longest_value` | `str strarr_longest_value(dyn str[] a)` |
| `strarr_shortest_value` | `str strarr_shortest_value(dyn str[] a)` |
| `strarr_concat` | `dyn str[] strarr_concat(dyn str[] a, dyn str[] b)` |
| `strarr_slice_copy` | `dyn str[] strarr_slice_copy(dyn str[] a, i64 lo, i64 hi)` |
| `strarr_prefix_filter` | `dyn str[] strarr_prefix_filter(dyn str[] a, str prefix)` |
| `strarr_upper_all` | `dyn str[] strarr_upper_all(dyn str[] a)` |
| `strarr_lower_all` | `dyn str[] strarr_lower_all(dyn str[] a)` |
| `strarr_trim_all` | `dyn str[] strarr_trim_all(dyn str[] a)` |
| `strarr_sort_desc_copy` | `dyn str[] strarr_sort_desc_copy(dyn str[] a)` |
| `strarr_remove_value` | `dyn str[] strarr_remove_value(dyn str[] a, str v)` |
| `strarr_insert_at` | `dyn str[] strarr_insert_at(dyn str[] a, i64 idx, str v)` |
| `strarr_replace_at` | `dyn str[] strarr_replace_at(dyn str[] a, i64 idx, str v)` |
| `strarr_word_lengths` | `dyn i64[] strarr_word_lengths(dyn str[] a)` |
| `strarr_total_chars` | `i64 strarr_total_chars(dyn str[] a)` |
| `strarr_is_sorted_lex` | `i32 strarr_is_sorted_lex(dyn str[] a)` |
| `strarr_max_lex` | `str strarr_max_lex(dyn str[] a)` |
| `strarr_min_lex` | `str strarr_min_lex(dyn str[] a)` |
| `strarr_suffix_filter` | `dyn str[] strarr_suffix_filter(dyn str[] a, str suf)` |
| `strarr_contains_filter` | `dyn str[] strarr_contains_filter(dyn str[] a, str sub)` |
| `strarr_most_frequent_value` | `str strarr_most_frequent_value(dyn str[] a)` |
| `strarr_index_of_value` | `i64 strarr_index_of_value(dyn str[] a, str v)` |
| `strarr_index_of_value_ci` | `i64 strarr_index_of_value_ci(dyn str[] a, str v)` |
| `strarr_last_index_of_value` | `i64 strarr_last_index_of_value(dyn str[] a, str v)` |
| `strarr_dedupe_ci` | `dyn str[] strarr_dedupe_ci(dyn str[] a)` |
| `strarr_sorted_copy_ci` | `dyn str[] strarr_sorted_copy_ci(dyn str[] a)` |
| `strarr_sorted_unique_copy` | `dyn str[] strarr_sorted_unique_copy(dyn str[] a)` |
| `strarr_sorted_by_len_copy` | `dyn str[] strarr_sorted_by_len_copy(dyn str[] a)` |
| `strarr_join_plain` | `str strarr_join_plain(dyn str[] a, str sep)` |
| `strarr_remove_at` | `dyn str[] strarr_remove_at(dyn str[] a, i64 idx)` |

## utf8

Подключение: `import utf8` · Функций/объявлений: **6**

| Имя | Сигнатура |
|---|---|
| `utf8_is_valid_cp_i64` | `i32 utf8_is_valid_cp_i64(i64 cp)` |
| `utf8_bytes_len_cp_i64` | `i64 utf8_bytes_len_cp_i64(i64 cp)` |
| `utf8_encode_cp_i64` | `dyn i64[] utf8_encode_cp_i64(i64 cp)` |
| `utf8_decode_len_at_i64` | `i64 utf8_decode_len_at_i64(dyn i64[] bs, i64 pos)` |
| `utf8_decode_at_i64` | `i64 utf8_decode_at_i64(dyn i64[] bs, i64 pos)` |
| `utf8_codepoints_i64` | `dyn i64[] utf8_codepoints_i64(dyn i64[] bs)` |

## collections

Подключение: `import "std/collections.va"` · Функций/объявлений: **6**

| Имя | Сигнатура |
|---|---|
| `Stack` | `List<T> items

    Stack()` |
| `push_item` | `void push_item(T v)` |
| `size` | `i64 size()` |
| `is_empty` | `i1 is_empty()` |
| `peek` | `T peek()` |
| `pop_item` | `T pop_item()` |

## fs

Подключение: `import "std/fs.va"` · Функций/объявлений: **13**

| Имя | Сигнатура |
|---|---|
| `read_text` | `str read_text(str p)` |
| `write_text` | `i1 write_text(str p, str text)` |
| `file_exists` | `i1 file_exists(str p)` |
| `exists` | `i1 exists(str p)` |
| `is_dir` | `i1 is_dir(str p)` |
| `file_size` | `i64 file_size(str p)` |
| `read_lines` | `dyn str[] read_lines(str p)` |
| `write_lines` | `i1 write_lines(str p, dyn str[] lines)` |
| `append_file` | `i1 append_file(str p, str text)` |
| `append_line` | `i1 append_line(str p, str line)` |
| `remove` | `i1 remove(str p)` |
| `make_dir` | `i1 make_dir(str p)` |
| `ensure_dir` | `i1 ensure_dir(str p)` |

## http

Подключение: `import "std/http.va"` · Функций/объявлений: **10**

| Имя | Сигнатура |
|---|---|
| `listen` | `Server listen(i32 port, IHandler h)` |
| `serve` | `void serve()` |
| `ok` | `Response ok(str body)` |
| `not_found` | `Response not_found()` |
| `parse_status` | `i32 parse_status(str raw)` |
| `parse_response` | `Response parse_response(str raw)` |
| `open` | `Client open(str host, i32 port)` |
| `get` | `Response get(str path)` |
| `post` | `Response post(str path, str body)` |
| `close` | `void close()` |

## json

Подключение: `import "std/json.va"` · Функций/объявлений: **3**

| Имя | Сигнатура |
|---|---|
| `get` | `str get(str payload, str key)` |
| `get_required` | `Result<str, str> get_required(str payload, str key)` |
| `kv` | `str kv(str key, str val)` |

## logic

Подключение: `import "std/logic.va"` · Функций/объявлений: **26**

| Имя | Сигнатура |
|---|---|
| `is_alpha_ch` | `i32 is_alpha_ch(i32 c)` |
| `is_alnum_ch` | `i32 is_alnum_ch(i32 c)` |
| `tokenize` | `dyn str[] tokenize(str expr)` |
| `extract_vars_from_toks` | `dyn str[] extract_vars_from_toks(dyn str[] toks)` |
| `vars` | `dyn str[] vars(str expr)` |
| `parse_equiv` | `i32 parse_equiv(dyn str[] toks, dyn i64[] p, dyn str[] vs, i64 mask)` |
| `parse_imp` | `i32 parse_imp(dyn str[] toks, dyn i64[] p, dyn str[] vs, i64 mask)` |
| `parse_or` | `i32 parse_or(dyn str[] toks, dyn i64[] p, dyn str[] vs, i64 mask)` |
| `parse_xor` | `i32 parse_xor(dyn str[] toks, dyn i64[] p, dyn str[] vs, i64 mask)` |
| `parse_and` | `i32 parse_and(dyn str[] toks, dyn i64[] p, dyn str[] vs, i64 mask)` |
| `parse_unary` | `i32 parse_unary(dyn str[] toks, dyn i64[] p, dyn str[] vs, i64 mask)` |
| `eval_toks` | `i32 eval_toks(dyn str[] toks, dyn str[] vs, i64 mask)` |
| `eval_mask` | `i32 eval_mask(str expr, i64 mask)` |
| `count_true` | `i64 count_true(str expr)` |
| `is_tautology` | `bool is_tautology(str expr)` |
| `is_contradiction` | `bool is_contradiction(str expr)` |
| `is_satisfiable` | `bool is_satisfiable(str expr)` |
| `equiv` | `bool equiv(str expr1, str expr2)` |
| `truth_table` | `str truth_table(str expr)` |
| `solve_all` | `dyn i64[] solve_all(str expr)` |
| `solve_text` | `str solve_text(str expr)` |
| `sdnf` | `str sdnf(str expr)` |
| `sknf` | `str sknf(str expr)` |
| `anf` | `str anf(str expr)` |
| `format_implicant` | `str format_implicant(i64 val, i64 dmask, dyn str[] vs)` |
| `simplify` | `str simplify(str expr)` |

## mathanalysis

Подключение: `import "std/mathanalysis.va"` · Функций/объявлений: **44**

| Имя | Сигнатура |
|---|---|
| `deriv_h` | `double deriv_h(Fn1 f, double x, double h)` |
| `deriv` | `double deriv(Fn1 f, double x)` |
| `deriv2_h` | `double deriv2_h(Fn1 f, double x, double h)` |
| `deriv2` | `double deriv2(Fn1 f, double x)` |
| `deriv_richardson` | `double deriv_richardson(Fn1 f, double x)` |
| `integrate_trapezoid` | `double integrate_trapezoid(Fn1 f, double a, double b, i64 n)` |
| `integrate_simpson` | `double integrate_simpson(Fn1 f, double a, double b, i64 n)` |
| `integrate_romberg` | `double integrate_romberg(Fn1 f, double a, double b, i64 max_steps)` |
| `bisect_tol` | `Result<double, str> bisect_tol(Fn1 f, double a, double b, double tol, i64 max_iter)` |
| `bisect` | `Result<double, str> bisect(Fn1 f, double a, double b)` |
| `newton_tol` | `Result<double, str> newton_tol(Fn1 f, double x0, double tol, i64 max_iter)` |
| `newton` | `Result<double, str> newton(Fn1 f, double x0)` |
| `secant_tol` | `Result<double, str> secant_tol(Fn1 f, double x0, double x1, double tol, i64 max_iter)` |
| `secant` | `Result<double, str> secant(Fn1 f, double x0, double x1)` |
| `minimize_golden` | `double minimize_golden(Fn1 f, double a, double b)` |
| `maximize_golden` | `double maximize_golden(Fn1 f, double a, double b)` |
| `ode_euler` | `double ode_euler(Fn2 f, double x0, double y0, double x_end, i64 steps)` |
| `ode_rk4` | `double ode_rk4(Fn2 f, double x0, double y0, double x_end, i64 steps)` |
| `ode_rk4_trajectory` | `dyn double[] ode_rk4_trajectory(Fn2 f, double x0, double y0, double x_end, i64 steps)` |
| `poly_eval` | `double poly_eval(dyn double[] coeffs, double x)` |
| `poly_deriv` | `dyn double[] poly_deriv(dyn double[] coeffs)` |
| `poly_integral` | `dyn double[] poly_integral(dyn double[] coeffs, double c0)` |
| `taylor_exp` | `double taylor_exp(double x, i64 terms)` |
| `taylor_sin` | `double taylor_sin(double x, i64 terms)` |
| `taylor_cos` | `double taylor_cos(double x, i64 terms)` |
| `limit_seq` | `Result<double, str> limit_seq(Fn1 seq_fn, i64 n_start, i64 n_max, double tol)` |
| `gradient` | `dyn double[] gradient(FnVec f, dyn double[] x, double h)` |
| `hessian` | `dyn double[] hessian(FnVec f, dyn double[] x, double h)` |
| `grad_descent` | `dyn double[] grad_descent(FnVec f, dyn double[] x0, double lr, i64 max_iter, double tol)` |
| `integrate_2d` | `double integrate_2d(Fn2 f, double ax, double bx, double ay, double by, i64 nx, i64 ny)` |
| `integrate_monte_carlo` | `double integrate_monte_carlo(FnVec f, dyn double[] lo, dyn double[] hi, i64 samples)` |
| `mat_mul_d` | `dyn double[] mat_mul_d(dyn double[] a, dyn double[] b, i64 r, i64 k, i64 c)` |
| `mat_vec_d` | `dyn double[] mat_vec_d(dyn double[] a, dyn double[] x, i64 r, i64 c)` |
| `solve_linear_gauss` | `Result<dyn double[], str> solve_linear_gauss(dyn double[] a, dyn double[] b, i64 n)` |
| `mat_det_d` | `double mat_det_d(dyn double[] a, i64 n)` |
| `mat_inv_d` | `Result<dyn double[], str> mat_inv_d(dyn double[] a, i64 n)` |
| `power_iteration` | `double power_iteration(dyn double[] a, i64 n, i64 max_iter, double tol)` |
| `least_squares_poly` | `Result<dyn double[], str> least_squares_poly(dyn double[] xs, dyn double[] ys, i64 deg)` |
| `interp_linear` | `double interp_linear(dyn double[] xs, dyn double[] ys, double x)` |
| `interp_lagrange` | `double interp_lagrange(dyn double[] xs, dyn double[] ys, double x)` |
| `ode_rk4_system` | `dyn double[] ode_rk4_system(FnOdeSys f, double t0, dyn double[] y0, double t_end, i64 steps)` |
| `fft_inplace` | `Result<i32, str> fft_inplace(dyn double[] re, dyn double[] im, i32 invert)` |
| `pde_heat_1d` | `Result<dyn double[], str> pde_heat_1d(dyn double[] u0, double alpha, double dx, double dt, i64 steps)` |
| `pde_wave_1d` | `Result<dyn double[], str> pde_wave_1d(dyn double[] u0, dyn double[] v0, double c, double dx, double dt, i64 steps)` |

## olymp

Подключение: `import "std/olymp.va"` · Функций/объявлений: **17**

| Имя | Сигнатура |
|---|---|
| `sum_k_powers_i64` | `i64 sum_k_powers_i64(i64 n, i64 k)` |
| `sum_arith_prog_i64` | `i64 sum_arith_prog_i64(i64 a1, i64 d, i64 n)` |
| `sum_geom_prog_i64` | `i64 sum_geom_prog_i64(i64 a1, i64 q, i64 n)` |
| `frobenius_number_i64` | `i64 frobenius_number_i64(i64 a, i64 b)` |
| `is_representable_i64` | `i32 is_representable_i64(i64 x, i64 a, i64 b)` |
| `inversion_count_i64` | `i64 inversion_count_i64(dyn i64[] a)` |
| `permutation_sign_i64` | `i64 permutation_sign_i64(dyn i64[] p)` |
| `hexagonal_number_i64` | `i64 hexagonal_number_i64(i64 n)` |
| `is_hexagonal_i64` | `i32 is_hexagonal_i64(i64 x)` |
| `is_pythagorean_triple_i64` | `i32 is_pythagorean_triple_i64(i64 a, i64 b, i64 c)` |
| `pythagorean_triples_upto_i64` | `dyn i64[] pythagorean_triples_upto_i64(i64 limit)` |
| `count_pythagorean_triples_i64` | `i64 count_pythagorean_triples_i64(i64 limit)` |
| `sum_k_powers` | `bdecimal sum_k_powers(i64 n, i64 k)` |
| `sum_arith_prog` | `bdecimal sum_arith_prog(i64 a1, i64 d, i64 n)` |
| `sum_geom_prog` | `bdecimal sum_geom_prog(i64 a1, i64 q, i64 n)` |
| `frobenius_number` | `bdecimal frobenius_number(i64 a, i64 b)` |
| `hexagonal_number` | `bdecimal hexagonal_number(i64 n)` |

## path

Подключение: `import "std/path.va"` · Функций/объявлений: **4**

| Имя | Сигнатура |
|---|---|
| `join` | `str join(str a, str b)` |
| `basename` | `str basename(str p)` |
| `dirname` | `str dirname(str p)` |
| `ext` | `str ext(str p)` |

## process

Подключение: `import "std/process.va"` · Функций/объявлений: **2**

| Имя | Сигнатура |
|---|---|
| `run` | `i32 run(str cmd)` |
| `checked_run` | `Result<i32, str> checked_run(str cmd)` |

## regex

Подключение: `import "std/regex.va"` · Функций/объявлений: **15**

| Имя | Сигнатура |
|---|---|
| `find_first` | `i64 find_first(str haystack, str needle)` |
| `find_last` | `i64 find_last(str haystack, str needle)` |
| `count_all` | `i64 count_all(str haystack, str needle)` |
| `count_overlapping` | `i64 count_overlapping(str haystack, str needle)` |
| `find_all_positions` | `dyn i64[] find_all_positions(str haystack, str needle)` |
| `find_all` | `dyn str[] find_all(str haystack, str needle)` |
| `split_by_pattern` | `dyn str[] split_by_pattern(str haystack, str needle)` |
| `matches` | `i1 matches(str haystack, str needle)` |
| `replace_all` | `str replace_all(str haystack, str needle, str repl)` |
| `replace_first` | `str replace_first(str haystack, str needle, str repl)` |
| `find_first_wildcard` | `i64 find_first_wildcard(str haystack, str pattern)` |
| `matches_wildcard` | `i1 matches_wildcard(str haystack, str pattern)` |
| `count_wildcard` | `i64 count_wildcard(str haystack, str pattern)` |
| `find_first_of` | `i64 find_first_of(str haystack, str chars)` |
| `count_any` | `i64 count_any(str haystack, str chars)` |

## time

Подключение: `import "std/time.va"` · Функций/объявлений: **3**

| Имя | Сигнатура |
|---|---|
| `now` | `i64 now()` |
| `elapsed` | `i64 elapsed(i64 start_ms)` |
| `sleep` | `void sleep(i32 ms)` |

## worm_vira

Подключение: `import "std/worm_vira.va"` · Функций/объявлений: **40**

| Имя | Сигнатура |
|---|---|
| `key_none` | `i32 key_none()` |
| `key_enter` | `i32 key_enter()` |
| `key_esc` | `i32 key_esc()` |
| `key_space` | `i32 key_space()` |
| `key_up` | `i32 key_up()` |
| `key_down` | `i32 key_down()` |
| `key_right` | `i32 key_right()` |
| `key_left` | `i32 key_left()` |
| `esc` | `str esc()` |
| `home_dir` | `str home_dir()` |
| `raw_on` | `void raw_on()` |
| `raw_off` | `void raw_off()` |
| `hide_cursor` | `void hide_cursor()` |
| `show_cursor` | `void show_cursor()` |
| `alt_screen_on` | `void alt_screen_on()` |
| `alt_screen_off` | `void alt_screen_off()` |
| `clear_screen` | `void clear_screen()` |
| `reset_style` | `void reset_style()` |
| `enter` | `void enter()` |
| `leave` | `void leave()` |
| `sleep_ms` | `void sleep_ms(i32 ms)` |
| `beep` | `void beep()` |
| `move_seq` | `str move_seq(i32 x, i32 y)` |
| `move` | `void move(i32 x, i32 y)` |
| `read_byte_raw` | `i32 read_byte_raw(ptr buf)` |
| `key_poll` | `i32 key_poll(ptr buf)` |
| `reset` | `str reset()` |
| `bold` | `str bold()` |
| `dim` | `str dim()` |
| `fg` | `str fg(i32 code)` |
| `rgb_fg` | `str rgb_fg(i32 r, i32 g, i32 b)` |
| `rgb_bg` | `str rgb_bg(i32 r, i32 g, i32 b)` |
| `paint` | `str paint(str text, i32 code)` |
| `frame_new` | `ptr frame_new()` |
| `frame_text` | `void frame_text(ptr fb, str s)` |
| `frame_at` | `void frame_at(ptr fb, i32 x, i32 y, str s)` |
| `frame_home` | `void frame_home(ptr fb)` |
| `frame_hline` | `void frame_hline(ptr fb, i32 x, i32 y, i32 count, str ch)` |
| `frame_box` | `void frame_box(ptr fb, i32 x, i32 y, i32 w, i32 h, str style_seq)` |
| `frame_flush` | `void frame_flush(ptr fb)` |
