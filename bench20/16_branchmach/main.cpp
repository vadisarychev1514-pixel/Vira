#include <cstdio>
int main() {
    long long s = 0;
    for (long long t = 0; t < 99999999LL; t++) {
        switch (t % 4) {
            case 0: s += 2; break;
            case 1: s += 2; break;
            case 2: s += 2; break;
            default: s += 1; break;
        }
    }
    printf("%lld\n", s);
    return 0;
}
