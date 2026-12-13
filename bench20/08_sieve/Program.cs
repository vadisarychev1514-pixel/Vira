using System;
class P {
    static void Main() {
        int n = 50000000;
        byte[] a = new byte[n];
        for (int i = 0; i < n; i++) a[i] = 1;
        a[0] = 0; a[1] = 0;
        for (int p = 2; (long)p * p < n; p++) {
            if (a[p] == 1) {
                for (long j = (long)p * p; j < n; j += p) a[j] = 0;
            }
        }
        long cnt = 0;
        for (int i = 2; i < n; i++) if (a[i] == 1) cnt++;
        Console.WriteLine(cnt);
    }
}
