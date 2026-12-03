m=max;n=min;h=lambda a,b:(2*a+b)//(2*b)
def solve(s):
 x=list(map(int,s.split()));v0=(x[1]-x[0]);v1=n(x[1],x[3]);v2=m(x[0],x[2]);v3=m(0,(v1-v2));v4=m(0,(x[6]-x[7]));v5=h((x[5]*v3),v0);v6=h(((v4*x[8])*v3),v0);v7=h(((v5+v6)*x[9]),10000);v8=((v5+v6)+v7);v9=n(x[10],v8);v10=(v8-v9);v11=(x[10]-v9);return " ".join(map(str,[v3,v5,v6,v7,v9,v10,v11]))
