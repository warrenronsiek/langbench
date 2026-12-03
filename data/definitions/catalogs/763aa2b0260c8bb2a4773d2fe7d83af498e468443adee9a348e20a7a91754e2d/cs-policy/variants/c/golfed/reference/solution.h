#include <stdlib.h>
#include <string.h>
long long solve(char*l){char*a[310];int length=0;for(char*token=strtok(l," ");token;token=strtok(NULL," "))a[length++]=token;char*c=a[0],*d=a[1];int e=0,b=atoi(a[2]);for(int m=3;m<3+b*3;m+=3){char*f=a[m],*g=a[m+1],*i=a[m+2];int j=!strcmp(i,"*")||!strcmp(i,d);size_t k=strlen(i);if(k>=2&&!strcmp(i+k-2,"/*"))j=!strncmp(d,i,k-1);if((!strcmp(g,"*")||!strcmp(g,c))&&j){if(!strcmp(f,"deny"))return 0;e=1;}}return e;}
