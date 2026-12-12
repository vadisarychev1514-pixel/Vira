package main

import (
	"fmt"
	"slices"
)

var xst uint64 = 88172645463325252

func rnd() uint64 {
	xst ^= xst << 13
	xst ^= xst >> 7
	xst ^= xst << 17
	return xst
}
func main() {
	n := 3000000
	a := make([]int64, 0, n)
	for k := 0; k < n; k++ {
		a = append(a, int64(rnd()))
	}
	slices.Sort(a)
	fmt.Println(a[0], a[1500000], a[2999999])
}
