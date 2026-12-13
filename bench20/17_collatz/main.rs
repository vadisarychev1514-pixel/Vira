fn main() {
    let n = 10000000usize;
    let mut memo: Vec<i32> = vec![0; n];
    memo[1] = 1;
    let mut best: i32 = 0;
    for i in 2..n {
        let mut x: i64 = i as i64;
        let mut steps: i32 = 0;
        while x >= n as i64 || memo[x as usize] == 0 {
            if x % 2 == 0 { x /= 2; } else { x = 3 * x + 1; }
            steps += 1;
        }
        steps += memo[x as usize];
        memo[i] = steps;
        if steps > best { best = steps; }
    }
    println!("{}", best);
}
