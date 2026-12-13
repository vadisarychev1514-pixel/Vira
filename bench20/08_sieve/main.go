package main

import "fmt"

func main() {
	n := 50000000
	a := make([]byte, n)
	for i := range a {
		a[i] = 1
	}
	a[0], a[1] = 0, 0
	for p := 2; p*p < n; p++ {
		if a[p] == 1 {
			for j := p * p; j < n; j += p {
				a[j] = 0
			}
		}
	}
	cnt := int64(0)
	for i := 2; i < n; i++ {
		if a[i] == 1 {
			cnt++
		}
	}
	fmt.Println(cnt)
}
