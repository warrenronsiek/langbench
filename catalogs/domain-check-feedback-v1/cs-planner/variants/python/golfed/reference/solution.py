def solve(b):
 a=list(map(int,b.split()));c,d=a[:2];e=[[False]*c for _ in range(c)]
 for f in range(d):g,h=a[2+f*2:4+f*2];e[g][h]=True
 i=[False]*c;j=[]
 for k in range(c):
  o=-1
  for l in range(c):
   if i[l]:continue
   m=True
   for n in range(c):
    if e[n][l]and(not i[n]):m=False
   if m:o=l;break
  if o<0:return'CYCLE'
  i[o]=True;j.append(str(o))
 return' '.join(j)or'EMPTY'
