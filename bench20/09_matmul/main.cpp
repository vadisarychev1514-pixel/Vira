#include <cstdio>
#include <vector>
int main() {
    const int n = 256, nn = n * n;
    std::vector<int> A(nn), B(nn), C(nn, 0);
    for (int i = 0; i < nn; i++) {
        A[i] = (13 + 7 * i) % 100;
        B[i] = (3 + 11 * i) % 100;
    }
    for (int x = 0; x < n; x++) {
        for (int k = 0; k < n; k++) {
            int aik = A[x * n + k];
            for (int y = 0; y < n; y++) C[x * n + y] += aik * B[k * n + y];
        }
    }
    printf("%d\n", C[128 * 256]);
    return 0;
}
