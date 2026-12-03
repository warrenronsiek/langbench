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
    int key_count = tokens[0], layer_count = tokens[1], cursor = 2;
    long long values[8] = {0};
    int states[8] = {0};
    for (int layer_index = 0; layer_index < layer_count; layer_index++) {
        int entry_count = tokens[cursor++];
        for (int entry_index = 0; entry_index < entry_count; entry_index++) {
            int key = tokens[cursor], kind = tokens[cursor + 1];
            long long value = tokens[cursor + 2];
            cursor += 3;
            if (kind == 0) { states[key] = 1; values[key] = value; }
            else if (kind == 1) { states[key] = 2; }
            else if (kind == 2) { states[key] = 0; }
        }
    }
    for (int key = 0; key < key_count; key++) {
        if (states[key] == 0) append("M");
        else if (states[key] == 2) append("N");
        else append_number(values[key]);
    }
    return output;
}
