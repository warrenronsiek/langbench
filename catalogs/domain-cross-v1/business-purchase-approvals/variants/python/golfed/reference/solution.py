m=max;n=min;h=lambda a,b:(2*a+b)//(2*b)
def solve(s):
 x=list(map(int,s.split()));v0=(m(0,(x[0]-x[1]))+x[2]);v1=h((v0*x[3]),10000);v2=h((v1*x[4]),10000);v3=((v0+v1)-v2);v4=m(0,((v0+v1)-x[5]));v5=m(0,((x[5]-v0)-v1));v6=v3;v7=(0 if (v6<=x[7]) else (1 if (v6<=x[8]) else 2));v8=(1 if (v6<=x[6]) else 0);return " ".join(map(str,[v3,v2,v4,v5,v7,v8]))
