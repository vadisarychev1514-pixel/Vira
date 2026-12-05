// bench/matmul.cpp — умножение матриц 256x256 (int), seed из stdin
#include <cstdio>
#include <vector>

int main() {
    int seed = 0;
    if (scanf("%d", &seed) != 1) return 1;
    int n = 256;
    int total = n * n;

    std::vector<int> a(total), b(total), c(total);
    for (int j = 0; j < total; j++) {
        a[j] = (j * 7 + seed) % 100;
        b[j] = (j * 13 + seed) % 100;
        c[j] = 0;
    }

    for (int i = 0; i < n; i++) {
        for (int k = 0; k < n; k++) {
            int s = 0;
            for (int j = 0; j < n; j++) s += a[i * n + j] * b[j * n + k];
            c[i * n + k] = s;
        }
    }

    printf("%d %zu\n", c[total / 2], c.size());
    return 0;
}