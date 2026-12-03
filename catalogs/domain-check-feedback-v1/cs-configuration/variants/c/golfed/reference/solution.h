#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long a[1024];static char o[8192];static int p(char*e){int u=0;char*d=strtok(e," ");while(d!=NULL){a[u++]=atoll(d);d=strtok(NULL," ");}o[0]=0;return u;}static void q(const char*c){if(o[0])strcat(o," ");strcat(o,c);}static void r(long long c){char n[64];snprintf(n,sizeof(n),"%lld",c);q(n);}char*solve(char*e){p(e);int b=a[0],f=a[1],i=2;long long g[8]={0};int l[8]={0};for(int j=0;j<f;j++){int k=a[i++];for(int m=0;m<k;m++){int s=a[i],t=a[i+1];long long c=a[i+2];i+=3;if(t==0){l[s]=1;g[s]=c;}else if(t==1){l[s]=2;}else if(t==2){l[s]=0;}}}for(int s=0;s<b;s++){if(l[s]==0)q("M");else if(l[s]==2)q("N");else r(g[s]);}return o;}
