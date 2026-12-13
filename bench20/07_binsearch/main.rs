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
    let n = 1000000i64;
    let mut a: Vec<i64> = vec![0; n as usize];
    for k in 0..n {
        a[k as usize] = k * 2;
    }
    let mut found: i64 = 0;
    for _q in 0..2000000 {
        let key = (rng.next() % ((2 * n) as u64)) as i64;
        let mut lo: i64 = 0;
        let mut hi: i64 = n - 1;
        while lo <= hi {
            let mid = (lo + hi) / 2;
            if a[mid as usize] == key { found += 1; break; }
            if a[mid as usize] < key { lo = mid + 1; } else { hi = mid - 1; }
        }
    }
    println!("{}", found);
}
