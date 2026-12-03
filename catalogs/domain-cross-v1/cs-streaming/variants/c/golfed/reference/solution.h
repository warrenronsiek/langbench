#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long a[1024];static char p[8192];static int q(char*d){int x=0;char*c=strtok(d," ");while(c!=NULL){a[x++]=atoll(c);c=strtok(NULL," ");}p[0]=0;return x;}static void r(const char*b){if(p[0])strcat(p," ");strcat(p,b);}static void s(long long b){char o[64];snprintf(o,sizeof(o),"%lld",b);r(o);}char*solve(char*d){q(d);long long e=a[0],f=a[1],i=-1;int g=a[2],w=0;long long t[100],v[100];for(int j=0;j<g;j++){int u=a[3+j*3];long long k=a[4+j*3],l=a[5+j*3];if(u==0){if(k>i)i=k;if(k>=i-f){t[w]=k;v[w++]=l;}}else{long long m=0;for(int n=0;n<w;n++){if(k-e<t[n]&&t[n]<=k){m+=v[n];}}s(m);}}if(!p[0])strcpy(p,"EMPTY");return p;}
