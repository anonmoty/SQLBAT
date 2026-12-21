import shlex
from banner import show_banner, VERSION
from core.utils import color, print_err, print_info, print_ok, print_warn
from core.http_client import HttpClient

class Console:
    def __init__(self, manager, session_manager, config):
        self.manager = manager
        self.session_manager = session_manager
        self.config = config
        self.current_module = None
        self.client = None

    def run(self):
        show_banner()
        print_info("Type 'help' for commands. Authorized lab use only.")
        while True:
            try:
                line = input(self.prompt()).strip()
            except (EOFError, KeyboardInterrupt):
                print(); break
            if not line: continue
            try:
                if self.handle(line) == "exit": break
            except Exception as e:
                print_err(str(e))

    def prompt(self):
        if self.current_module:
            return f"sqlbat {self.current_module.full_name} > "
        return "sqlbat > "

    def ensure_client(self):
        if self.client is None:
            proxy = self.config.getg("PROXY") or None
            delay = float(self.config.getg("DELAY", "0") or "0")
            retries = int(self.config.getg("RETRIES", "2") or "2")
            ua = self.config.getg("USER_AGENT", "sqlbat/2.0")
            timeout = float(self.config.getg("TIMEOUT", "15") or "15")
            self.client = HttpClient(timeout=timeout, proxy=proxy, user_agent=ua,
                                     delay=delay, retries=retries)
        return self.client

    def handle(self, line):
        parts = shlex.split(line)
        cmd = parts[0].lower(); args = parts[1:]
        if cmd in ("exit", "quit"): return "exit"
        if cmd == "help": self.print_help()
        elif cmd == "banner": show_banner()
        elif cmd == "search":
            if not args: raise ValueError("Usage: search <kw>")
            self.do_search(" ".join(args))
        elif cmd == "use":
            if not args: raise ValueError("Usage: use <mod>")
            self.current_module = self.manager.get_module(args[0])
            print_ok(f"Using: {self.current_module.full_name}")
        elif cmd == "show":
            if not args: raise ValueError("Usage: show modules|options|findings|points")
            sub = args[0].lower()
            if sub in ("modules", "all"): self.do_show_modules()
            elif sub in ("options", "opts"): self.do_show_options()
            elif sub in ("findings", "sessions"): self.do_findings()
            elif sub in ("points", "injection", "injection_points"): self.do_show_points()
            else: raise ValueError(f"Unknown: {sub}")
        elif cmd in ("options", "opts"): self.do_show_options()
        elif cmd == "set":
            if not self.current_module: raise ValueError("No module")
            if len(args) < 2: raise ValueError("Usage: set <opt> <val>")
            k = args[0].upper(); v = " ".join(args[1:])
            self.current_module.set_option(k, v); print_ok(f"{k} => {v}")
        elif cmd == "setg":
            if len(args) < 2: raise ValueError("Usage: setg <opt> <val>")
            self.config.setg(args[0].upper(), " ".join(args[1:]))
            print_ok(f"Global {args[0].upper()} => {' '.join(args[1:])}")
        elif cmd == "url" and args:
            self.config.setg("URL", args[0]); print_ok(f"URL => {args[0]}")
        elif cmd == "param" and args:
            self.config.setg("PARAM", args[0]); print_ok(f"PARAM => {args[0]}")
        elif cmd == "method" and args:
            self.config.setg("METHOD", args[0].upper()); print_ok(f"METHOD => {args[0].upper()}")
        elif cmd == "post" and args:
            self.config.setg("POST_DATA", " ".join(args))
            print_ok(f"POST_DATA => {' '.join(args)}")
        elif cmd == "cookie" and args:
            self.config.setg("COOKIE", " ".join(args))
            print_ok(f"COOKIE => {' '.join(args)}")
        elif cmd == "proxy" and args:
            self.config.setg("PROXY", args[0]); self.client = None
            print_ok(f"PROXY => {args[0]}")
        elif cmd == "ua" and args:
            self.config.setg("USER_AGENT", " ".join(args)); self.client = None
            print_ok(f"UA => {' '.join(args)}")
        elif cmd == "tamper" and args:
            self.config.setg("TAMPER", " ".join(args))
            print_ok(f"TAMPER => {' '.join(args)}")
        elif cmd in ("run", "exploit"):
            if not self.current_module: raise ValueError("No module")
            self.current_module.validate()
            self.current_module.session_manager = self.session_manager
            self.current_module.client = self.ensure_client()
            self.current_module.config = self.config
            self.current_module.run()
        elif cmd == "back":
            if not self.current_module: raise ValueError("No module")
            self.current_module = None; print_info("Back")
        elif cmd in ("findings", "sessions"):
            if args and args[0] == "clear":
                self.session_manager.clear(); print_ok("Cleared")
            else: self.do_findings()
        elif cmd == "version": print_info(f"sqlbat v{VERSION}")
        elif cmd == "tampers":
            from core.tamper import list_tampers
            print(color("Tampers: " + ", ".join(list_tampers()), "cyan"))
        else: raise ValueError(f"Unknown: {cmd}")
        return None

    def print_help(self):
        print(color("Commands:", "cyan"))
        print("""  banner                        Show banner
  search <kw>                   Search modules
  show modules                  List modules
  show options                  Module options
  show points                   Show detected injection points
  use <module>                  Select module
  set <opt> <val>               Set module option
  setg <opt> <val>              Set global option
  url <url>                     Shortcut: setg URL
  param <name>                  Shortcut: setg PARAM
  method <GET|POST>             Shortcut: setg METHOD
  post <data=val&data2=val2>    Shortcut: setg POST_DATA
  cookie <k=v; k2=v2>           Shortcut: setg COOKIE
  proxy <http://127.0.0.1:8080> Shortcut: setg PROXY (+ reset client)
  ua <string>                   Shortcut: setg USER_AGENT (+ reset client)
  tamper <name1,name2>          Apply tamper scripts
  tampers                       List all tampers
  run                           Run selected module
  back                          Leave module
  findings                      List findings
  findings clear                Clear findings
  version                       Show version
  exit                          Exit""")

    def do_show_modules(self):
        mods = self.manager.list_modules()
        print(color(f"Modules ({len(mods)}):", "cyan"))
        for cls in mods:
            print(f"  [{cls.kind:<8}] {cls.full_name:<35} {cls.description}")

    def do_search(self, kw):
        res = self.manager.search(kw)
        if not res: print_warn(f"No match: {kw}"); return
        print(color(f"Results for '{kw}':", "cyan"))
        for cls in res:
            print(f"  [{cls.kind:<8}] {cls.full_name:<35} {cls.description}")

    def do_show_options(self):
        if self.current_module:
            self.current_module.show_options(); return
        print(color("Global options:", "cyan"))
        if not self.config.global_options: print("  (none)")
        else:
            for k in sorted(self.config.global_options):
                print(f"  {k} = {self.config.global_options[k]}")

    def do_show_points(self):
        from core.injection import extract_get, extract_post, extract_cookie
        url = self.config.getg("URL"); post = self.config.getg("POST_DATA")
        cookie = self.config.getg("COOKIE")
        pts = []
        if url: pts += extract_get(url)
        if post: pts += extract_post(post)
        if cookie: pts += extract_cookie(cookie)
        if not pts: print_warn("No injection points"); return
        print(color("Injection points:", "cyan"))
        for p in pts: print(f"  {p}")

    def do_findings(self):
        ss = self.session_manager.list()
        if not ss: print_warn("No findings"); return
        print(color("Findings:", "cyan"))
        for s in ss:
            print(f"  #{s['id']} [{s['module']}]")
            print(f"      target  = {s['target']}")
            print(f"      param   = {s['param']}")
            print(f"      payload = {s['payload'][:80]}")
            print(f"      evidence= {s['evidence'][:80]}")
            print(f"      db      = {s.get('db','')}")
