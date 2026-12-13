fn main() {
    let mut s: i64 = 0;
    let mut t: i64 = 0;
    while t < 99999999 {
        let r = t % 4;
        if r == 0 { s += 2; }
        else if r == 1 { s += 2; }
        else if r == 2 { s += 2; }
        else { s += 1; }
        t += 1;
    }
    println!("{}", s);
}
