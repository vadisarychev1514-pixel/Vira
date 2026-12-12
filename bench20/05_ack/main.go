package main

import "fmt"

var memo [4][20000]int64

func ack(m, n int64) int64 {
	if memo[m][n] >= 0 {
		return memo[m][n]
	}
	var r int64
	if m == 0 {
		r = n + 1
	} else if n == 0 {
		r = ack(m-1, 1)
	} else {
		r = ack(m-1, ack(m, n-1))
	}
	memo[m][n] = r
	return r
}

func main() {
	for i := 0; i < 4; i++ {
		for j := 0; j < 20000; j++ {
			memo[i][j] = -1
		}
	}
	fmt.Println(ack(3, 10))
}
