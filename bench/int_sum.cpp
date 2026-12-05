// bench/int_sum.cpp — целочисленный цикл (long long), n из stdin
#include <cstdio>

int main() {
    long long n = 0;
    if (scanf("%lld", &n) != 1) return 1;
    long long s = 0;
    for (long long j = 1; j <= n; j++) s = (s + j) % 1000000007;
    printf("%lld\n", s);
    return 0;
}