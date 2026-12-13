struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        self.0
    }
}
fn main() {
    let mut rng = Rng(88172645463325252);
    let mut a: Vec<i64> = Vec::new();
    for _i in 0..10000000 {
        a.push((rng.next() % 1000003) as i64);
    }
    let mut s: i64 = 0;
    for t in 0..a.len() {
        s += a[t];
    }
    println!("{} {}", s, a.len());
}
