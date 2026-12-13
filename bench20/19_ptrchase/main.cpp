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
    const int N = 10000000;
    std::vector<int> nxt(N);
    for (int i = 0; i < N; i++) nxt[i] = i;
    for (long long ecx = N; ecx > 1; ) {
        for (int off = 1; off <= 3; off++) {
            long long j = (long long)(rnd() % (uint64_t)(ecx - off + 1));
            int tmp = nxt[ecx - off];
            nxt[ecx - off] = nxt[j];
            nxt[j] = tmp;
        }
        ecx -= 3;
    }
    long long s = 0;
    int pos = 0;
    for (int t = 0; t < N; t++) {
        pos = nxt[pos];
        s += pos;
    }
    printf("%lld\n", s);
    return 0;
}
