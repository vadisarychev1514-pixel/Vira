using System;
using System.Collections.Generic;
class P {
static ulong xst = 88172645463325252UL;
static ulong Rnd() {
    xst ^= xst << 13;
    xst ^= xst >> 7;
    xst ^= xst << 17;
    return xst;
}
    static void Main() {
        int n = 5000000;
        List<long> a = new List<long>(n);
        List<int> nxt = new List<int>(n);
        for (int i = 0; i < n; i++) {
            a.Add((long)(Rnd() % 1000003UL));
            nxt.Add(i - 1);
        }
        long s = 0;
        int pos = n - 1;
        long cnt = 0;
        while (pos >= 0) {
            s += a[pos];
            pos = nxt[pos];
            cnt++;
        }
        Console.WriteLine($"{s} {cnt}");
    }
}
