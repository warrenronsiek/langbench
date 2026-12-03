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
    long long v25 = v0[0], v26 = v0[1], v28 = -1;
    int v27 = v0[2], v91 = 0;
    long long v89[100], v90[100];
    for (int v31 = 0; v31 < v27; v31++) {
        int v9 = v0[3 + v31 * 3];
        long long v32 = v0[4 + v31 * 3], v33 = v0[5 + v31 * 3];
        if (v9 == 0) {
            if (v32 > v28) v28 = v32;
            if (v32 >= v28 - v26) {
                v89[v91] = v32;
                v90[v91++] = v33;
            }
        } else {
            long long v34 = 0;
            for (int v67 = 0; v67 < v91; v67++) {
                if (v32 - v25 < v89[v67] && v89[v67] <= v32) {
                    v34 += v90[v67];
                }
            }
            v75(v34);
        }
    }
    if (!v72[0]) strcpy(v72, "EMPTY");
    return v72;
}
