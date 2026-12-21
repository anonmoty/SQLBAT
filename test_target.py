#!/usr/bin/env python3
"""Intentionally vulnerable demo (LAB ONLY) - http://127.0.0.1:8000/user?id=1"""
import http.server, sqlite3, urllib.parse

conn = sqlite3.connect(":memory:", check_same_thread=False)
cur = conn.cursor()
cur.execute("CREATE TABLE users (id INTEGER, name TEXT, pass TEXT)")
cur.execute("INSERT INTO users VALUES (1, 'admin', 'secret')")
cur.execute("INSERT INTO users VALUES (2, 'guest', 'guest')")
cur.execute("INSERT INTO users VALUES (3, 'root',  'toor')")
conn.commit()

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        p = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(p.query)
        if p.path == "/user":
            uid = qs.get("id", ["1"])[0]
            try:
                r = cur.execute(f"SELECT name, pass FROM users WHERE id = '{uid}'").fetchone()
                body = f"Welcome {r[0]}, your password is {r[1]}" if r else "Invalid credentials"
            except Exception as e:
                body = f"SQLite error: {e}"
            self.send_response(200); self.end_headers()
            self.wfile.write(body.encode())
        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        ln = int(self.headers.get("Content-Length", "0"))
        data = self.rfile.read(ln).decode(errors="replace")
        qs = urllib.parse.parse_qs(data)
        uid = qs.get("id", ["1"])[0]
        try:
            r = cur.execute(f"SELECT name FROM users WHERE id = '{uid}'").fetchone()
            body = f"Hello {r[0]}" if r else "Unknown user"
        except Exception as e:
            body = f"SQLite error: {e}"
        self.send_response(200); self.end_headers()
        self.wfile.write(body.encode())

if __name__ == "__main__":
    print("LAB TEST SERVER → http://127.0.0.1:8000/user?id=1")
    print("Authorized local lab use only.")
    http.server.HTTPServer(("127.0.0.1", 8000), H).serve_forever()
