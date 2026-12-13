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
        int n = 3000000;
        List<long> a = new List<long>(n);
        for (int k = 0; k < n; k++) a.Add((long)Rnd());
        long[] arr = a.ToArray();
        Array.Sort(arr);
        Console.WriteLine($"{arr[0]} {arr[1500000]} {arr[2999999]}");
    }
}
