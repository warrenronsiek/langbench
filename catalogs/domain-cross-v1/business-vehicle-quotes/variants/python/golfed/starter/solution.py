m=max;n=min;h=lambda a,b:(2*a+b)//(2*b)
def solve(s):
 x=list(map(int,s.split()));v0=(x[0]-x[1]);v1=m(0,(x[3]-x[4]));v2=(m(0,(x[3]-x[4])) if x[8] else 0);v3=m(0,(v0-v2));v4=h((v3*x[6]),10000);v5=(((((v0+v4)+x[7])-x[2])-v1)-x[5]);v6=m(0,v5);v7=m(0,(-v5));return " ".join(map(str,[(-v1),v3,v4,v6,v7]))
