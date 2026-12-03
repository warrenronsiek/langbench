#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static long long m(long long a,long long b){return a>b?a:b;}static long long n(long long a,long long b){return a<b?a:b;}static long long h(long long a,long long b){return (2*a+b)/(2*b);}
char *solve(char *line){static char output[256];long long x[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))x[count++]=strtoll(token,NULL,10);long long v0=(x[1]-x[0]);long long v1=n(x[1],x[4]);long long v2=m(x[0],x[2]);long long v3=m(0,(v1-v2));long long v4=m(0,(x[6]-x[7]));long long v5=h((x[5]*v3),v0);long long v6=h(((v4*x[8])*v3),v0);long long v7=h(((v5+v6)*x[9]),10000);long long v8=((v5+v6)+v7);long long v9=n(x[10],v8);long long v10=(v8-v9);long long v11=(x[10]-v9);snprintf(output,sizeof(output),"%lld %lld %lld %lld %lld %lld %lld",v3,v5,v6,v7,v9,v10,v11);return output;}
