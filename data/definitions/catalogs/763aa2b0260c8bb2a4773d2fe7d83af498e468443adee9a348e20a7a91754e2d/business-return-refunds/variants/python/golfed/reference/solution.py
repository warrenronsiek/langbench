m=max;n=min;h=lambda a,b:(2*a+b)//(2*b)
def solve(s):
 x=list(map(int,s.split()));v0=n(x[2],(x[0]-x[1]));v1=(x[1]+v0);v2=(((x[3]*v1)//x[0])-((x[3]*x[1])//x[0]));v3=(((x[4]*v1)//x[0])-((x[4]*x[1])//x[0]));v4=(0 if x[6] else ((v2*x[5])//10000));v5=(x[7] if (x[6] and (v0>0) and (v1==x[0])) else 0);v6=(((v2+v3)-v4)+v5);return " ".join(map(str,[v0,v2,v3,v4,v5,v6]))
