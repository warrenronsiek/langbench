#define _POSIX_C_SOURCE 200809L
#include "solution.h"
int main(void){char *line=NULL;size_t size=0;while(getline(&line,&size,stdin)>=0)puts(compile_program(line));free(line);return 0;}
