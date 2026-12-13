#include <cstdio>
#include <vector>
int main() {
    long long total = 0;
    for (int i = 0; i < 2000000; i++) {
        std::vector<long long> buf;
        for (int k = 0; k < 8; k++) buf.push_back((long long)i + k);
        while (!buf.empty()) { total += buf.back(); buf.pop_back(); }
    }
    printf("%lld\n", total);
    return 0;
}
