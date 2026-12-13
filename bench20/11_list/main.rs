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
    let n = 5000000usize;
    let mut a: Vec<i64> = Vec::new();
    let mut nxt: Vec<i32> = Vec::new();
    for i in 0..n {
        a.push((rng.next() % 1000003) as i64);
        nxt.push(i as i32 - 1);
    }
    let mut s: i64 = 0;
    let mut pos: i32 = n as i32 - 1;
    let mut cnt: i64 = 0;
    while pos >= 0 {
        s += a[pos as usize];
        pos = nxt[pos as usize];
        cnt += 1;
    }
    println!("{} {}", s, cnt);
}
