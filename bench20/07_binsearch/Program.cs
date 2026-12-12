using System;
class P {
static ulong xst = 88172645463325252UL;
static ulong Rnd() {
    xst ^= xst << 13;
    xst ^= xst >> 7;
    xst ^= xst << 17;
    return xst;
}
    static void Main() {
        int n = 1000000;
        long[] a = new long[n];
        for (int k = 0; k < n; k++) a[k] = (long)k * 2;
        long found = 0;
        for (int q = 0; q < 2000000; q++) {
            long key = (long)(Rnd() % (ulong)(2 * n));
            long lo = 0, hi = n - 1;
            while (lo <= hi) {
                long mid = (lo + hi) / 2;
                if (a[mid] == key) { found++; break; }
                if (a[mid] < key) lo = mid + 1; else hi = mid - 1;
            }
        }
        Console.WriteLine(found);
    }
}
