import ssl, time, urllib.request, urllib.error, http.cookiejar
SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE

class HttpClient:
    def __init__(self, timeout=15, proxy=None, headers=None, user_agent=None,
                 delay=0, retries=2, follow_redirects=True):
        self.timeout = timeout
        self.base_headers = dict(headers or {})
        self.user_agent = user_agent or "sqlbat/2.0"
        self.delay = float(delay)
        self.retries = int(retries)
        handlers = []
        if proxy:
            handlers.append(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
        if not follow_redirects:
            class NoRedir(urllib.request.HTTPRedirectHandler):
                def redirect_request(self, *a, **kw): return None
            handlers.append(NoRedir())
        handlers.append(urllib.request.HTTPSHandler(context=SSL_CTX))
        handlers.append(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.opener = urllib.request.build_opener(*handlers)

    def request(self, url, method="GET", data=None, headers=None, timeout=None):
        if self.delay > 0: time.sleep(self.delay)
        hdrs = {"User-Agent": self.user_agent}
        hdrs.update(self.base_headers)
        if headers: hdrs.update(headers)
        body = data.encode() if isinstance(data, str) else data
        if body and method.upper() in ("POST", "PUT", "PATCH") and "Content-Type" not in hdrs:
            hdrs["Content-Type"] = "application/x-www-form-urlencoded"
        last_err = None
        for _ in range(self.retries + 1):
            t0 = time.time()
            try:
                req = urllib.request.Request(url, data=body, headers=hdrs, method=method)
                with self.opener.open(req, timeout=timeout or self.timeout) as r:
                    raw = r.read()
                    return {"ok": True, "status": r.status,
                            "body": raw.decode("utf-8", errors="replace"),
                            "raw": raw, "headers": dict(r.headers),
                            "length": len(raw), "time": time.time() - t0}
            except urllib.error.HTTPError as e:
                try: raw = e.read()
                except Exception: raw = b""
                return {"ok": False, "status": e.code,
                        "body": raw.decode("utf-8", errors="replace"),
                        "raw": raw, "headers": dict(e.headers) if e.headers else {},
                        "length": len(raw), "time": time.time() - t0,
                        "error": str(e)}
            except Exception as e:
                last_err = e
        return {"ok": False, "status": 0, "body": "", "raw": b"",
                "headers": {}, "length": 0, "time": 0, "error": str(last_err)}

    def get(self, url, **kw): return self.request(url, "GET", **kw)
    def post(self, url, data, **kw): return self.request(url, "POST", data=data, **kw)
