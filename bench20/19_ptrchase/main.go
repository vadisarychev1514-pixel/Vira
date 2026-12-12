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
	N := 10000000
	nxt := make([]int, N)
	for i := 0; i < N; i++ {
		nxt[i] = i
	}
	for ecx := int64(N); ecx > 1; {
		for off := int64(1); off <= 3; off++ {
			j := int64(rnd() % uint64(ecx-off+1))
			tmp := nxt[ecx-off]
			nxt[ecx-off] = nxt[j]
			nxt[j] = tmp
		}
		ecx -= 3
	}
	var s int64 = 0
	pos := 0
	for t := 0; t < N; t++ {
		pos = nxt[pos]
		s += int64(pos)
	}
	fmt.Println(s)
}
