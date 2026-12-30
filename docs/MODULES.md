# Справка по модулям Vira

Актуализировано по реальным файлам `runtime/prelude/*.lang` (**957** функций) и `std/*.va` (**31** модуль).

> Полный список сигнатур всех команд: [MODULES_API.md](MODULES_API.md) · Краткий гайд по стилю: [VEP8.md](VEP8.md).

## Как подключать модули

```vira
import math                 # составной модуль (scalar + float), ленивый импорт (~35 ms)
import scalar               # короткое имя для библиотек прелюдии (~35 ms)
import "std/scalar.va"      # зеркала std/*.va также работают через ленивую прелюдию (~35 ms)
import "std/logic.va" as lg # явный путь к std-модулю с алиасом
lazy import graph           # ленивый импорт (подключаются только вызванные функции)
```

> **Быстрая компиляция:** для всех 19 библиотек прелюдии и их зеркал в `std/` драйвер делает однопроходный BFS и компилирует только реально вызываемые функции (~23–27 ms внутри LLVM+LLD, ~35–38 ms общее время; из кэша — 1–3 ms).

## Математика и наука

| Модуль | Как подключить | Команд | Описание | Примеры |
|---|---|---:|---|---|
| `math` | `import math` | 196 | Составной модуль (`scalar` + `float`). | `num_is_prime`, `primes_upto`, `prime_pi`, `nth_prime`, `fib_i64`, `fib_mod`, … |
| `scalar` | `import scalar` | 168 | Теория чисел, простые, НОД/НОК, Фибоначчи, комбинаторика, ДП, битовые функции. | `num_is_prime`, `primes_upto`, `prime_pi`, `nth_prime`, `fib_i64`, `fib_mod`, … |
| `float` | `import float` | 28 | Вещественная математика (`double`): сглаживание, углы, интерполяция. | `f_is_nan`, `f_sigmoid`, `f_softplus`, `f_smoothstep`, `f_angle_norm`, `f_dist`, … |
| `floatlib` | `import "std/floatlib.va"` | 28 | Зеркало `float` (ленивый импорт). | `f_is_nan`, `f_sigmoid`, `f_softplus`, `f_smoothstep`, `f_angle_norm`, `f_dist`, … |
| `mathanalysis` | `import "std/mathanalysis.va"` | 44 | Математический анализ: производные, интегралы, корни, ОДУ, ряды. | `deriv_h`, `deriv`, `deriv2_h`, `deriv2`, `deriv_richardson`, `integrate_trapezoid`, … |
| `frac` | `import frac` | 6 | Рациональные дроби с сокращением. | `frac_make_i64`, `frac_add_i64`, `frac_sub_i64`, `frac_mul_i64`, `frac_div_i64`, `frac_cmp_i64` |
| `icplx` | `import icplx` | 5 | Гауссовы (целочисленные комплексные) числа. | `icplx_add_i64`, `icplx_sub_i64`, `icplx_mul_i64`, `icplx_conj_i64`, `icplx_pow_i64` |
| `polynomial` | `import polynomial` | 5 | Многочлены: вычисление, производная, сложение, умножение. | `polynomial_eval_i64`, `polynomial_derivative_copy_i64`, `polynomial_add_copy_i64`, `polynomial_mul_copy_i64`, `polynomial_trim_copy_i64` |
| `mat` | `import mat` | 57 | Матрицы и линейная алгебра: умножение, определители, Bareiss, лапласиан, Кронекер. | `mat_transpose_i64`, `mat_add_i64`, `mat_sub_i64`, `mat_scale_i64`, `mat_mul_vec_i64`, `mat_row_sum_i64`, … |
| `geom` | `import geom` | 53 | Вычислительная геометрия на плоскости. | `rect_area_i64`, `rect_perimeter_i64`, `grid_max_subrect_sum_i64`, `pt_dx_i64`, `pt_dy_i64`, `pt_manhattan_i64`, … |
| `graph` | `import graph` | 75 | Графы: BFS/DFS, Dijkstra, Bellman-Ford, Floyd, Prim/Kruskal, SCC, мосты, раскраски. | `graph_bfs_distances_i64`, `graph_bfs_order_i64`, `graph_dfs_order_i64`, `graph_shortest_path_len_i64`, `graph_count_components_i64`, `graph_is_connected_i64`, … |
| `prob` | `import prob` | 13 | Теория вероятностей и биномиальные распределения. | `prob_mul_overflows_i64`, `prob_pow_overflows_i64`, `prob_binomial_pmf_x1000000_i64`, `prob_binomial_cdf_le_x1000000_i64`, `prob_at_least_one_success_x1000000_i64`, `prob_binomial_expected_x1000_i64`, … |
| `stats` | `import stats` | 22 | Описательная статистика: среднее, медиана, перцентили, дисперсия, регрессия. | `stats_mean_trunc_i64`, `stats_median_low_i64`, `stats_percentile_i64`, `stats_q1_i64`, `stats_q3_i64`, `stats_iqr_i64`, … |
| `logic` | `import "std/logic.va"` | 26 | Алгебра логики: таблицы истинности, СДНФ/СКНФ, АНФ, упрощение ДНФ. | `is_alpha_ch`, `is_alnum_ch`, `tokenize`, `extract_vars_from_toks`, `vars`, `parse_equiv`, … |
| `olymp` | `import "std/olymp.va"` | 17 | Олимпиадные алгоритмы (суммы степеней, Фробениус, инверсии). | `sum_k_powers_i64`, `sum_arith_prog_i64`, `sum_geom_prog_i64`, `frobenius_number_i64`, `is_representable_i64`, `inversion_count_i64`, … |

## Массивы и коллекции

| Модуль | Как подключить | Команд | Описание | Примеры |
|---|---|---:|---|---|
| `arr_i64` | `import arr_i64` | 75 | Алгоритмы и срезы над `i64[]`. | `i64arr_sum`, `i64arr_min`, `i64arr_max`, `i64arr_avg_floor`, `i64arr_count`, `i64arr_index_of`, … |
| `arr_i32` | `import arr_i32` | 45 | Базовые алгоритмы над `i32[]`. | `i32arr_sum`, `i32arr_min`, `i32arr_max`, `i32arr_avg_floor`, `i32arr_count`, `i32arr_index_of`, … |
| `strarr` | `import strarr` | 36 | Операции над массивами строк `str[]`. | `strarr_dedupe`, `strarr_reversed`, `strarr_sorted_copy`, `strarr_index_of_maxlen`, `strarr_join_uniq`, `strarr_contains_str`, … |
| `collections` | `import "std/collections.va"` | 6 | Коллекции (`Stack`). | `Stack`, `push_item`, `size`, `is_empty`, `peek`, `pop_item` |
| `iset` | `import iset` | 29 | Целочисленные множества. | `iset_normalize_copy_i64`, `iset_contains_i64`, `iset_union_copy_i64`, `iset_intersect_copy_i64`, `iset_diff_copy_i64`, `iset_symdiff_copy_i64`, … |
| `set` | `import set` | 11 | Битовые множества на `i64`. | `set_bit_i64`, `set_from_i64`, `set_contains_i64`, `set_union_i64`, `set_intersect_i64`, `set_diff_i64`, … |
| `bytes` | `import bytes` | 22 | Байтовые буферы, hex, RLE, гистограмма. | `bytes_sum_i64`, `bytes_xor_all_i64`, `bytes_to_hex_str_i64`, `bytes_from_hex_str_i64`, `bytes_histogram_i64`, `bytes_count_distinct_i64`, … |

## Строки, текст и кодировки

| Модуль | Как подключить | Команд | Описание | Примеры |
|---|---|---:|---|---|
| `str` | `import str` | 270 | Строковые операции, кодировки, валидаторы, UTF-8. | `str_contains`, `str_rfind`, `str_count_occ`, `str_slice`, `str_take`, `str_drop`, … |
| `strlib` | `import "std/strlib.va"` | 270 | Зеркало `str` (ленивый импорт). | `str_contains`, `str_rfind`, `str_count_occ`, `str_slice`, `str_take`, `str_drop`, … |
| `utf8` | `import utf8` | 6 | Низкоуровневая работа с UTF-8 кодовыми точками. | `utf8_is_valid_cp_i64`, `utf8_bytes_len_cp_i64`, `utf8_encode_cp_i64`, `utf8_decode_len_at_i64`, `utf8_decode_at_i64`, `utf8_codepoints_i64` |
| `regex` | `import "std/regex.va"` | 15 | Регулярные выражения. | `find_first`, `find_last`, `count_all`, `count_overlapping`, `find_all_positions`, `find_all`, … |

## Система, дата, время, сеть и терминал

| Модуль | Как подключить | Команд | Описание | Примеры |
|---|---|---:|---|---|
| `fs` | `import "std/fs.va"` | 13 | Файловая система. | `read_text`, `write_text`, `file_exists`, `exists`, `is_dir`, `file_size`, … |
| `path` | `import "std/path.va"` | 4 | Работа с путями. | `join`, `basename`, `dirname`, `ext` |
| `process` | `import "std/process.va"` | 2 | Запуск внешних процессов. | `run`, `checked_run` |
| `date` | `import date` | 31 | Даты ISO, високосные годы, длительности, Пасха. | `is_leap_year`, `days_in_month`, `days_from_civil`, `civil_from_days`, `weekday_from_days`, `day_of_year`, … |
| `time` | `import "std/time.va"` | 3 | Таймеры и паузы. | `now`, `elapsed`, `sleep` |
| `json` | `import "std/json.va"` | 3 | Разбор и формирование JSON. | `get`, `get_required`, `kv` |
| `http` | `import "std/http.va"` | 10 | HTTP-клиент и сервер (требует реализацию `IHandler`). | `listen`, `serve`, `ok`, `not_found`, `parse_status`, `parse_response`, … |
| `worm_vira` | `import "std/worm_vira.va"` | 40 | Терминальный UI/рендер (raw stdin, ANSI/RGB, alt-screen). | `key_none`, `key_enter`, `key_esc`, `key_space`, `key_up`, `key_down`, … |
