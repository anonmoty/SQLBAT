import importlib.util
from pathlib import Path
from core.utils import print_warn
from modules.base import BaseModule

class ModuleManager:
    def __init__(self, modules_dir, config, session_manager):
        self.modules_dir = Path(modules_dir)
        self.config = config
        self.session_manager = session_manager
        self.modules = {}
        self.load_all()

    def load_all(self):
        for py in sorted(self.modules_dir.rglob("*.py")):
            if py.name in ("__init__.py", "base.py"): continue
            rel = py.relative_to(self.modules_dir)
            mod_name = "sqlbat_mod_" + "_".join(rel.with_suffix("").parts)
            try:
                spec = importlib.util.spec_from_file_location(mod_name, py)
                m = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(m)
            except Exception as e:
                print_warn(f"Load {rel}: {e}"); continue
            entries = []
            if hasattr(m, "MODULES"): entries = m.MODULES
            elif hasattr(m, "MODULE"): entries = [m.MODULE]
            for entry in entries:
                try:
                    if isinstance(entry, BaseModule): cls = entry.__class__
                    elif isinstance(entry, type) and issubclass(entry, BaseModule): cls = entry
                    else: continue
                    inst = cls()
                    self.modules[inst.full_name.lower()] = cls
                except Exception as e:
                    print_warn(f"Register {rel}: {e}")

    def count(self): return len(self.modules)
    def list_modules(self):
        return [self.modules[k] for k in sorted(self.modules)]

    def search(self, kw):
        kw = kw.lower(); out = []
        for cls in self.modules.values():
            blob = " ".join(str(getattr(cls, a, "")) for a in
                            ("full_name", "description", "kind", "category")).lower()
            if kw in blob: out.append(cls)
        return sorted(out, key=lambda c: c.full_name)

    def get_module(self, name):
        k = name.lower()
        if k in self.modules: return self._instantiate(self.modules[k])
        matches = [cls for mn, cls in self.modules.items() if k in mn]
        if len(matches) == 1: return self._instantiate(matches[0])
        if len(matches) > 1:
            raise ValueError(f"Ambiguous: {', '.join(sorted(c.full_name for c in matches[:10]))}")
        raise ValueError(f"Module not found: {name}")

    def _instantiate(self, cls):
        inst = cls()
        inst.session_manager = self.session_manager
        inst.config = self.config
        for k, v in self.config.global_options.items():
            if k in inst.options: inst.options[k]["value"] = str(v)
        return inst
