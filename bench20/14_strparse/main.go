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
	joined := strings.Join(parts, ",")
	ps := strings.Split(joined, ",")
	var cnt5, sumlen int64 = 0, 0
	for _, p := range ps {
		sumlen += int64(len(p))
		if len(p) == 5 {
			cnt5++
		}
	}
	fmt.Println(len(ps), cnt5, sumlen)
}
