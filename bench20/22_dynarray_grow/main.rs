fn main() {
    let mut total: i64 = 0;
    for round in 0..10i64 {
        let mut a: Vec<i64> = Vec::new();
        for i in 0..1000000i64 {
            a.push(i * 2 + round);
        }
        total += *a.last().unwrap();
    }
    println!("{}", total);
}
