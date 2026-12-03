struct v37<'a> { v38: &'a [u8], v4: usize }
impl<'a> v37<'a> {
    fn v44(&mut self) -> i64 {
        if self.v38[self.v4] == b'(' {
            self.v4 += 1;
            let v10 = self.v43();
            self.v4 += 1;
            return v10;
        }
        let mut v10 = 0;
        while self.v4 < self.v38.len() && self.v38[self.v4].is_ascii_digit() {
            v10 = v10 * 10 + (self.v38[self.v4] - b'0') as i64;
            self.v4 += 1;
        }
        v10
    }
    fn v41(&mut self) -> i64 {
        let mut v10 = self.v44();
        if self.v4 < self.v38.len() && self.v38[self.v4] == b'^' {
            self.v4 += 1;
            let v40 = self.v41();
            v10 = v10.pow(v40 as u32);
        }
        v10
    }
    fn v42(&mut self) -> i64 {
        let mut v10 = self.v41();
        while self.v4 < self.v38.len() && self.v38[self.v4] == b'*' {
            self.v4 += 1;
            v10 *= self.v41();
        }
        v10
    }
    fn v43(&mut self) -> i64 {
        let mut v10 = self.v42();
        while self.v4 < self.v38.len() && self.v38[self.v4] == b'+' {
            self.v4 += 1;
            v10 += self.v42();
        }
        v10
    }
}
pub fn solve(v102: &str) -> String {
    v37 { v38: v102.as_bytes(), v4: 0 }.v43().to_string()
}
