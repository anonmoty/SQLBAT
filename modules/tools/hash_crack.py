import hashlib
from pathlib import Path
from core.utils import print_info, print_ok, print_warn
from modules.base import BaseModule

COMMON = ["password", "123456", "12345678", "123456789", "qwerty", "abc123",
          "password1", "admin", "letmein", "welcome", "monkey", "dragon",
          "111111", "iloveyou", "sunshine", "princess", "football", "123123",
          "toor", "root", "changeme", "pass", "1234", "12345"]

class Module(BaseModule):
    full_name = "tools/hash_crack"
    description = "Dictionary hash crack (MD5/SHA1/SHA256)"
    kind = "tool"
    default_options = {
        "HASH":     {"value": "", "required": True, "desc": "Hash to crack"},
        "ALGO":     {"value": "md5", "required": False, "desc": "md5|sha1|sha256|sha512"},
        "WORDLIST": {"value": "", "required": False, "desc": "Optional wordlist path"},
    }

    def run(self):
        target = self._get("HASH").strip().lower()
        algo = self._get("ALGO", "md5").lower()
        wl = self._get("WORDLIST", "").strip()
        if algo not in ("md5", "sha1", "sha256", "sha512"):
            raise ValueError("Supported: md5, sha1, sha256, sha512")

        words = list(COMMON)
        if wl:
            p = Path(wl)
            if p.exists():
                words += [w.strip() for w in p.read_text(errors="replace").splitlines() if w.strip()]
                print_info(f"Loaded {len(words)} words")
            else:
                print_warn(f"Wordlist not found: {wl}")

        print_info(f"Cracking {algo} hash: {target}")
        for w in words:
            h = hashlib.new(algo, w.encode()).hexdigest()
            if h == target:
                print_ok(f"Cracked! Password: {w!r}")
                return
        print_warn("Not cracked with current wordlist")
