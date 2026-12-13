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
        List<long> a = new List<long>();
        for (int i = 0; i < 10000000; i++) a.Add((long)(Rnd() % 1000003UL));
        long s = 0;
        for (int i = 0; i < a.Count; i++) s += a[i];
        Console.WriteLine($"{s} {a.Count}");
    }
}
