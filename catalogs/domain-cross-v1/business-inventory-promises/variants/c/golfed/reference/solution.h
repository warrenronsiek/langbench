#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static long long m(long long a,long long b){return a>b?a:b;}static long long n(long long a,long long b){return a<b?a:b;}static long long h(long long a,long long b){return (2*a+b)/(2*b);}
char *solve(char *line){static char output[256];long long x[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))x[count++]=strtoll(token,NULL,10);long long v0=((x[7]<=x[8])?x[3]:0);long long v1=((x[0]-x[1])-x[2]);long long v2=m(0,(v1+v0));long long v3=((x[6]!=0)?n(x[5],v2):((x[5]<=v2)?x[5]:0));long long v4=(x[5]-v3);long long v5=(v2-v3);snprintf(output,sizeof(output),"%lld %lld %lld %lld",v2,v3,v4,v5);return output;}
