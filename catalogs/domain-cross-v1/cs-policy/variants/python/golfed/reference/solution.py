def solve(i:str)->int:
 a=i.split();b,c=a[:2];d=False
 for j in range(3,3+int(a[2])*3,3):
  e,f,g=a[j:j+3];h=g=='*'or g==c
  if g.endswith('/*'):h=c.startswith(g[:-1])
  if f in('*',b)and h:
   if e=='deny':return 0
   d=True
 return int(d)
