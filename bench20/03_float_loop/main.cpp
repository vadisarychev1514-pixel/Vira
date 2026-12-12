#include <cstdio>
int main() {
    double s = 0.0;
    for (long long k = 0; k < 200000000LL; k++) s += ((k % 8) + 1) * 0.5 / (k + 1.0);
    printf("%f\n", s);
    return 0;
}
