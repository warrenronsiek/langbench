#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long a[1024];static char p[8192];static int q(char*d){int w=0;char*c=strtok(d," ");while(c!=NULL){a[w++]=atoll(c);c=strtok(NULL," ");}p[0]=0;return w;}static void r(const char*b){if(p[0])strcat(p," ");strcat(p,b);}static void s(long long b){char o[64];snprintf(o,sizeof(o),"%lld",b);r(o);}char*solve(char*d){q(d);int i=a[0],e=a[2];long long j=a[1],f[16]={0},k[16]={0};int v[16]={0},l[16]={0};for(int g=0;g<e;g++){int u=a[3+g*4],t=a[5+g*4];long long now=a[4+g*4],b=a[6+g*4];for(int m=0;m<16;m++){if(v[m]&&k[m]<=now)v[m]=0;}if(u==0){if(i==0)continue;int w=0,n=-1;for(int m=0;m<16;m++){if(v[m]){w++;if(n<0||l[m]<l[n])n=m;}}if(!v[t]&&w==i)v[n]=0;v[t]=1;f[t]=b;k[t]=now+j;l[t]=g;}else if(v[t]){s(f[t]);l[t]=g;}else r("M");}if(!p[0])strcpy(p,"EMPTY");return p;}
