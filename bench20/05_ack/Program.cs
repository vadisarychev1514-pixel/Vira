using System;
class P {
    static long[,] memo = new long[4, 20000];
    static long Ack(long m, long n) {
        if (memo[m, n] >= 0) return memo[m, n];
        long r;
        if (m == 0) r = n + 1;
        else if (n == 0) r = Ack(m - 1, 1);
        else r = Ack(m - 1, Ack(m, n - 1));
        memo[m, n] = r;
        return r;
    }
    static void Main() {
        for (long i = 0; i < 4; i++) for (long j = 0; j < 20000; j++) memo[i, j] = -1;
        Console.WriteLine(Ack(3, 10));
    }
}
