def solve(s):
 x=list(map(int,s.split()));k=(max(sum(x[6::4]),sum((x[i+1]*x[i+2]*x[i+3]+4)//5 for i in range(6,len(x),4)))+999)//1000;b=max(x[2],k*x[1]);f=(2*b*x[3]+10000)//20000;t=b+f+x[4];return " ".join(map(str,[k,b,f,t,max(0,t-x[5]),max(0,x[5]-t)]))
