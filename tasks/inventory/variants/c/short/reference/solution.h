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
    long long v45 = v0[0];
    int v27 = v0[1], v94[16] = {0};
    long long v46[16] = {0};
    for (int v31 = 0; v31 < v27; v31++) {
        int v9 = v0[2 + v31 * 3], v48 = v0[3 + v31 * 3];
        long long v49 = v0[4 + v31 * 3], v50 = 0;
        if (v9 == 0) { v45 += v49; v50 = v45; }
        else if (v9 == 1) {
            if (!v94[v48]) {
                v50 = v45 < v49 ? v45 : v49;
                v45 -= v50;
                v46[v48] = v50;
                v94[v48] = 1;
            }
        } else if (v9 == 2) {
            if (v94[v48]) {
                v50 = v46[v48]; v45 += v50; v94[v48] = 0;
            }
        }
        v75(v50);
    }
    if (!v72[0]) strcpy(v72, "EMPTY");
    strcat(v72, " |");
    v75(v45);
    return v72;
}
