def solve(b):
 a=list(map(int,b.split()));c,d,e=a[:3];f=['pending']*c;g=[0]*c
 for h in range(e):
  j,i=a[3+h*2:5+h*2]
  if j==0 and f[i]=='pending':f[i]='running';g[i]+=1
  elif j==1 and f[i]=='running':f[i]='succeeded'
  elif j==2 and f[i]=='running':f[i]='pending'if g[i]<d else'failed'
  elif j==3 and f[i]in('pending','running'):f[i]='cancelled'
 return' '.join((f[i]+':'+str(g[i])for i in range(c)))
