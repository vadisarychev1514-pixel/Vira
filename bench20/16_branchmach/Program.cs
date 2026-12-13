using System;
class P {
    static void Main() {
        long s = 0;
        for (long t = 0; t < 99999999L; t++) {
            switch (t % 4) {
                case 0: s += 2; break;
                case 1: s += 2; break;
                case 2: s += 2; break;
                default: s += 1; break;
            }
        }
        Console.WriteLine(s);
    }
}
