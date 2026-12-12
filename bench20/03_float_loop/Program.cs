using System;
using System.Globalization;
class P {
    static void Main() {
        double s = 0.0;
        for (long k = 0; k < 200000000L; k++) s += ((k % 8) + 1) * 0.5 / (k + 1.0);
        Console.WriteLine(s.ToString("F6", CultureInfo.InvariantCulture));
    }
}
