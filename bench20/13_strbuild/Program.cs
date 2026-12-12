using System;
using System.Collections.Generic;
class P {
static string[] words = {"alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon"};    static void Main() {
        List<string> parts = new List<string>(300000);
        for (int i = 0; i < 300000; i++) parts.Add(words[i % 20]);
        string joined = string.Join(" ", parts);
        Console.WriteLine(joined.Length);
    }
}
