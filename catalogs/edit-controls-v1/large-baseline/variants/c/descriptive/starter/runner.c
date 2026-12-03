#define _POSIX_C_SOURCE 200809L
#include "solution.h"
int main(void){char *line=NULL;size_t size=0;while(getline(&line,&size,stdin)>=0){char *rest=strchr(line,' ')+1;rest[strcspn(rest,"\r\n")]=0;if(line[0]=='9')printf("%lld\n",transport_control(strtoll(rest,NULL,10)));else if(line[0]=='0')puts(solve(rest));else{char *ir=compile_program(rest);puts(strcmp(ir,"UNSUPPORTED")==0?ir:vm_run_ir(ir));}}free(line);return 0;}
