from core.payloads import ERROR_SIGS, ERROR_PAYLOADS
from core.utils import print_info, print_ok, print_warn, print_err
from modules.base import BaseModule

class Module(BaseModule):
    full_name = "scan/sqli_error"
    description = "Error-based SQLi detection + DB fingerprint"
    kind = "scan"
    default_options = {
        "URL":       {"value": "", "required": True,  "desc": "Target URL"},
        "PARAM":     {"value": "", "required": True,  "desc": "Param to test"},
        "LOCATION":  {"value": "", "required": False, "desc": "GET|POST|COOKIE|HEADER"},
        "METHOD":    {"value": "GET", "required": False, "desc": "GET|POST|PUT"},
        "POST_DATA": {"value": "", "required": False, "desc": "POST body"},
        "COOKIE":    {"value": "", "required": False, "desc": "Cookie string"},
        "TIMEOUT":   {"value": "15", "required": False, "desc": "Request timeout"},
    }

    def run(self):
        inj = self.make_injector()
        timeout = float(self._get("TIMEOUT", "15"))
        base = inj.fire(self.client, "1", timeout) if inj.location != "GET" else self.client.get(inj.url, timeout=timeout)
        print_info(f"Baseline: status={base['status']} len={base['length']}")

        for payload in ERROR_PAYLOADS:
            try:
                resp = inj.fire(self.client, payload, timeout)
            except Exception as e:
                continue
            body = resp["body"]
            for db, sigs in ERROR_SIGS.items():
                for sig in sigs:
                    if sig.lower() in body.lower():
                        print_warn(f"[!] ERROR-BASED SQLi — {db}")
                        print_ok(f"    Payload : {payload!r}")
                        print_ok(f"    Evidence: {sig}")
                        self.session_manager.add_finding(
                            self.full_name, inj.url, inj.param, payload, sig, db
                        )
                        return
            print_info(f"  tried {payload!r} → status={resp['status']} len={resp['length']}")
        print_info("No error signature matched.")
