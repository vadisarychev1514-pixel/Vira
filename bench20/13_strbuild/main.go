package main

import (
	"fmt"
	"strings"
)

var words = []string{"alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon"}

func main() {
	parts := make([]string, 0, 300000)
	for i := 0; i < 300000; i++ {
		parts = append(parts, words[i%20])
	}
	joined := strings.Join(parts, " ")
	fmt.Println(len(joined))
}
