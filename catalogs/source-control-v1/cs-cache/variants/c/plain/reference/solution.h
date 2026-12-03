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
    int capacity = tokens[0], operation_count = tokens[2];
    long long ttl = tokens[1], values[16] = {0}, expiries[16] = {0};
    int active[16] = {0}, accessed[16] = {0};
    for (int operation_index = 0; operation_index < operation_count; operation_index++) {
        int kind = tokens[3 + operation_index * 4], key = tokens[5 + operation_index * 4];
        long long now = tokens[4 + operation_index * 4], value = tokens[6 + operation_index * 4];
        for (int stored_key = 0; stored_key < 16; stored_key++) {
            if (active[stored_key] && expiries[stored_key] <= now) active[stored_key] = 0;
        }
        if (kind == 0) {
            if (capacity == 0) continue;
            int count = 0, oldest = -1;
            for (int stored_key = 0; stored_key < 16; stored_key++) {
                if (active[stored_key]) {
                    count++;
                    if (oldest < 0 || accessed[stored_key] < accessed[oldest]) oldest = stored_key;
                }
            }
            if (!active[key] && count == capacity) active[oldest] = 0;
            active[key] = 1; values[key] = value; expiries[key] = now + ttl; accessed[key] = operation_index;
        } else if (active[key]) {
            append_number(values[key]); accessed[key] = operation_index;
        } else append("M");
    }
    if (!output[0]) strcpy(output, "EMPTY");
    return output;
}
