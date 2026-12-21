class FrameworkConfig:
    def __init__(self):
        self.global_options = {}
    def setg(self, k, v): self.global_options[k.upper()] = str(v)
    def unsetg(self, k): return self.global_options.pop(k.upper(), None)
    def getg(self, k, default=""): return self.global_options.get(k.upper(), default)
