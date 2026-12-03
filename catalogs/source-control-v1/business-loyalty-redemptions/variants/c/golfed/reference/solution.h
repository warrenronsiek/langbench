#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static long long m(long long a,long long b){return a>b?a:b;}static long long n(long long a,long long b){return a<b?a:b;}static long long h(long long a,long long b){return (2*a+b)/(2*b);}
char *solve(char *line){static char output[256];long long x[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))x[count++]=strtoll(token,NULL,10);long long v0=m(0,(x[0]-x[2]));long long v1=m(0,(x[4]-x[6]));long long v2=(v1+x[5]);long long v3=v1;long long v4=n(((v3*x[8])/10000),m(0,(v2-x[9])));long long v5=n((n(x[3],v0)/x[7]),v4);long long v6=(v5*x[7]);long long v7=(v2-v5);long long v8=(v0-v6);snprintf(output,sizeof(output),"%lld %lld %lld %lld %lld",v6,v5,v7,v8,x[1]);return output;}
