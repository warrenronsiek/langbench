#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long a[1024];static char n[8192];static int o(char*d){int t=0;char*c=strtok(d," ");while(c!=NULL){a[t++]=atoll(c);c=strtok(NULL," ");}n[0]=0;return t;}static void p(const char*b){if(n[0])strcat(n," ");strcat(n,b);}static void q(long long b){char m[64];snprintf(m,sizeof(m),"%lld",b);p(m);}static char*e;static int f;static long long k(void);static long long l(void){if(e[f]=='('){f++;long long b=k();f++;return b;}long long b=0;while(isdigit((unsigned char)e[f]))b=b*10+e[f++]-'0';return b;}static long long i(void){long long b=l();if(e[f]=='^'){f++;long long g=i();long long s=1;for(long long r=0;r<g;r++)s*=b;b=s;}return b;}static long long j(void){long long b=i();while(e[f]=='*'){f++;b*=i();}return b;}static long long k(void){long long b=j();while(e[f]=='+'){f++;b+=j();}return b;}char*solve(char*d){e=d;f=0;n[0]=0;q(k());return n;}
