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
        int N = 10000000;
        int[] nxt = new int[N];
        for (int i = 0; i < N; i++) nxt[i] = i;
        for (long ecx = N; ecx > 1;) {
            for (long off = 1; off <= 3; off++) {
                long j = (long)(Rnd() % (ulong)(ecx - off + 1));
                int tmp = nxt[ecx - off];
                nxt[ecx - off] = nxt[j];
                nxt[j] = tmp;
            }
            ecx -= 3;
        }
        long s = 0;
        int pos = 0;
        for (int t = 0; t < N; t++) {
            pos = nxt[pos];
            s += pos;
        }
        Console.WriteLine(s);
    }
}
