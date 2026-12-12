#include <cstdio>
#include <vector>
int main() {
    const int n = 50000000;
    std::vector<char> a(n, 1);
    a[0] = a[1] = 0;
    for (int p = 2; (long long)p * p < n; p++) {
        if (a[p]) {
            for (long long j = (long long)p * p; j < n; j += p) a[j] = 0;
        }
    }
    long long cnt = 0;
    for (int i = 2; i < n; i++) if (a[i]) cnt++;
    printf("%lld\n", cnt);
    return 0;
}
