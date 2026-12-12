package main

import "fmt"

func main() {
	n := 50000000
	a := make([]int64, n)
	for i := 0; i < n; i++ {
		a[i] = int64(i) + 1
	}
	var s int64 = 0
	for i := 0; i < n; i++ {
		s += a[i]
	}
	fmt.Println(s)
}
