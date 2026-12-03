class d:
 def __init__(self,e):self.e=e;self.g=0
 def j(self):
  if self.e[self.g]=='(':self.g+=1;a=self.i();self.g+=1;return a
  f=self.g
  while self.g<len(self.e)and self.e[self.g].isdigit():self.g+=1
  return int(self.e[f:self.g])
 def h(self):
  a=self.j()
  while self.g<len(self.e)and self.e[self.g]=='*':self.g+=1;a*=self.j()
  return a
 def i(self):
  a=self.h()
  while self.g<len(self.e)and self.e[self.g]=='+':self.g+=1;a+=self.h()
  return a
def solve(b):c=d(b);a=c.i();return str(a)if c.g==len(b)else'ERROR'
