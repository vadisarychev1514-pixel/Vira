using System;
class P {
    static void Main() {
        long s = 0;
        for (long k = 0; k < 1000000000L; k++) s += k % 7;
        Console.WriteLine(s);
    }
}
