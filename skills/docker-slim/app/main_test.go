// GIVEN FILE, DON'T EDIT. The 8 tests for notesd. Run: cd skills/docker-slim/app && go test -v ./...
package main

import (
	"encoding/json"
	"net"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func testServer(t *testing.T, tokenFile string) *httptest.Server {
	t.Helper()
	cfg := config{port: "0", dataDir: t.TempDir(), tokenFile: tokenFile}
	srv := httptest.NewServer(newMux(cfg))
	t.Cleanup(srv.Close)
	return srv
}

func getJSON(t *testing.T, url string, wantStatus int) map[string]any {
	t.Helper()
	resp, err := http.Get(url)
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	if resp.StatusCode != wantStatus {
		t.Fatalf("GET %s: status %d, want %d", url, resp.StatusCode, wantStatus)
	}
	var m map[string]any
	if err := json.NewDecoder(resp.Body).Decode(&m); err != nil {
		t.Fatal(err)
	}
	return m
}

func post(t *testing.T, url, body string) (int, map[string]any) {
	t.Helper()
	resp, err := http.Post(url, "application/json", strings.NewReader(body))
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	var m map[string]any
	_ = json.NewDecoder(resp.Body).Decode(&m)
	return resp.StatusCode, m
}

func TestHealthz(t *testing.T) {
	srv := testServer(t, "/nonexistent")
	if m := getJSON(t, srv.URL+"/healthz", 200); m["status"] != "ok" {
		t.Fatalf("got %v", m)
	}
}

func TestVersionDefaults(t *testing.T) {
	srv := testServer(t, "/nonexistent")
	m := getJSON(t, srv.URL+"/version", 200)
	if m["version"] != "dev" || m["commit"] != "unknown" || !strings.HasPrefix(m["go"].(string), "go1.") {
		t.Fatalf("got %v", m)
	}
}

func TestIndexIsEmbedded(t *testing.T) {
	srv := testServer(t, "/nonexistent")
	resp, err := http.Get(srv.URL + "/")
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 || !strings.HasPrefix(resp.Header.Get("Content-Type"), "text/html") {
		t.Fatalf("status %d, type %q", resp.StatusCode, resp.Header.Get("Content-Type"))
	}
}

func TestNotesRoundTrip(t *testing.T) {
	srv := testServer(t, "/nonexistent")
	if m := getJSON(t, srv.URL+"/api/notes", 200); m["count"].(float64) != 0 {
		t.Fatalf("want empty, got %v", m)
	}
	for i, text := range []string{"first", "second"} {
		status, m := post(t, srv.URL+"/api/notes", `{"text":"`+text+`"}`)
		if status != 201 || m["id"].(float64) != float64(i+1) || m["text"] != text {
			t.Fatalf("POST %q: %d %v", text, status, m)
		}
	}
	if m := getJSON(t, srv.URL+"/api/notes", 200); m["count"].(float64) != 2 {
		t.Fatalf("want 2, got %v", m)
	}
}

func TestNotesValidation(t *testing.T) {
	srv := testServer(t, "/nonexistent")
	for _, body := range []string{`not json`, `{}`, `{"text":""}`, `{"text":"   "}`, `{"text":"` + strings.Repeat("x", 201) + `"}`} {
		status, m := post(t, srv.URL+"/api/notes", body)
		if status != 400 || !strings.HasPrefix(m["error"].(string), "text:") {
			t.Fatalf("body %.20q: %d %v", body, status, m)
		}
	}
}

func TestSecretMissingAndPresent(t *testing.T) {
	missing := testServer(t, filepath.Join(t.TempDir(), "nope"))
	if m := getJSON(t, missing.URL+"/api/secret", 503); m["configured"] != false {
		t.Fatalf("got %v", m)
	}
	f := filepath.Join(t.TempDir(), "api_token")
	if err := os.WriteFile(f, []byte("s3cret\n"), 0o600); err != nil {
		t.Fatal(err)
	}
	present := testServer(t, f)
	m := getJSON(t, present.URL+"/api/secret", 200)
	// sha256("s3cret") = 1ec1c26b...; the trailing newline must be ignored
	if m["configured"] != true || m["sha256_prefix"] != "1ec1c26b" {
		t.Fatalf("got %v", m)
	}
}

func TestWhoami(t *testing.T) {
	srv := testServer(t, "/nonexistent")
	m := getJSON(t, srv.URL+"/api/whoami", 200)
	for _, k := range []string{"uid", "gid", "root_fs_read_only", "shell_present"} {
		if _, ok := m[k]; !ok {
			t.Fatalf("missing %q in %v", k, m)
		}
	}
	if int(m["uid"].(float64)) != os.Getuid() {
		t.Fatalf("uid %v, want %d", m["uid"], os.Getuid())
	}
}

func TestHealthcheckFlag(t *testing.T) {
	srv := testServer(t, "/nonexistent")
	_, port, _ := net.SplitHostPort(strings.TrimPrefix(srv.URL, "http://"))
	if code := healthcheck(port); code != 0 {
		t.Fatalf("healthy server: exit %d", code)
	}
	ln, _ := net.Listen("tcp", "127.0.0.1:0")
	_, closed, _ := net.SplitHostPort(ln.Addr().String())
	ln.Close()
	if code := healthcheck(closed); code != 1 {
		t.Fatalf("closed port: exit %d", code)
	}
}
