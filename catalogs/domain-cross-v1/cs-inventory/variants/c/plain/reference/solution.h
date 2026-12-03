#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long tokens[1024];
static char output[8192];
static int parse(char *line) {
    int count = 0;
    char *part = strtok(line, " ");
    while (part != NULL) { tokens[count++] = atoll(part); part = strtok(NULL, " "); }
    output[0] = 0;
    return count;
}
static void append(const char *value) {
    if (output[0]) strcat(output, " ");
    strcat(output, value);
}
static void append_number(long long value) {
    char text[64]; snprintf(text, sizeof(text), "%lld", value); append(text);
}
char *solve(char *line) {
    parse(line);
    long long stock = tokens[0];
    int operation_count = tokens[1], active[16] = {0};
    long long reservations[16] = {0};
    for (int operation_index = 0; operation_index < operation_count; operation_index++) {
        int kind = tokens[2 + operation_index * 3], identity = tokens[3 + operation_index * 3];
        long long quantity = tokens[4 + operation_index * 3], receipt = 0;
        if (kind == 0) { stock += quantity; receipt = stock; }
        else if (kind == 1) {
            if (!active[identity]) {
                receipt = stock < quantity ? stock : quantity;
                stock -= receipt;
                reservations[identity] = receipt;
                active[identity] = 1;
            }
        } else if (kind == 2) {
            if (active[identity]) {
                receipt = reservations[identity]; stock += receipt; active[identity] = 0;
            }
        }
        append_number(receipt);
    }
    if (!output[0]) strcpy(output, "EMPTY");
    strcat(output, " |");
    append_number(stock);
    return output;
}
