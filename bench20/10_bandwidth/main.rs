fn main() {
    let n = 50000000usize;
    let mut a: Vec<i64> = vec![0; n];
    for i in 0..n {
        a[i] = (i + 1) as i64;
    }
    let mut s: i64 = 0;
    for i in 0..n {
        s += a[i];
    }
    println!("{}", s);
}
