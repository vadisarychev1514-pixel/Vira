using System;
class P {
    static void Main() {
        int n = 10000000;
        int[] memo = new int[n];
        memo[1] = 1;
        int best = 0;
        for (int i = 2; i < n; i++) {
            long x = i;
            int steps = 0;
            while (x >= n || memo[x] == 0) {
                if (x % 2 == 0) x /= 2; else x = 3 * x + 1;
                steps++;
            }
            steps += memo[x];
            memo[i] = steps;
            if (steps > best) best = steps;
        }
        Console.WriteLine(best);
    }
}
