#include <stdlib.h>
#include <string.h>
long long solve(char*d){char*a[400];int length=0;for(char*token=strtok(d," ");token;token=strtok(NULL," "))a[length++]=token;long long b=0;int c=atoi(a[0]);for(int e=1;e<1+c*3;e+=3){if(!strcmp(a[e],"A"))b+=atoll(a[e+2]);}return b;}
