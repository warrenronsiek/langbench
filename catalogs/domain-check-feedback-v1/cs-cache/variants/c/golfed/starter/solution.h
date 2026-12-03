#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long a[1024];static char n[8192];static int o(char*d){int u=0;char*c=strtok(d," ");while(c!=NULL){a[u++]=atoll(c);c=strtok(NULL," ");}n[0]=0;return u;}static void p(const char*b){if(n[0])strcat(n," ");strcat(n,b);}static void q(long long b){char m[64];snprintf(m,sizeof(m),"%lld",b);p(m);}char*solve(char*d){o(d);int i=a[0],e=a[2];long long f[16]={0};int t[16]={0},j[16]={0};for(int g=0;g<e;g++){int s=a[3+g*4],r=a[5+g*4];long long now=a[4+g*4],b=a[6+g*4];if(s==0){if(i==0)continue;int u=0,l=-1;for(int k=0;k<16;k++){if(t[k]){u++;if(l<0||j[k]<j[l])l=k;}}if(!t[r]&&u==i)t[l]=0;t[r]=1;f[r]=b;j[r]=g;}else if(t[r]){q(f[r]);j[r]=g;}else p("M");}if(!n[0])strcpy(n,"EMPTY");return n;}
