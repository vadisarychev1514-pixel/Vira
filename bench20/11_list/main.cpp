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
    const int n = 5000000;
    std::vector<long long> a;
    a.reserve(n);
    std::vector<int> nxt;
    nxt.reserve(n);
    for (int i = 0; i < n; i++) {
        a.push_back((long long)(rnd() % 1000003ULL));
        nxt.push_back(i - 1);
    }
    long long s = 0;
    int pos = n - 1;
    long long cnt = 0;
    while (pos >= 0) {
        s += a[pos];
        pos = nxt[pos];
        cnt++;
    }
    printf("%lld %lld\n", s, cnt);
    return 0;
}
