class Parser:
    def __init__(self, expression):
        self.expression = expression
        self.cursor = 0

    def atom(self):
        if self.expression[self.cursor] == "(":
            self.cursor += 1
            value = self.addition()
            self.cursor += 1
            return value
        start = self.cursor
        while self.cursor < len(self.expression) and self.expression[self.cursor].isdigit():
            self.cursor += 1
        return int(self.expression[start:self.cursor])

    def product(self):
        value = self.atom()
        while self.cursor < len(self.expression) and self.expression[self.cursor] == "*":
            self.cursor += 1
            value *= self.atom()
        return value

    def addition(self):
        value = self.product()
        while self.cursor < len(self.expression) and self.expression[self.cursor] == "+":
            self.cursor += 1
            value += self.product()
        return value


def solve(line):
    parser = Parser(line)
    value = parser.addition()
    return str(value) if parser.cursor == len(line) else "ERROR"
