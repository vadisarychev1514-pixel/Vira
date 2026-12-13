static WORDS: [&str; 20] = ["alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon"];
fn main() {
    let mut parts: Vec<&str> = Vec::new();
    for i in 0..200000usize {
        parts.push(WORDS[i % 20]);
    }
    let joined = parts.join(",");
    let ps: Vec<&str> = joined.split(',').collect();
    let mut cnt5: i64 = 0;
    let mut sumlen: i64 = 0;
    for p in &ps {
        sumlen += p.len() as i64;
        if p.len() == 5 { cnt5 += 1; }
    }
    println!("{} {} {}", ps.len(), cnt5, sumlen);
}
