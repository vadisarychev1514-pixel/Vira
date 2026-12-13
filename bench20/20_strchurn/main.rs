static BASE: &str = "alpha beta gamma delta epsilon zeta eta theta iota kappa";
fn main() {
    let mut total: i64 = 0;
    for _i in 0..30000 {
        let s = BASE.to_string();
        let ps: Vec<&str> = s.split(' ').collect();
        let j = ps.join("-");
        total += j.len() as i64;
    }
    println!("{}", total);
}
