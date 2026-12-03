m=max;n=min;h=lambda a,b:(2*a+b)//(2*b)
def solve(s):
 x=list(map(int,s.split()));v0=(x[3] if (x[7]<=x[8]) else 0);v1=((x[0]-x[1])-x[2]);v2=m(0,(v1+v0));v3=(n(x[5],v2) if x[6] else (x[5] if (x[5]<=v2) else 0));v4=(x[5]-v3);v5=(v2-v3);return " ".join(map(str,[v2,v3,v4,v5]))
