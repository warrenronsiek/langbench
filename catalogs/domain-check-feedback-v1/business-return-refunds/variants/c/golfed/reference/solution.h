#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static long long m(long long a,long long b){return a>b?a:b;}static long long n(long long a,long long b){return a<b?a:b;}static long long h(long long a,long long b){return (2*a+b)/(2*b);}
char *solve(char *line){static char output[256];long long x[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))x[count++]=strtoll(token,NULL,10);long long v0=n(x[2],(x[0]-x[1]));long long v1=(x[1]+v0);long long v2=(((x[3]*v1)/x[0])-((x[3]*x[1])/x[0]));long long v3=(((x[4]*v1)/x[0])-((x[4]*x[1])/x[0]));long long v4=((x[6]!=0)?0:((v2*x[5])/10000));long long v5=(((x[6]!=0)&&(v0>0)&&(v1==x[0]))?x[7]:0);long long v6=(((v2+v3)-v4)+v5);snprintf(output,sizeof(output),"%lld %lld %lld %lld %lld %lld",v0,v2,v3,v4,v5,v6);return output;}
