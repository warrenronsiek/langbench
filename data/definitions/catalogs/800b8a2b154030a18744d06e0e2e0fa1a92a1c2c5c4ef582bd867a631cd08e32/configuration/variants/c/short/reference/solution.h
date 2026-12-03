#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long v0[1024];
static char v72[8192];
static int v73(char *v102) {
    int v95 = 0;
    char *v101 = strtok(v102, " ");
    while (v101 != NULL) { v0[v95++] = atoll(v101); v101 = strtok(NULL, " "); }
    v72[0] = 0;
    return v95;
}
static void v74(const char *v10) {
    if (v72[0]) strcat(v72, " ");
    strcat(v72, v10);
}
static void v75(long long v10) {
    char v71[64]; snprintf(v71, sizeof(v71), "%lld", v10); v74(v71);
}
char *solve(char *v102) {
    v73(v102);
    int v1 = v0[0], v2 = v0[1], v4 = 2;
    long long v3[8] = {0};
    int v65[8] = {0};
    for (int v5 = 0; v5 < v2; v5++) {
        int v6 = v0[v4++];
        for (int v7 = 0; v7 < v6; v7++) {
            int v8 = v0[v4], v9 = v0[v4 + 1];
            long long v10 = v0[v4 + 2];
            v4 += 3;
            if (v9 == 0) { v65[v8] = 1; v3[v8] = v10; }
            else if (v9 == 1) { v65[v8] = 2; }
            else if (v9 == 2) { v65[v8] = 0; }
        }
    }
    for (int v8 = 0; v8 < v1; v8++) {
        if (v65[v8] == 0) v74("M");
        else if (v65[v8] == 2) v74("N");
        else v75(v3[v8]);
    }
    return v72;
}
