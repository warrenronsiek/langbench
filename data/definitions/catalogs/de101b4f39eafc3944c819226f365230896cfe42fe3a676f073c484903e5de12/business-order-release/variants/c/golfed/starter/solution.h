#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static long long m(long long a,long long b){return a>b?a:b;}static long long n(long long a,long long b){return a<b?a:b;}static long long h(long long a,long long b){return (2*a+b)/(2*b);}
char *solve(char *line){static char output[256];long long x[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))x[count++]=strtoll(token,NULL,10);long long v0=m(0,((((x[0]-x[1])-x[2])-x[3])-x[4]));long long v1=m(0,(x[5]-v0));long long v2=m(0,(((x[6]+x[7])+x[8])-x[9]));long long v3=(((v2==0)||((x[12]==0)&&(v2<=v1)))?1:0);long long v4=(((x[10]==0)&&(x[11]==0)&&(v3!=0))?1:0);long long v5=m(0,(v2-v1));snprintf(output,sizeof(output),"%lld %lld %lld %lld %lld",v0,v1,v2,v4,v5);return output;}
