package main

import "fmt"

func main() {
	n := 10000000
	memo := make([]int, n)
	memo[1] = 1
	best := 0
	for i := 2; i < n; i++ {
		x := int64(i)
		steps := 0
		for x >= int64(n) || memo[x] == 0 {
			if x%2 == 0 {
				x /= 2
			} else {
				x = 3*x + 1
			}
			steps++
		}
		steps += memo[x]
		memo[i] = steps
		if steps > best {
			best = steps
		}
	}
	fmt.Println(best)
}
