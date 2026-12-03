class c:
 def __init__(self,d):self.d=d;self.f=0
 def k(self):
  if self.d[self.f]=='(':self.f+=1;a=self.j();self.f+=1;return a
  e=self.f
  while self.f<len(self.d)and self.d[self.f].isdigit():self.f+=1
  return int(self.d[e:self.f])
 def h(self):
  a=self.k()
  if self.f<len(self.d)and self.d[self.f]=='^':self.f+=1;g=self.h();a=a**g
  return a
 def i(self):
  a=self.h()
  while self.f<len(self.d)and self.d[self.f]=='*':self.f+=1;a*=self.h()
  return a
 def j(self):
  a=self.i()
  while self.f<len(self.d)and self.d[self.f]=='+':self.f+=1;a+=self.i()
  return a
def solve(b):return str(c(b).j())
