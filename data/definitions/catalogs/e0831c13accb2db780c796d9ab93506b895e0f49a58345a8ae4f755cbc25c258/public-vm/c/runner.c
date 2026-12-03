#define _POSIX_C_SOURCE 200809L
#include "vm.h"
int main(void){char *line=NULL;size_t capacity=0;while(getline(&line,&capacity,stdin)>=0){line[strcspn(line,"\n")]=0;printf("%s\n",vm_run_ir(line));}free(line);return 0;}
