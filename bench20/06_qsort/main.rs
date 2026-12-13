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
    let n = 3000000usize;
    let mut a: Vec<i64> = Vec::new();
    for _k in 0..n {
        a.push(rng.next() as i64);
    }
    a.sort();
    println!("{} {} {}", a[0], a[1500000], a[2999999]);
}
