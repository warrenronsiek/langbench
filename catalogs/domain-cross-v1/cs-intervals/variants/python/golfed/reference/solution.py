def solve(n:str)->int:
 a=list(map(int,n.split()));l=a[0];b=[(a[o],a[o+1])for o in range(1,l*2+1,2)];o=l*2+1;c=[(a[m],a[m+1])for m in range(o+1,len(a),2)];d=b
 for f,g in c:
  e=[]
  for h,i in d:
   if g<=h or f>=i:e.append((h,i))
   else:
    if h<f:e.append((h,f))
    if g<i:e.append((g,i))
  d=e
 j=0;k=-101
 for h,i in sorted(d):j+=max(0,i-max(h,k));k=max(k,i)
 return j
