package main

import "fmt"

func main() {
	var s int64 = 0
	for k := int64(0); k < 1000000000; k++ {
		s += k % 7
	}
	fmt.Println(s)
}
