#include <cstdio>
int main() {
    long long s = 0;
    for (long long k = 0; k < 1000000000LL; k++) s += k % 7;
    printf("%lld\n", s);
    return 0;
}
