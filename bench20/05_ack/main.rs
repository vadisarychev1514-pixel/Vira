fn ack(t: &mut Vec<i64>, m: i64, n: i64) -> i64 {
    let idx = (m * 20000 + n) as usize;
    if t[idx] >= 0 { return t[idx]; }
    let r;
    if m == 0 {
        r = n + 1;
    } else if n == 0 {
        r = ack(t, m - 1, 1);
    } else {
        let inner = ack(t, m, n - 1);
        r = ack(t, m - 1, inner);
    }
    t[idx] = r;
    r
}
fn main() {
    let mut t: Vec<i64> = vec![-1; 80000];
    println!("{}", ack(&mut t, 3, 10));
}
