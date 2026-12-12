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
        int SZ = 8388608;
        long mask = SZ - 1;
        long[] keys = new long[SZ], vals = new long[SZ];
        for (int i = 0; i < SZ; i++) keys[i] = -1;
        List<long> lg = new List<long>(3000000);
        for (int q = 0; q < 3000000; q++) {
            long key = (long)(Rnd() % 1000000007UL);
            lg.Add(key);
            long idx = key & mask;
            while (keys[idx] != -1) idx = (idx + 1) & mask;
            keys[idx] = key;
            vals[idx] = 3 * key;
        }
        long s = 0;
        for (int t = 0; t < lg.Count; t++) {
            long key = lg[t];
            long idx = key & mask;
            while (keys[idx] != key) idx = (idx + 1) & mask;
            s += vals[idx];
        }
        Console.WriteLine(s);
    }
}
