#include <stdio.h>
#include <stdlib.h>
#include <string.h>
char *solve(char*s){static char o[256];long long x[128],k=0,a=0,d=0;int z=0;for(char*t=strtok(s," ");t;t=strtok(NULL," "))x[z++]=strtoll(t,0,10);for(int i=6;i<z;i+=4){long long v=(x[i+1]*x[i+2]*x[i+3]+4)/5;k+=((x[i]>v?x[i]:v)+999)/1000;}long long b=k*x[1];b=b>x[2]?b:x[2];long long f=(2*b*x[3]+10000)/20000,t=b+f+x[4];snprintf(o,sizeof(o),"%lld %lld %lld %lld %lld %lld",k,b,f,t,t>x[5]?t-x[5]:0,x[5]>t?x[5]-t:0);return o;}
