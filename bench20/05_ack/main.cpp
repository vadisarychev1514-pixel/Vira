#include <cstdio>
#include <cstring>
static long long memo[4][20000];
static long long ack(long long m, long long n) {
    long long idx = m * 20000 + n;
    if (memo[m][n] >= 0) return memo[m][n];
    long long r;
    if (m == 0) r = n + 1;
    else if (n == 0) r = ack(m - 1, 1);
    else r = ack(m - 1, ack(m, n - 1));
    memo[m][n] = r;
    return r;
}
int main() {
    memset(memo, -1, sizeof(memo));
    printf("%lld\n", ack(3, 10));
    return 0;
}
