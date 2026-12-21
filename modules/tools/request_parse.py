from pathlib import Path
from core.utils import print_info, print_ok, print_warn
from modules.base import BaseModule

class Module(BaseModule):
    full_name = "tools/request_parse"
    description = "Parse a Burp/ZAP HTTP request file to extract URL/method/headers/body"
    kind = "tool"
    default_options = {
        "FILE": {"value": "", "required": True, "desc": "Path to raw HTTP request file"},
    }

    def run(self):
        p = Path(self._get("FILE").strip())
        if not p.exists():
            raise FileNotFoundError(f"File not found: {p}")
        raw = p.read_text(errors="replace")
        lines = raw.splitlines()
        if not lines:
            print_warn("Empty file"); return

        # First line: METHOD path HTTP/x.x
        parts = lines[0].split()
        method = parts[0] if len(parts) > 0 else "GET"
        path = parts[1] if len(parts) > 1 else "/"

        i = 1
        headers = {}
        while i < len(lines) and lines[i].strip():
            if ":" in lines[i]:
                k, v = lines[i].split(":", 1)
                headers[k.strip()] = v.strip()
            i += 1
        body = "\n".join(lines[i + 1:]) if i + 1 < len(lines) else ""

        host = headers.get("Host", "")
        scheme = "https" if ":443" in host else "http"
        url = f"{scheme}://{host}{path}"

        print_ok(f"Method : {method}")
        print_ok(f"URL    : {url}")
        print_ok(f"Headers: {len(headers)}")
        for k, v in headers.items(): print_info(f"  {k}: {v[:80]}")
        if body:
            print_ok(f"Body   : {body[:200]}")

        if self.config:
            self.config.setg("URL", url)
            self.config.setg("METHOD", method)
            if headers.get("Cookie"): self.config.setg("COOKIE", headers["Cookie"])
            if method.upper() in ("POST", "PUT") and body:
                self.config.setg("POST_DATA", body)
            print_ok("Global options set from request file")
