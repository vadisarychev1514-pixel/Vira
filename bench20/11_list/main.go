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
	n := 5000000
	a := make([]int64, 0, n)
	nxt := make([]int, 0, n)
	for i := 0; i < n; i++ {
		a = append(a, int64(rnd()%1000003))
		nxt = append(nxt, i-1)
	}
	var s int64 = 0
	pos := n - 1
	cnt := int64(0)
	for pos >= 0 {
		s += a[pos]
		pos = nxt[pos]
		cnt++
	}
	fmt.Println(s, cnt)
}
