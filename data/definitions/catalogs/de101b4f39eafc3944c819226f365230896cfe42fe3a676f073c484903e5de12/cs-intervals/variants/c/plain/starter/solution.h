#include <stdlib.h>
#include <string.h>
typedef struct { int start, end; } Interval;
static int compare(const void *left, const void *right) {
    const Interval *first = left, *second = right;
    return first->start - second->start;
}
long long solve(char *line) {
    int tokens[130], length = 0;
    for (char *token = strtok(line, " "); token; token = strtok(NULL, " ")) tokens[length++] = atoi(token);
    int count = tokens[0], size = count;
    Interval remaining[1000], pieces[1000];
    for (int index = 0; index < count; index++) remaining[index] = (Interval){tokens[1 + index * 2], tokens[2 + index * 2]};
    qsort(remaining, size, sizeof(Interval), compare);
    int total = 0, boundary = -101;
    for (int index = 0; index < size; index++) {
        int start = remaining[index].start, end = remaining[index].end;
        int begin = start > boundary ? start : boundary;
        if (end > begin) total += end - begin;
        if (end > boundary) boundary = end;
    }
    return total;
}
