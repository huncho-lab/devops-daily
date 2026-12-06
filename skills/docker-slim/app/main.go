// notesd: a tiny notes API used for the 2026-12-06 Docker lab. GIVEN FILE, DON'T EDIT
// (criterion 14 checks its sha256). You containerise it; you don't change it.
//
// Contract
//
//	env PORT           listen port (default 8080)
//	env DATA_DIR       directory for notes.jsonl (default /data); must be writable
//	env API_TOKEN_FILE file holding the API token (default /run/secrets/api_token)
//	build-time ldflags -X main.version=<v> -X main.commit=<sha>  (defaults "dev" / "unknown")
//
//	GET  /              embedded static/index.html
//	GET  /healthz       200 {"status":"ok"}
//	GET  /version       200 {"version":..., "commit":..., "go":"go1.x.y"}
//	GET  /api/whoami    200 {"uid":n, "gid":n, "root_fs_read_only":bool, "shell_present":bool}
//	GET  /api/secret    200 {"configured":true, "sha256_prefix":"<first 8 hex of sha256(token)>"}
//	                    503 {"configured":false} if the file is missing or empty. Never returns the token.
//	GET  /api/notes     200 {"count":n, "notes":[{"id":1,"text":"..."}...]}
//	POST /api/notes     body {"text":"1..200 chars"} -> 201 {"id":n,"text":...}; 400 {"error":"text: ..."}
//	                    500 {"error":"storage: ..."} if DATA_DIR is not writable
//
//	notesd -healthcheck   GETs http://127.0.0.1:$PORT/healthz; exit 0 on 200, else 1.
//	                      Use it for HEALTHCHECK in images that have no shell, curl or wget.
package main

import (
	"bufio"
	"crypto/sha256"
	"embed"
	"encoding/hex"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"sync"
	"syscall"
	"time"
)

var (
	version = "dev"
	commit  = "unknown"
)

//go:embed static/index.html
var staticFS embed.FS

type config struct {
	port      string
	dataDir   string
	tokenFile string
}

func getenv(key, def string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return def
}

func loadConfig() config {
	return config{
		port:      getenv("PORT", "8080"),
		dataDir:   getenv("DATA_DIR", "/data"),
		tokenFile: getenv("API_TOKEN_FILE", "/run/secrets/api_token"),
	}
}

type note struct {
	ID   int    `json:"id"`
	Text string `json:"text"`
}

type store struct {
	mu   sync.Mutex
	path string
}

func (s *store) list() ([]note, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	return s.readLocked()
}

func (s *store) readLocked() ([]note, error) {
	f, err := os.Open(s.path)
	if errors.Is(err, os.ErrNotExist) {
		return []note{}, nil
	}
	if err != nil {
		return nil, err
	}
	defer f.Close()
	notes := []note{}
	sc := bufio.NewScanner(f)
	for sc.Scan() {
		var n note
		if err := json.Unmarshal(sc.Bytes(), &n); err == nil {
			notes = append(notes, n)
		}
	}
	return notes, sc.Err()
}

func (s *store) add(text string) (note, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	notes, err := s.readLocked()
	if err != nil {
		return note{}, err
	}
	n := note{ID: len(notes) + 1, Text: text}
	f, err := os.OpenFile(s.path, os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0o644)
	if err != nil {
		return note{}, err
	}
	defer f.Close()
	line, _ := json.Marshal(n)
	if _, err := f.Write(append(line, '\n')); err != nil {
		return note{}, err
	}
	return n, nil
}

func writeJSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

func rootIsReadOnly() bool {
	f, err := os.CreateTemp("/", ".notesd-rw-probe-")
	if err == nil {
		name := f.Name()
		f.Close()
		os.Remove(name)
		return false
	}
	return errors.Is(err, syscall.EROFS)
}

func shellPresent() bool {
	for _, p := range []string{"/bin/sh", "/bin/bash", "/busybox/sh"} {
		if _, err := os.Stat(p); err == nil {
			return true
		}
	}
	return false
}

func newMux(cfg config) http.Handler {
	st := &store{path: filepath.Join(cfg.dataDir, "notes.jsonl")}
	mux := http.NewServeMux()

	mux.HandleFunc("GET /{$}", func(w http.ResponseWriter, r *http.Request) {
		b, _ := staticFS.ReadFile("static/index.html")
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		_, _ = w.Write(b)
	})
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, map[string]string{"status": "ok"})
	})
	mux.HandleFunc("GET /version", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, map[string]string{"version": version, "commit": commit, "go": runtime.Version()})
	})
	mux.HandleFunc("GET /api/whoami", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, map[string]any{
			"uid":               os.Getuid(),
			"gid":               os.Getgid(),
			"root_fs_read_only": rootIsReadOnly(),
			"shell_present":     shellPresent(),
		})
	})
	mux.HandleFunc("GET /api/secret", func(w http.ResponseWriter, r *http.Request) {
		b, err := os.ReadFile(cfg.tokenFile)
		token := strings.TrimSpace(string(b))
		if err != nil || token == "" {
			writeJSON(w, http.StatusServiceUnavailable, map[string]bool{"configured": false})
			return
		}
		sum := sha256.Sum256([]byte(token))
		writeJSON(w, http.StatusOK, map[string]any{"configured": true, "sha256_prefix": hex.EncodeToString(sum[:])[:8]})
	})
	mux.HandleFunc("GET /api/notes", func(w http.ResponseWriter, r *http.Request) {
		notes, err := st.list()
		if err != nil {
			writeJSON(w, http.StatusInternalServerError, map[string]string{"error": "storage: " + err.Error()})
			return
		}
		writeJSON(w, http.StatusOK, map[string]any{"count": len(notes), "notes": notes})
	})
	mux.HandleFunc("POST /api/notes", func(w http.ResponseWriter, r *http.Request) {
		var body struct {
			Text *string `json:"text"`
		}
		dec := json.NewDecoder(io.LimitReader(r.Body, 4096))
		if err := dec.Decode(&body); err != nil || body.Text == nil {
			writeJSON(w, http.StatusBadRequest, map[string]string{"error": "text: required, JSON body {\"text\": \"...\"}"})
			return
		}
		text := strings.TrimSpace(*body.Text)
		if n := len([]rune(text)); n < 1 || n > 200 {
			writeJSON(w, http.StatusBadRequest, map[string]string{"error": "text: must be 1..200 characters"})
			return
		}
		n, err := st.add(text)
		if err != nil {
			writeJSON(w, http.StatusInternalServerError, map[string]string{"error": "storage: " + err.Error()})
			return
		}
		writeJSON(w, http.StatusCreated, n)
	})
	return mux
}

func healthcheck(port string) int {
	client := http.Client{Timeout: 2 * time.Second}
	resp, err := client.Get("http://127.0.0.1:" + port + "/healthz")
	if err != nil {
		fmt.Fprintln(os.Stderr, "healthcheck:", err)
		return 1
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		fmt.Fprintln(os.Stderr, "healthcheck: status", resp.StatusCode)
		return 1
	}
	return 0
}

func main() {
	hc := flag.Bool("healthcheck", false, "check /healthz on 127.0.0.1:$PORT and exit 0/1")
	flag.Parse()
	cfg := loadConfig()
	if *hc {
		os.Exit(healthcheck(cfg.port))
	}
	srv := &http.Server{
		Addr:              ":" + cfg.port,
		Handler:           newMux(cfg),
		ReadHeaderTimeout: 5 * time.Second,
	}
	log.Printf("notesd %s (%s) listening on :%s, data in %s", version, commit, cfg.port, cfg.dataDir)
	log.Fatal(srv.ListenAndServe())
}
