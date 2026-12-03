struct Parser<'a> { expression: &'a [u8], cursor: usize }
impl<'a> Parser<'a> {
    fn atom(&mut self) -> i64 {
        if self.expression[self.cursor] == b'(' {
            self.cursor += 1;
            let value = self.addition();
            self.cursor += 1;
            return value;
        }
        let mut value = 0;
        while self.cursor < self.expression.len() && self.expression[self.cursor].is_ascii_digit() {
            value = value * 10 + (self.expression[self.cursor] - b'0') as i64;
            self.cursor += 1;
        }
        value
    }
    fn power(&mut self) -> i64 {
        let mut value = self.atom();
        if self.cursor < self.expression.len() && self.expression[self.cursor] == b'^' {
            self.cursor += 1;
            let exponent = self.power();
            value = value.pow(exponent as u32);
        }
        value
    }
    fn product(&mut self) -> i64 {
        let mut value = self.power();
        while self.cursor < self.expression.len() && self.expression[self.cursor] == b'*' {
            self.cursor += 1;
            value *= self.power();
        }
        value
    }
    fn addition(&mut self) -> i64 {
        let mut value = self.product();
        while self.cursor < self.expression.len() && self.expression[self.cursor] == b'+' {
            self.cursor += 1;
            value += self.product();
        }
        value
    }
}
pub fn solve(line: &str) -> String {
    Parser { expression: line.as_bytes(), cursor: 0 }.addition().to_string()
}
