fn main() {
    let mut s: i64 = 0;
    for k in 0..1000000000i64 {
        s += k % 7;
    }
    println!("{}", s);
}
