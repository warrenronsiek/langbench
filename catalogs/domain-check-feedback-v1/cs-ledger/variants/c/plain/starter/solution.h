#include <stdlib.h>
#include <string.h>
long long solve(char *line) {
    char *tokens[400]; int length = 0;
    for (char *token = strtok(line, " "); token; token = strtok(NULL, " ")) tokens[length++] = token;
    long long balance = 0;
    int count = atoi(tokens[0]);
    for (int offset = 1; offset < 1 + count * 3; offset += 3) {
        if (!strcmp(tokens[offset], "A")) balance += atoll(tokens[offset + 2]);
    }
    return balance;
}
