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
    let sz = 8388608i64;
    let mask = sz - 1;
    let mut keys: Vec<i64> = vec![-1; sz as usize];
    let mut vals: Vec<i64> = vec![0; sz as usize];
    let mut lg: Vec<i64> = Vec::new();
    for _q in 0..3000000 {
        let key = (rng.next() % 1000000007) as i64;
        lg.push(key);
        let mut idx = key & mask;
        while keys[idx as usize] != -1 { idx = (idx + 1) & mask; }
        keys[idx as usize] = key;
        vals[idx as usize] = 3 * key;
    }
    let mut s: i64 = 0;
    for t in 0..lg.len() {
        let key = lg[t];
        let mut idx = key & mask;
        while keys[idx as usize] != key { idx = (idx + 1) & mask; }
        s += vals[idx as usize];
    }
    println!("{}", s);
}
