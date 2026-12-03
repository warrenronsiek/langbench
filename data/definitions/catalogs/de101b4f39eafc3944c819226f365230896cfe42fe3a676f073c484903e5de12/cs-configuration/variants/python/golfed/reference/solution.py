def solve(d):
 a=list(map(int,d.split()));b,e=a[:2];f=['M']*b;g=2
 for h in range(e):
  i=a[g];g+=1
  for j in range(i):
   k,l,c=a[g:g+3];g+=3
   if l==0:f[k]=str(c)
   elif l==1:f[k]='N'
   elif l==2:f[k]='M'
 return' '.join(f)
