#include <cstdio>
#include <vector>
int main() {
    long long total = 0;
    for (int round = 0; round < 10; round++) {
        std::vector<long long> a;
        for (int i = 0; i < 1000000; i++) a.push_back((long long)i * 2 + round);
        total += a.back();
    }
    printf("%lld\n", total);
    return 0;
}
