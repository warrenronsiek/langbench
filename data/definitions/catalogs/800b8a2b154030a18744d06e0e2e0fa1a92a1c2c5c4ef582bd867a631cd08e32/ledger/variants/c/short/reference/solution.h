#include <stdlib.h>
#include <string.h>
long long solve(char *v46) {
    char *v0[400]; int length = 0;
    for (char *token = strtok(v46, " "); token; token = strtok(NULL, " ")) v0[length++] = token;
    long long v1 = 0, v32[100] = {0};
    int v33[100] = {0}, v34[100] = {0};
    int v21 = atoi(v0[0]);
    for (int v22 = 0; v22 < v21; v22++) {
        int v6 = 1 + v22 * 3;
        char *v37 = v0[v6], *v7 = v0[v6 + 1], *v9 = v0[v6 + 2];
        int v36 = 0;
        for (int v35 = 0; v35 < v22; v35++) if (!strcmp(v0[2 + v35 * 3], v7)) v36 = 1;
        if (v36) continue;
        if (!strcmp(v37, "A")) {
            v32[v22] = atoll(v9); v33[v22] = 1; v1 += v32[v22];
        } else {
            for (int v35 = 0; v35 < v22; v35++) {
                if (v33[v35] && !v34[v35] && !strcmp(v0[2 + v35 * 3], v9)) {
                    v1 -= v32[v35]; v34[v35] = 1; break;
                }
            }
        }
    }
    return v1;
}
