m=max;n=min;h=lambda a,b:(2*a+b)//(2*b)
def solve(s):
 x=list(map(int,s.split()));v0=m(0,(x[0]-x[2]));v1=m(0,(x[4]-x[6]));v2=(v1+x[5]);v3=v1;v4=n(((v3*x[8])//10000),m(0,(v2-x[9])));v5=n((n(x[3],v0)//x[7]),v4);v6=(v5*x[7]);v7=(v2-v5);v8=(v0-v6);return " ".join(map(str,[v6,v5,v7,v8,x[1]]))
