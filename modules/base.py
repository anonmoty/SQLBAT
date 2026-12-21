from core.injection import Injector

class BaseModule:
    full_name = "base"
    description = ""
    kind = "scan"
    category = ""
    implemented = True
    default_options = {}

    def __init__(self):
        self.options = {}
        for k, meta in self.default_options.items():
            if isinstance(meta, dict): self.options[k.upper()] = dict(meta)
            else: self.options[k.upper()] = {"value": str(meta), "required": False, "desc": ""}
        self.session_manager = None
        self.config = None
        self.client = None

    def set_option(self, key, value):
        key = key.upper()
        if key not in self.options: raise ValueError(f"Unknown option: {key}")
        self.options[key]["value"] = str(value)

    def get_option(self, key, default=""):
        m = self.options.get(key.upper())
        return m.get("value", default) if m else default

    def _get(self, key, default=""):
        v = self.get_option(key, "")
        if v and str(v).strip(): return v
        if self.config: return self.config.getg(key, default)
        return default

    def validate(self):
        missing = [k for k, m in self.options.items()
                   if m.get("required") and not str(m.get("value", "")).strip()]
        if missing:
            raise ValueError(f"Missing required option(s): {', '.join(missing)}")

    def show_options(self):
        from core.utils import color
        print(color(f"Module: {self.full_name}", "cyan"))
        print(color(f"Description: {self.description}", "white"))
        print()
        headers = ["Name", "Value", "Req", "Description"]
        rows = []
        for k in sorted(self.options):
            m = self.options[k]
            rows.append([k, str(m.get("value", "")),
                         "yes" if m.get("required") else "no",
                         str(m.get("desc", ""))])
        widths = [max(len(headers[i]), max([len(r[i]) for r in rows] or [0])) for i in range(4)]
        print("  " + "  ".join(headers[i].ljust(widths[i]) for i in range(4)))
        print("  " + "  ".join("-" * widths[i] for i in range(4)))
        for row in rows:
            print("  " + "  ".join(row[i].ljust(widths[i]) for i in range(4)))

    def make_injector(self):
        url = self._get("URL")
        param = self._get("PARAM")
        location = self._get("LOCATION", "").upper()
        method = self._get("METHOD", "GET").upper()
        post_data = self._get("POST_DATA", "")
        cookie = self._get("COOKIE", "")
        if not location:
            if method == "POST" and post_data and param in post_data: location = "POST"
            elif param and param in cookie and cookie: location = "COOKIE"
            else: location = "GET"
        return Injector(url, param, method=method, post_data=post_data,
                        cookie=cookie, location=location)

    def run(self):
        raise NotImplementedError
