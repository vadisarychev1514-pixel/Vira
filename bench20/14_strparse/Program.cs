using System;
using System.Collections.Generic;
class P {
static string[] words = {"alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon"};    static void Main() {
        List<string> parts = new List<string>(200000);
        for (int i = 0; i < 200000; i++) parts.Add(words[i % 20]);
        string joined = string.Join(",", parts);
        string[] ps = joined.Split(',');
        long cnt5 = 0, sumlen = 0;
        foreach (string p in ps) {
            sumlen += p.Length;
            if (p.Length == 5) cnt5++;
        }
        Console.WriteLine($"{ps.Length} {cnt5} {sumlen}");
    }
}
