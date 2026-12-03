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
    for (int offset = count * 2 + 2; offset < length; offset += 2) {
        int lower = tokens[offset], upper = tokens[offset + 1], next_size = 0;
        for (int index = 0; index < size; index++) {
            int start = remaining[index].start, end = remaining[index].end;
            if (upper <= start || lower >= end) pieces[next_size++] = remaining[index];
            else {
                if (start < lower) pieces[next_size++] = (Interval){start, lower};
                if (upper < end) pieces[next_size++] = (Interval){upper, end};
            }
        }
        size = next_size;
        memcpy(remaining, pieces, size * sizeof(Interval));
    }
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
