m=max;n=min;h=lambda a,b:(2*a+b)//(2*b)
def solve(s):
 x=list(map(int,s.split()));v0=(x[1]-x[0]);v1=(x[2]-x[0]);v2=m(v1,n(x[4],v0));v3=h(((v2*x[3])*(10000-x[5])),10000);v4=h((v3*x[6]),10000);v5=((v3+v4)+x[7]);v6=m(0,(v5-x[8]));v7=m(0,(x[8]-v5));return " ".join(map(str,[v0,v2,v3,v4,v5,v6,v7]))
