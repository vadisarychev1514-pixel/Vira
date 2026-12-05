// bench/list_push.cpp — std::vector, n из stdin
#include <cstdio>
#include <vector>

int main() {
    int n = 0;
    if (scanf("%d", &n) != 1) return 1;

    std::vector<int> a;
    a.reserve(n);
    for (int j = 0; j < n; j++) a.push_back(j);

    long long s = 0;
    for (size_t k = 0; k < a.size(); k++) s += a[k];
    printf("%lld %zu\n", s, a.size());
    return 0;
}