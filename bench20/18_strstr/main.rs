static WORDS: [&str; 20] = ["alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon"];
fn main() {
    let mut parts: Vec<&str> = Vec::new();
    for i in 0..200000usize {
        parts.push(WORDS[i % 20]);
    }
    let joined = parts.join(" ");
    let jb = joined.as_bytes();
    let l = jb.len();
    let mut total: i64 = 0;
    for _pass in 0..5 {
        let mut t: usize = 0;
        while t + 5 <= l {
            if jb[t] == 103 && jb[t + 1] == 97 && jb[t + 2] == 109 && jb[t + 3] == 109 && jb[t + 4] == 97 {
                total += 1;
            }
            t += 1;
        }
    }
    println!("{}", total);
}
