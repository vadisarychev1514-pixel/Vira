#include <cstdio>
#include <cstdint>
#include <vector>
static uint64_t xst = 88172645463325252ULL;
static uint64_t rnd() {
    xst ^= xst << 13;
    xst ^= xst >> 7;
    xst ^= xst << 17;
    return xst;
}
int main() {
    const int n = 1000000;
    std::vector<long long> a(n);
    for (int k = 0; k < n; k++) a[k] = (long long)k * 2;
    long long found = 0;
    for (int q = 0; q < 2000000; q++) {
        long long key = (long long)(rnd() % (uint64_t)(2 * n));
        long long lo = 0, hi = n - 1;
        while (lo <= hi) {
            long long mid = (lo + hi) / 2;
            if (a[mid] == key) { found++; break; }
            if (a[mid] < key) lo = mid + 1; else hi = mid - 1;
        }
    }
    printf("%lld\n", found);
    return 0;
}
