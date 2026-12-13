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
    let n = 10000000i64;
    let mut nxt: Vec<i32> = vec![0; n as usize];
    for i in 0..n {
        nxt[i as usize] = i as i32;
    }
    let mut ecx = n;
    while ecx > 1 {
        let mut off = 1;
        while off <= 3 {
            let j = (rng.next() % ((ecx - off + 1) as u64)) as i64;
            let tmp = nxt[(ecx - off) as usize];
            nxt[(ecx - off) as usize] = nxt[j as usize];
            nxt[j as usize] = tmp;
            off += 1;
        }
        ecx -= 3;
    }
    let mut s: i64 = 0;
    let mut pos: i32 = 0;
    for _t in 0..n {
        pos = nxt[pos as usize];
        s += pos as i64;
    }
    println!("{}", s);
}
