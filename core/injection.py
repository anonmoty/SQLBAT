import urllib.parse

class InjectionPoint:
    LABELS = ("GET", "POST", "COOKIE", "HEADER")
    def __init__(self, label, name, base_value="", method="GET"):
        self.label = label
        self.name = name
        self.base_value = base_value
        self.method = method
    def __repr__(self):
        return f"[{self.label}] {self.name}={str(self.base_value)[:40]}"

def extract_get(url):
    p = urllib.parse.urlparse(url)
    qs = urllib.parse.parse_qs(p.query, keep_blank_values=True)
    return [InjectionPoint("GET", k, v[0] if v else "") for k, v in qs.items()]

def extract_post(data):
    if not data: return []
    qs = urllib.parse.parse_qs(data, keep_blank_values=True)
    return [InjectionPoint("POST", k, v[0] if v else "") for k, v in qs.items()]

def extract_cookie(cookie_str):
    if not cookie_str: return []
    result = []
    for kv in cookie_str.split(";"):
        kv = kv.strip()
        if "=" in kv:
            k, v = kv.split("=", 1)
            result.append(InjectionPoint("COOKIE", k.strip(), v.strip()))
    return result

def apply_get(url, param, value):
    p = urllib.parse.urlparse(url)
    qs = urllib.parse.parse_qs(p.query, keep_blank_values=True)
    qs[param] = [value]
    q = urllib.parse.urlencode(qs, doseq=True)
    return urllib.parse.urlunparse((p.scheme, p.netloc, p.path, p.params, q, p.fragment))

def apply_post(data, param, value):
    qs = urllib.parse.parse_qs(data, keep_blank_values=True)
    qs[param] = [value]
    return urllib.parse.urlencode(qs, doseq=True)

def apply_cookie(cookie_str, param, value):
    parts, found = [], False
    for kv in cookie_str.split(";"):
        kv = kv.strip()
        if not kv: continue
        if "=" in kv:
            k, v = kv.split("=", 1)
            if k.strip() == param:
                parts.append(f"{param}={value}"); found = True; continue
        parts.append(kv)
    if not found: parts.append(f"{param}={value}")
    return "; ".join(parts)

class Injector:
    def __init__(self, url, param, method="GET", post_data="",
                 cookie="", headers=None, location="GET",
                 prefix="'", suffix="-- "):
        self.url = url
        self.param = param
        self.method = method
        self.post_data = post_data
        self.cookie = cookie
        self.headers = dict(headers or {})
        self.location = location.upper()
        self.prefix = prefix
        self.suffix = suffix

    def wrap(self, middle):
        return f"{self.prefix}{middle}{self.suffix}"

    def fire(self, client, payload, timeout=None):
        url = self.url
        data = None
        hdrs = dict(self.headers)
        if self.location == "GET":
            url = apply_get(url, self.param, payload)
        elif self.location == "POST":
            data = apply_post(self.post_data, self.param, payload)
        elif self.location == "COOKIE":
            hdrs["Cookie"] = apply_cookie(self.cookie, self.param, payload)
        elif self.location == "HEADER":
            hdrs[self.param] = payload
        method = self.method or ("POST" if self.location == "POST" else "GET")
        return client.request(url, method=method, data=data, headers=hdrs, timeout=timeout)
