using System;
class P {
    static void Main() {
        int n = 256, nn = n * n;
        int[] A = new int[nn], B = new int[nn], C = new int[nn];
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
        Console.WriteLine(C[128 * 256]);
    }
}
