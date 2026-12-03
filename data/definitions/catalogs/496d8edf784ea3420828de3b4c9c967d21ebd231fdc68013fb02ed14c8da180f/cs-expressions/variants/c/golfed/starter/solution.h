#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long a[1024];static char l[8192];static int m(char*d){int p=0;char*c=strtok(d," ");while(c!=NULL){a[p++]=atoll(c);c=strtok(NULL," ");}l[0]=0;return p;}static void n(const char*b){if(l[0])strcat(l," ");strcat(l,b);}static void o(long long b){char k[64];snprintf(k,sizeof(k),"%lld",b);n(k);}static char*e;static int f;static long long i(void);static long long j(void){if(e[f]=='('){f++;long long b=i();f++;return b;}long long b=0;while(isdigit((unsigned char)e[f]))b=b*10+e[f++]-'0';return b;}static long long g(void){long long b=j();while(e[f]=='*'){f++;b*=j();}return b;}static long long i(void){long long b=g();while(e[f]=='+'){f++;b+=g();}return b;}char*solve(char*d){e=d;f=0;l[0]=0;long long b=i();if(e[f]==0)o(b);else strcpy(l,"ERROR");return l;}
