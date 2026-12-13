fn main() {
    let mut total: i64 = 0;
    for i in 0..2000000i64 {
        let mut buf: Vec<i64> = Vec::new();
        for k in 0..8 {
            buf.push(i + k);
        }
        while let Some(v) = buf.pop() {
            total += v;
        }
    }
    println!("{}", total);
}
