#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static long long m(long long a,long long b){return a>b?a:b;}static long long n(long long a,long long b){return a<b?a:b;}static long long h(long long a,long long b){return (2*a+b)/(2*b);}
char *solve(char *line){static char output[256];long long x[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))x[count++]=strtoll(token,NULL,10);long long v0=(x[0]-x[1]);long long v1=m(0,(x[3]-x[4]));long long v2=((x[8]!=0)?m(0,(x[3]-x[4])):0);long long v3=m(0,(v0-v2));long long v4=h((v3*x[6]),10000);long long v5=(((((v0+v4)+x[7])-x[2])-v1)-x[5]);long long v6=m(0,v5);long long v7=m(0,(-v5));snprintf(output,sizeof(output),"%lld %lld %lld %lld %lld",(-v1),v3,v4,v6,v7);return output;}
