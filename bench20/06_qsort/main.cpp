#include <cstdio>
#include <cstdint>
#include <vector>
#include <algorithm>
static uint64_t xst = 88172645463325252ULL;
static uint64_t rnd() {
    xst ^= xst << 13;
    xst ^= xst >> 7;
    xst ^= xst << 17;
    return xst;
}
int main() {
    const int n = 3000000;
    std::vector<long long> a;
    a.reserve(n);
    for (int k = 0; k < n; k++) a.push_back((long long)rnd());
    std::sort(a.begin(), a.end());
    printf("%lld %lld %lld\n", a[0], a[1500000], a[2999999]);
    return 0;
}
