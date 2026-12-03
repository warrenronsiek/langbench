#include <stdlib.h>
#include <string.h>
long long solve(char*k){char*a[310];int length=0;for(char*token=strtok(k," ");token;token=strtok(NULL," "))a[length++]=token;char*c=a[0],*d=a[1];int e=0,b=atoi(a[2]);for(int l=3;l<3+b*3;l+=3){char*f=a[l],*g=a[l+1],*i=a[l+2];int j=!strcmp(i,"*")||!strcmp(i,d);if((!strcmp(g,"*")||!strcmp(g,c))&&j){if(!strcmp(f,"deny"))return 0;e=1;}}return e;}
