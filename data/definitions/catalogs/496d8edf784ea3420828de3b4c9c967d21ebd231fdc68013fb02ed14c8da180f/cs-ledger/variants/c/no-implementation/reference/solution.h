#include <stdlib.h>
#include <string.h>
long long solve(char *line) {
    char *tokens[400]; int length = 0;
    for (char *token = strtok(line, " "); token; token = strtok(NULL, " ")) tokens[length++] = token;
    long long balance = 0, amounts[100] = {0};
    int accepted[100] = {0}, reversed[100] = {0};
    int count = atoi(tokens[0]);
    for (int index = 0; index < count; index++) {
        int offset = 1 + index * 3;
        char *kind = tokens[offset], *event_id = tokens[offset + 1], *value = tokens[offset + 2];
        int duplicate = 0;
        for (int prior = 0; prior < index; prior++) if (!strcmp(tokens[2 + prior * 3], event_id)) duplicate = 1;
        if (duplicate) continue;
        if (!strcmp(kind, "A")) {
            amounts[index] = atoll(value); accepted[index] = 1; balance += amounts[index];
        } else {
            for (int prior = 0; prior < index; prior++) {
                if (accepted[prior] && !reversed[prior] && !strcmp(tokens[2 + prior * 3], value)) {
                    balance -= amounts[prior]; reversed[prior] = 1; break;
                }
            }
        }
    }
    return balance;
}
