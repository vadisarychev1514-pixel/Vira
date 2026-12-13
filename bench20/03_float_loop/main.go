package main

import "fmt"

func main() {
	var s float64 = 0
	for k := int64(0); k < 200000000; k++ {
		s += float64(k%8+1) * 0.5 / float64(k+1)
	}
	fmt.Printf("%f\n", s)
}
