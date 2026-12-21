import os, sys
C = {"red":"\033[91m","green":"\033[92m","yellow":"\033[93m","blue":"\033[94m",
     "magenta":"\033[95m","cyan":"\033[96m","white":"\033[97m","reset":"\033[0m"}
def color(t, n="white"):
    if not sys.stdout.isatty() or os.environ.get("NO_COLOR"): return str(t)
    return f"{C.get(n,C['white'])}{t}{C['reset']}"
def print_info(m): print(color("[*] "+str(m), "blue"))
def print_ok(m): print(color("[+] "+str(m), "green"))
def print_warn(m): print(color("[!] "+str(m), "yellow"))
def print_err(m): print(color("[-] "+str(m), "red"))
