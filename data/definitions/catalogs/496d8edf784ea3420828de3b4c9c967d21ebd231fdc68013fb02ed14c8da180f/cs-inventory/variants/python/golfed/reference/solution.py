def solve(b):
 a=list(map(int,b.split()));e,c=a[:2];f={};g=[]
 for d in range(c):
  k,h,i=a[2+d*3:5+d*3];j=0
  if k==0:e+=i;j=e
  elif k==1:
   if h not in f:j=min(e,i);e-=j;f[h]=j
  elif k==2:j=f.pop(h,0);e+=j
  g.append(str(j))
 return(' '.join(g)or'EMPTY')+' | '+str(e)
