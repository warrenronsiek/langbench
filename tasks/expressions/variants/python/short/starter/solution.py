class v37:
    def __init__(self, v38):
        self.v38 = v38
        self.v4 = 0

    def v44(self):
        if self.v38[self.v4] == "(":
            self.v4 += 1
            v10 = self.v43()
            self.v4 += 1
            return v10
        v39 = self.v4
        while self.v4 < len(self.v38) and self.v38[self.v4].isdigit():
            self.v4 += 1
        return int(self.v38[v39:self.v4])

    def v42(self):
        v10 = self.v44()
        while self.v4 < len(self.v38) and self.v38[self.v4] == "*":
            self.v4 += 1
            v10 *= self.v44()
        return v10

    def v43(self):
        v10 = self.v42()
        while self.v4 < len(self.v38) and self.v38[self.v4] == "+":
            self.v4 += 1
            v10 += self.v42()
        return v10


def solve(v102):
    v103 = v37(v102)
    v10 = v103.v43()
    return str(v10) if v103.v4 == len(v102) else "ERROR"
