package main

import "fmt"

func main() {
	var s int64 = 0
	for t := int64(0); t < 99999999; t++ {
		switch t % 4 {
		case 0, 1, 2:
			s += 2
		default:
			s += 1
		}
	}
	fmt.Println(s)
}
