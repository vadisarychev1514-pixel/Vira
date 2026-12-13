static WORDS: [&str; 20] = ["alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon"];
fn main() {
    let mut parts: Vec<&str> = Vec::new();
    for i in 0..300000usize {
        parts.push(WORDS[i % 20]);
    }
    let joined = parts.join(" ");
    println!("{}", joined.len());
}
