#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long a[1024];static char n[8192];static int o(char*d){int t=0;char*c=strtok(d," ");while(c!=NULL){a[t++]=atoll(c);c=strtok(NULL," ");}n[0]=0;return t;}static void p(const char*b){if(n[0])strcat(n," ");strcat(n,b);}static void q(long long b){char m[64];snprintf(m,sizeof(m),"%lld",b);p(m);}char*solve(char*d){o(d);long long g=a[0];int e=a[1],s[16]={0};long long i[16]={0};for(int f=0;f<e;f++){int r=a[2+f*3],j=a[3+f*3];long long k=a[4+f*3],l=0;if(r==0){g+=k;l=g;}else if(r==1){if(!s[j]){l=g<k?g:k;g-=l;i[j]=l;s[j]=1;}}else if(r==2){if(s[j]){l=i[j];g+=l;s[j]=0;}}q(l);}if(!n[0])strcpy(n,"EMPTY");strcat(n," |");q(g);return n;}
