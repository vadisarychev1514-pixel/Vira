using System;
class P {
    static void Main() {
        int n = 50000000;
        long[] a = new long[n];
        for (int i = 0; i < n; i++) a[i] = i + 1;
        long s = 0;
        for (int i = 0; i < n; i++) s += a[i];
        Console.WriteLine(s);
    }
}
