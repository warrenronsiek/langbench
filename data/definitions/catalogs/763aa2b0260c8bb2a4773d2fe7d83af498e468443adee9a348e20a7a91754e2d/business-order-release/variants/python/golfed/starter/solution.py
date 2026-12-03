m=max;n=min;h=lambda a,b:(2*a+b)//(2*b)
def solve(s):
 x=list(map(int,s.split()));v0=m(0,((((x[0]-x[1])-x[2])-x[3])-x[4]));v1=m(0,(x[5]-v0));v2=m(0,(((x[6]+x[7])+x[8])-x[9]));v3=(1 if ((v2==0) or ((x[12]==0) and (v2<=v1))) else 0);v4=(1 if ((x[10]==0) and (x[11]==0) and v3) else 0);v5=m(0,(v2-v1));return " ".join(map(str,[v0,v1,v2,v4,v5]))
