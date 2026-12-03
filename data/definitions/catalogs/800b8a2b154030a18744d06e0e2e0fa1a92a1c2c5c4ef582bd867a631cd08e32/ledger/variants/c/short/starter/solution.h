#include <stdlib.h>
#include <string.h>
long long solve(char *v46) {
    char *v0[400]; int length = 0;
    for (char *token = strtok(v46, " "); token; token = strtok(NULL, " ")) v0[length++] = token;
    long long v1 = 0;
    int v21 = atoi(v0[0]);
    for (int v6 = 1; v6 < 1 + v21 * 3; v6 += 3) {
        if (!strcmp(v0[v6], "A")) v1 += atoll(v0[v6 + 2]);
    }
    return v1;
}
