def solve(b):
 a=list(map(int,b.split()));c,d,e=a[:3];f=-1;g=[];h=[]
 for i in range(e):
  o,j,k=a[3+i*3:6+i*3]
  if o==0:
   f=max(f,j)
   if j>=f-d:g.append((j,k))
  else:
   l=0
   for m,n in g:
    if j-c<m<=j:l+=n
   h.append(str(l))
 return' '.join(h)or'EMPTY'
