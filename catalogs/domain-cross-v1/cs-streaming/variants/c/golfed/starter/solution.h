#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long a[1024];static char m[8192];static int n(char*d){int t=0;char*c=strtok(d," ");while(c!=NULL){a[t++]=atoll(c);c=strtok(NULL," ");}m[0]=0;return t;}static void o(const char*b){if(m[0])strcat(m," ");strcat(m,b);}static void p(long long b){char l[64];snprintf(l,sizeof(l),"%lld",b);o(l);}char*solve(char*d){n(d);int e=a[2],s=0;long long r[100];for(int f=0;f<e;f++){int q=a[3+f*3];long long g=a[4+f*3],i=a[5+f*3];if(q==0){r[s++]=i;}else{long long j=0;for(int k=0;k<s;k++){j+=r[k];}p(j);}}if(!m[0])strcpy(m,"EMPTY");return m;}
