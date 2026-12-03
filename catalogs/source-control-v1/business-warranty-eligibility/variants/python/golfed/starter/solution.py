m=max;n=min;h=lambda a,b:(2*a+b)//(2*b)
def solve(s):
 x=list(map(int,s.split()));v0=(x[1] if (x[1]>0) else x[0]);v1=(x[6] if (x[1]>0) else x[5]);v2=((v0+x[3])+x[4]);v3=((v1+x[8])+x[9]);v4=(1 if ((x[1]==0) or (x[10]==1)) else 0);v5=(1 if ((x[2]>=x[0]) and (x[2]<=v2) and (x[7]>=x[5]) and (x[7]<=v3) and v4) else 0);v6=m(0,(v2-x[2]));v7=m(0,(v3-x[7]));v8=(m(0,(x[11]-x[12])) if v5 else 0);return " ".join(map(str,[v5,v6,v7,v8]))
