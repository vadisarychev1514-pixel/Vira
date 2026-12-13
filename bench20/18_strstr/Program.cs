using System;
using System.Collections.Generic;
class P {
static string[] words = {"alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon"};    static void Main() {
        List<string> parts = new List<string>(200000);
        for (int i = 0; i < 200000; i++) parts.Add(words[i % 20]);
        string joined = string.Join(" ", parts);
        long total = 0;
        int L = joined.Length;
        for (int pass = 0; pass < 5; pass++) {
            for (int t = 0; t + 5 <= L; t++) {
                if (joined[t] == 'g' && joined[t+1] == 'a' && joined[t+2] == 'm' && joined[t+3] == 'm' && joined[t+4] == 'a') total++;
            }
        }
        Console.WriteLine(total);
    }
}
