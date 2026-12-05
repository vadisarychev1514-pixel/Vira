// bench/ack.cpp — функция Акермана ack(3,10)
#include <cstdio>

int ack(int m, int n) {
    if (m == 0) return n + 1;
    if (n == 0) return ack(m - 1, 1);
    return ack(m - 1, ack(m, n - 1));
}

int main() {
    int m = 0, n = 0;
    if (scanf("%d %d", &m, &n) != 2) return 1;
    printf("%d\n", ack(m, n));
    return 0;
}