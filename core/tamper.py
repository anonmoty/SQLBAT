import urllib.parse, random

def comment_space(p): return p.replace(" ", "/**/")
def space70(p): return p.replace(" ", "%20")
def space2plus(p): return p.replace(" ", "+")
def space2tab(p): return p.replace(" ", "%09")
def space2hash(p): return p.replace(" ", "%23")
def charencode(p): return "".join(f"%{ord(c):02x}" if c.isalnum() else c for c in p)
def charencode_all(p): return "".join(f"%{ord(c):02x}" for c in p)
def urlencode(p): return urllib.parse.quote(p, safe="")
def double_urlencode(p): return urllib.parse.quote(urllib.parse.quote(p, safe=""), safe="")
def randomcase(p):
    return "".join(c.upper() if random.random() > 0.5 else c.lower() for c in p)
def upperlower(p):
    return "".join(c.upper() if i % 2 == 0 else c.lower() for i, c in enumerate(p))
def lowercase(p): return p.lower()
def versioned_comment(p):
    return f"/*!{random.randint(50000, 55000)}{p}*/"
def between(p):
    return p.replace("=", " BETWEEN 0 AND ")

TAMPERS = {
    "comment_space":     comment_space,
    "space2comment":     comment_space,
    "space2plus":        space2plus,
    "space2tab":         space2tab,
    "space2hash":        space2hash,
    "space70":           space70,
    "charencode":        charencode,
    "charencode_all":    charencode_all,
    "urlencode":         urlencode,
    "double_urlencode":  double_urlencode,
    "randomcase":        randomcase,
    "upperlower":        upperlower,
    "versioned_comment": versioned_comment,
    "lowercase":         lowercase,
    "between":           between,
}

def apply_tamper(payload, names):
    out = payload
    for name in names:
        fn = TAMPERS.get(name.strip().lower())
        if fn: out = fn(out)
    return out

def list_tampers():
    return sorted(TAMPERS.keys())
