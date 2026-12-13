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
    const int SZ = 8388608;
    const long long mask = SZ - 1;
    std::vector<long long> keys(SZ, -1), vals(SZ, 0), lg;
    lg.reserve(3000000);
    for (int q = 0; q < 3000000; q++) {
        long long key = (long long)(rnd() % 1000000007ULL);
        lg.push_back(key);
        long long idx = key & mask;
        while (keys[idx] != -1) idx = (idx + 1) & mask;
        keys[idx] = key;
        vals[idx] = 3 * key;
    }
    long long s = 0;
    for (size_t t = 0; t < lg.size(); t++) {
        long long key = lg[t];
        long long idx = key & mask;
        while (keys[idx] != key) idx = (idx + 1) & mask;
        s += vals[idx];
    }
    printf("%lld\n", s);
    return 0;
}
