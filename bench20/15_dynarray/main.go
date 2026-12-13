package main

import "fmt"

var xst uint64 = 88172645463325252

func rnd() uint64 {
	xst ^= xst << 13
	xst ^= xst >> 7
	xst ^= xst << 17
	return xst
}
func main() {
	var a []int64
	for i := 0; i < 10000000; i++ {
		a = append(a, int64(rnd()%1000003))
	}
	var s int64 = 0
	for i := 0; i < len(a); i++ {
		s += a[i]
	}
	fmt.Println(s, len(a))
}
