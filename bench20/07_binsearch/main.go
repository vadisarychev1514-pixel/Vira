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
	n := 1000000
	a := make([]int64, n)
	for k := 0; k < n; k++ {
		a[k] = int64(k) * 2
	}
	found := int64(0)
	for q := 0; q < 2000000; q++ {
		key := int64(rnd() % uint64(2*n))
		lo, hi := int64(0), int64(n-1)
		for lo <= hi {
			mid := (lo + hi) / 2
			if a[mid] == key {
				found++
				break
			}
			if a[mid] < key {
				lo = mid + 1
			} else {
				hi = mid - 1
			}
		}
	}
	fmt.Println(found)
}
