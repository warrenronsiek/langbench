#include <stdlib.h>
#include <string.h>
long long solve(char*l){char*a[400];int length=0;for(char*token=strtok(l," ");token;token=strtok(NULL," "))a[length++]=token;long long b=0,e[100]={0};int f[100]={0},g[100]={0};int c=atoi(a[0]);for(int d=0;d<c;d++){int m=1+d*3;char*k=a[m],*n=a[m+1],*o=a[m+2];int j=0;for(int i=0;i<d;i++)if(!strcmp(a[2+i*3],n))j=1;if(j)continue;if(!strcmp(k,"A")){e[d]=atoll(o);f[d]=1;b+=e[d];}else{for(int i=0;i<d;i++){if(f[i]&&!g[i]&&!strcmp(a[2+i*3],o)){b-=e[i];g[i]=1;break;}}}}return b;}
