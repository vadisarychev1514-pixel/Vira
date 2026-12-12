package main

import "fmt"

func main() {
	n := 256
	nn := n * n
	A := make([]int, nn)
	B := make([]int, nn)
	C := make([]int, nn)
	for i := 0; i < nn; i++ {
		A[i] = (13 + 7*i) % 100
		B[i] = (3 + 11*i) % 100
	}
	for x := 0; x < n; x++ {
		for k := 0; k < n; k++ {
			aik := A[x*n+k]
			for y := 0; y < n; y++ {
				C[x*n+y] += aik * B[k*n+y]
			}
		}
	}
	fmt.Println(C[128*256])
}
