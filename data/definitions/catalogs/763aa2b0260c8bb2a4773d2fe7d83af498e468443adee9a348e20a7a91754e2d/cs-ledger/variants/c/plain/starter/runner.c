#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include "solution.h"
int main(void) { char *line = NULL; size_t capacity = 0; while (getline(&line, &capacity, stdin) >= 0) { line[strcspn(line, "\n")] = 0; printf("%lld\n", solve(line)); } free(line); return 0; }
