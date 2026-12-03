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
    int node_count = tokens[0], edge_count = tokens[1];
    int edges[8][8] = {{0}}, completed[8] = {0};
    for (int edge_index = 0; edge_index < edge_count; edge_index++) {
        int before = tokens[2 + edge_index * 2], after = tokens[3 + edge_index * 2];
        edges[before][after] = 1;
    }
    for (int step = 0; step < node_count; step++) {
        int selected = -1;
        for (int candidate = 0; candidate < node_count; candidate++) {
            if (completed[candidate]) continue;
            int available = 1;
            for (int predecessor = 0; predecessor < node_count; predecessor++) {
                if (edges[predecessor][candidate] && !completed[predecessor]) available = 0;
            }
            if (available) { selected = candidate; break; }
        }
        if (selected < 0) { strcpy(output, "CYCLE"); return output; }
        completed[selected] = 1;
        append_number(selected);
    }
    if (!output[0]) strcpy(output, "EMPTY");
    return output;
}
