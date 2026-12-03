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
    int job_count = tokens[0], max_attempts = tokens[1], event_count = tokens[2];
    int states[8] = {0}, attempts[8] = {0};
    const char *names[] = {"pending", "running", "succeeded", "failed", "cancelled"};
    for (int event_index = 0; event_index < event_count; event_index++) {
        int kind = tokens[3 + event_index * 2], job = tokens[4 + event_index * 2];
        if (kind == 0 && states[job] == 0) { states[job] = 1; attempts[job]++; }
        else if (kind == 1 && states[job] == 1) states[job] = 2;
        else if (kind == 2 && states[job] == 1) states[job] = attempts[job] < max_attempts ? 0 : 3;
        else if (kind == 3 && (states[job] == 0 || states[job] == 1)) states[job] = 4;
    }
    for (int job = 0; job < job_count; job++) {
        char text[64]; snprintf(text, sizeof(text), "%s:%d", names[states[job]], attempts[job]); append(text);
    }
    return output;
}
