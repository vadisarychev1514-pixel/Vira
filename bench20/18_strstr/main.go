package main

import (
	"fmt"
	"strings"
)

var words = []string{"alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon"}

func main() {
	parts := make([]string, 0, 200000)
	for i := 0; i < 200000; i++ {
		parts = append(parts, words[i%20])
	}
	joined := strings.Join(parts, " ")
	var total int64 = 0
	L := len(joined)
	for pass := 0; pass < 5; pass++ {
		for t := 0; t+5 <= L; t++ {
			if joined[t] == 'g' && joined[t+1] == 'a' && joined[t+2] == 'm' && joined[t+3] == 'm' && joined[t+4] == 'a' {
				total++
			}
		}
	}
	fmt.Println(total)
}
