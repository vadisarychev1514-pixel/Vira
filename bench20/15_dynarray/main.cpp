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
    std::vector<long long> a;
    for (int i = 0; i < 10000000; i++) a.push_back((long long)(rnd() % 1000003ULL));
    long long s = 0;
    for (size_t i = 0; i < a.size(); i++) s += a[i];
    printf("%lld %zu\n", s, a.size());
    return 0;
}
