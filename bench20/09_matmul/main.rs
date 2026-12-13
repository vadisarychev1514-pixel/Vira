fn main() {
    let n = 256usize;
    let nn = n * n;
    let mut a: Vec<i32> = vec![0; nn];
    let mut b: Vec<i32> = vec![0; nn];
    let mut c: Vec<i64> = vec![0; nn];
    for i in 0..nn {
        a[i] = ((13 + 7 * i) % 100) as i32;
        b[i] = ((3 + 11 * i) % 100) as i32;
    }
    for x in 0..n {
        for k in 0..n {
            let aik = a[x * n + k];
            for y in 0..n {
                c[x * n + y] += (aik * b[k * n + y]) as i64;
            }
        }
    }
    println!("{}", c[128 * 256]);
}
