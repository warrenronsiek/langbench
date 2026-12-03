def solve(i:str)->int:
 a=list(map(int,i.split()));h=a[0];b=[(a[j],a[j+1])for j in range(1,h*2+1,2)];j=h*2+1;c=b;f=0;g=-101
 for d,e in sorted(c):f+=max(0,e-max(d,g));g=max(g,e)
 return f
