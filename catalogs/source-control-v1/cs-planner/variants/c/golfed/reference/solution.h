#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long a[1024];static char s[8192];static int t(char*d){int w=0;char*c=strtok(d," ");while(c!=NULL){a[w++]=atoll(c);c=strtok(NULL," ");}s[0]=0;return w;}static void u(const char*b){if(s[0])strcat(s," ");strcat(s,b);}static void v(long long b){char r[64];snprintf(r,sizeof(r),"%lld",b);u(r);}char*solve(char*d){t(d);int e=a[0],f=a[1];int g[8][8]={{0}},l[8]={0};for(int i=0;i<f;i++){int j=a[2+i*2],k=a[3+i*2];g[j][k]=1;}for(int m=0;m<e;m++){int q=-1;for(int n=0;n<e;n++){if(l[n])continue;int o=1;for(int p=0;p<e;p++){if(g[p][n]&&!l[p])o=0;}if(o){q=n;break;}}if(q<0){strcpy(s,"CYCLE");return s;}l[q]=1;v(q);}if(!s[0])strcpy(s,"EMPTY");return s;}
