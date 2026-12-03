def solve(h:str)->int:
 a=h.split();b=0;d=set();e={};g=set()
 for i in range(1,1+int(a[0])*3,3):
  f,j,k=a[i:i+3]
  if j in d:continue
  d.add(j)
  if f=='A':c=int(k);e[j]=c;b+=c
  elif k in e and k not in g:b-=e[k];g.add(k)
 return b
