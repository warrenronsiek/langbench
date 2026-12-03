#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static long long m(long long a,long long b){return a>b?a:b;}static long long n(long long a,long long b){return a<b?a:b;}static long long h(long long a,long long b){return (2*a+b)/(2*b);}
char *solve(char *line){static char output[256];long long x[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))x[count++]=strtoll(token,NULL,10);long long v0=((x[1]>0)?x[1]:x[0]);long long v1=((x[1]>0)?x[6]:x[5]);long long v2=((v0+x[3])+x[4]);long long v3=((v1+x[8])+x[9]);long long v4=(((x[1]==0)||(x[10]==1))?1:0);long long v5=(((x[2]>=x[0])&&(x[2]<=v2)&&(x[7]>=x[5])&&(x[7]<=v3)&&(v4!=0))?1:0);long long v6=m(0,(v2-x[2]));long long v7=m(0,(v3-x[7]));long long v8=((v5!=0)?m(0,(x[11]-x[12])):0);snprintf(output,sizeof(output),"%lld %lld %lld %lld",v5,v6,v7,v8);return output;}
