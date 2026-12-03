#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static long long m(long long a,long long b){return a>b?a:b;}static long long n(long long a,long long b){return a<b?a:b;}static long long h(long long a,long long b){return (2*a+b)/(2*b);}
char *solve(char *line){static char output[256];long long x[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))x[count++]=strtoll(token,NULL,10);long long v0=(m(0,(x[0]-x[1]))+x[2]);long long v1=h((v0*x[3]),10000);long long v2=h((v1*x[4]),10000);long long v3=((v0+v1)-v2);long long v4=m(0,((v0+v1)-x[5]));long long v5=m(0,((x[5]-v0)-v1));long long v6=v4;long long v7=((v6<=x[7])?0:((v6<=x[8])?1:2));long long v8=((v6<=x[6])?1:0);snprintf(output,sizeof(output),"%lld %lld %lld %lld %lld %lld",v3,v2,v4,v5,v7,v8);return output;}
