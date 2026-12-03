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
    int v51 = v0[0], v27 = v0[2];
    long long v52 = v0[1], v3[16] = {0}, v53[16] = {0};
    int v94[16] = {0}, v54[16] = {0};
    for (int v31 = 0; v31 < v27; v31++) {
        int v9 = v0[3 + v31 * 4], v8 = v0[5 + v31 * 4];
        long long now = v0[4 + v31 * 4], v10 = v0[6 + v31 * 4];
        for (int v55 = 0; v55 < 16; v55++) {
            if (v94[v55] && v53[v55] <= now) v94[v55] = 0;
        }
        if (v9 == 0) {
            if (v51 == 0) continue;
            int v95 = 0, v56 = -1;
            for (int v55 = 0; v55 < 16; v55++) {
                if (v94[v55]) {
                    v95++;
                    if (v56 < 0 || v54[v55] < v54[v56]) v56 = v55;
                }
            }
            if (!v94[v8] && v95 == v51) v94[v56] = 0;
            v94[v8] = 1; v3[v8] = v10; v53[v8] = now + v52; v54[v8] = v31;
        } else if (v94[v8]) {
            v75(v3[v8]); v54[v8] = v31;
        } else v74("M");
    }
    if (!v72[0]) strcpy(v72, "EMPTY");
    return v72;
}
