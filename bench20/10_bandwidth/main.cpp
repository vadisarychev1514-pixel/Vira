#include <cstdio>
#include <vector>
int main() {
    const int n = 50000000;
    std::vector<long long> a(n);
    for (int i = 0; i < n; i++) a[i] = i + 1;
    long long s = 0;
    for (int i = 0; i < n; i++) s += a[i];
    printf("%lld\n", s);
    return 0;
}
