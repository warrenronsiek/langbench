#include <stdlib.h>
#include <string.h>
typedef struct{int d,e;}Interval;static int compare(const void*m,const void*n){const Interval*o=m,*p=n;return o->d-p->d;}long long solve(char*q){int a[130],length=0;for(char*token=strtok(q," ");token;token=strtok(NULL," "))a[length++]=atoi(token);int i=a[0],k=i;Interval b[1000],c[1000];for(int j=0;j<i;j++)b[j]=(Interval){a[1+j*2],a[2+j*2]};qsort(b,k,sizeof(Interval),compare);int f=0,g=-101;for(int j=0;j<k;j++){int d=b[j].d,e=b[j].e;int l=d>g?d:g;if(e>l)f+=e-l;if(e>g)g=e;}return f;}
