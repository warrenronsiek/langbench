def solve(c):
 a=list(map(int,c.split()));h,i,d=a[:3];e,j,k=({},{},{});f=[]
 for g in range(d):
  o,now,n,b=a[3+g*4:7+g*4]
  for l in list(e):
   if j[l]<=now:del e[l];del j[l];del k[l]
  if o==0:
   if h==0:continue
   if n not in e and len(e)==h:m=min(k,key=k.get);del e[m];del j[m];del k[m]
   e[n]=b;j[n]=now+i;k[n]=g
  elif n in e:f.append(str(e[n]));k[n]=g
  else:f.append('M')
 return' '.join(f)or'EMPTY'
