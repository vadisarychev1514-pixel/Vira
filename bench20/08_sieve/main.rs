fn main() {
    let n = 50000000usize;
    let mut a: Vec<u8> = vec![1; n];
    a[0] = 0;
    a[1] = 0;
    let mut p = 2usize;
    while p * p < n {
        if a[p] == 1 {
            let mut j = p * p;
            while j < n {
                a[j] = 0;
                j += p;
            }
        }
        p += 1;
    }
    let mut cnt: i64 = 0;
    for i in 2..n {
        if a[i] == 1 { cnt += 1; }
    }
    println!("{}", cnt);
}
