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
	SZ := 8388608
	mask := int64(SZ - 1)
	keys := make([]int64, SZ)
	vals := make([]int64, SZ)
	for i := range keys {
		keys[i] = -1
	}
	lg := make([]int64, 0, 3000000)
	for q := 0; q < 3000000; q++ {
		key := int64(rnd() % 1000000007)
		lg = append(lg, key)
		idx := key & mask
		for keys[idx] != -1 {
			idx = (idx + 1) & mask
		}
		keys[idx] = key
		vals[idx] = 3 * key
	}
	var s int64 = 0
	for t := 0; t < len(lg); t++ {
		key := lg[t]
		idx := key & mask
		for keys[idx] != key {
			idx = (idx + 1) & mask
		}
		s += vals[idx]
	}
	fmt.Println(s)
}
