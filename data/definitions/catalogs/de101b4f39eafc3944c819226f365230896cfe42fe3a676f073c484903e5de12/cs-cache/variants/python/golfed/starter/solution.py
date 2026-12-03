def solve(c):
 a=list(map(int,c.split()));h,i,d=a[:3];e,j=({},{});f=[]
 for g in range(d):
  m,now,l,b=a[3+g*4:7+g*4]
  if m==0:
   if h==0:continue
   if l not in e and len(e)==h:k=min(j,key=j.get);del e[k];del j[k]
   e[l]=b;j[l]=g
  elif l in e:f.append(str(e[l]));j[l]=g
  else:f.append('M')
 return' '.join(f)or'EMPTY'
