#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long a[1024];static char p[8192];static int q(char*e){int v=0;char*c=strtok(e," ");while(c!=NULL){a[v++]=atoll(c);c=strtok(NULL," ");}p[0]=0;return v;}static void r(const char*b){if(p[0])strcat(p," ");strcat(p,b);}static void t(long long b){char o[64];snprintf(o,sizeof(o),"%lld",b);r(o);}char*solve(char*e){q(e);int f=a[0],g=a[1],i=a[2];int j[8]={0},k[8]={0};const char*n[]={"pending","running","succeeded","failed","cancelled"};for(int l=0;l<i;l++){int u=a[3+l*2],m=a[4+l*2];if(u==0&&j[m]==0){j[m]=1;k[m]++;}else if(u==1&&j[m]==1)j[m]=2;else if(u==2&&j[m]==1)j[m]=k[m]<g?0:3;else if(u==3&&(j[m]==0||j[m]==1))j[m]=4;}for(int m=0;m<f;m++){char o[64];snprintf(o,sizeof(o),"%s:%d",n[j[m]],k[m]);r(o);}return p;}
