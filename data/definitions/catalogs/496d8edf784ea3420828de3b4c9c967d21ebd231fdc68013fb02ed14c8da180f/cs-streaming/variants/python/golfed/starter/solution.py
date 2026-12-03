def solve(b):
 a=list(map(int,b.split()));c=a[2];d=[];e=[]
 for f in range(c):
  k,g,h=a[3+f*3:6+f*3]
  if k==0:d.append(h)
  else:
   i=0
   for j in d:i+=j
   e.append(str(i))
 return' '.join(e)or'EMPTY'
