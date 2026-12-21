import json, threading, time
from pathlib import Path
from core.utils import print_ok, print_warn

class SessionManager:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.sessions = []
        self.counter = 1
        self._load()

    def _load(self):
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text())
                if isinstance(data, list):
                    self.sessions = data
                    ids = [int(s.get("id", 0)) for s in data]
                    self.counter = (max(ids) + 1) if ids else 1
            except Exception as e:
                print_warn(f"Load failed: {e}")

    def _save(self):
        try:
            self.path.write_text(json.dumps(self.sessions, indent=2))
        except Exception as e:
            print_warn(f"Save failed: {e}")

    def add_finding(self, module, target, param, payload, evidence, db=""):
        with self.lock:
            sid = self.counter
            self.counter += 1
            self.sessions.append({
                "id": sid, "module": module, "target": target,
                "param": param, "payload": payload,
                "evidence": str(evidence)[:200], "db": db,
                "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            })
            self._save()
        print_ok(f"Finding #{sid} recorded ({module})")
        return sid

    def list(self):
        with self.lock: return list(self.sessions)

    def clear(self):
        with self.lock:
            self.sessions = []; self.counter = 1; self._save()
