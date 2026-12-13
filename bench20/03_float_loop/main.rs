fn main() {
    let mut s: f64 = 0.0;
    for k in 0..200000000i64 {
        s += (((k % 8) + 1) as f64) * 0.5 / (k as f64 + 1.0);
    }
    println!("{:.6}", s);
}
