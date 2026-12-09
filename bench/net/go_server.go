// go_server.go — HTTP/1.1 keep-alive reference server for bench/net.
// Handler writes a small JSON body. keep-alive is the net/http default.
package main

import (
	"encoding/json"
	"log"
	"net/http"
	"os"
)

func main() {
	addr := ":8080"
	if len(os.Args) > 1 {
		addr = os.Args[1]
	}

	mux := http.NewServeMux()
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]bool{"ok": true})
	})

	log.Println("http listening on", addr)
	log.Fatal(http.ListenAndServe(addr, mux))
}