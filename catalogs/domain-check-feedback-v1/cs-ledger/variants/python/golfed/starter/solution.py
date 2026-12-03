def solve(d:str)->int:
 a=d.split();b=0
 for e in range(1,1+int(a[0])*3,3):
  c,f,g=a[e:e+3]
  if c=='A':b+=int(g)
 return b
