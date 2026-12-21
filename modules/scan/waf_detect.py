from core.utils import print_info, print_warn
from modules.base import BaseModule

WAF_SIGS = {
    "Cloudflare": ["cloudflare", "cf-ray", "__cfduid"],
    "AWS WAF":    ["awswaf", "x-amz-cf-id"],
    "ModSecurity":["mod_security", "modsecurity"],
    "Akamai":     ["akamai", "ak_bmsc"],
    "Sucuri":     ["sucuri", "x-sucuri-id"],
    "F5 BIG-IP":  ["bigipserver", "tscookie"],
    "Imperva":    ["imperva", "incap_ses"],
    "Barracuda":  ["barra", "bnsecurity"],
}

class Module(BaseModule):
    full_name = "scan/waf_detect"
    description = "Detect common Web Application Firewalls"
    kind = "scan"
    default_options = {
        "URL":     {"value": "", "required": True, "desc": "Target URL"},
        "TIMEOUT": {"value": "10", "required": False, "desc": "Request timeout"},
    }

    def run(self):
        url = self._get("URL")
        timeout = float(self._get("TIMEOUT", "10"))
        resp = self.client.get(url, timeout=timeout)
        headers = {k.lower(): str(v).lower() for k, v in resp.get("headers", {}).items()}
        print_info(f"Server: {headers.get('server', '(none)')}")
        blob = " ".join(f"{k} {v}" for k, v in headers.items()).lower()
        found = False
        for waf, sigs in WAF_SIGS.items():
            for sig in sigs:
                if sig in blob:
                    print_warn(f"[!] WAF: {waf} ({sig})")
                    found = True; break
        if not found: print_info("No obvious WAF signature")
