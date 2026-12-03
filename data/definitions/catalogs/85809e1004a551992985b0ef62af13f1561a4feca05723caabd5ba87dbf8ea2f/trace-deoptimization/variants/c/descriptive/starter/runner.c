#define _POSIX_C_SOURCE 200809L
#include "solution.h"
int main(void) {
    char *line=NULL;
    size_t capacity=0;
    while(getline(&line,&capacity,stdin)>=0) puts(solve_extension(line));
    free(line);
    return 0;
}
