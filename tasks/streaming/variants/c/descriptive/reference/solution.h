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
    long long width = tokens[0], lateness = tokens[1], watermark = -1;
    int operation_count = tokens[2], admitted_count = 0;
    long long event_times[100], event_amounts[100];
    for (int operation_index = 0; operation_index < operation_count; operation_index++) {
        int kind = tokens[3 + operation_index * 3];
        long long timestamp = tokens[4 + operation_index * 3], amount = tokens[5 + operation_index * 3];
        if (kind == 0) {
            if (timestamp > watermark) watermark = timestamp;
            if (timestamp >= watermark - lateness) {
                event_times[admitted_count] = timestamp;
                event_amounts[admitted_count++] = amount;
            }
        } else {
            long long total = 0;
            for (int event_index = 0; event_index < admitted_count; event_index++) {
                if (timestamp - width < event_times[event_index] && event_times[event_index] <= timestamp) {
                    total += event_amounts[event_index];
                }
            }
            append_number(total);
        }
    }
    if (!output[0]) strcpy(output, "EMPTY");
    return output;
}
