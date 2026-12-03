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
    int v11 = v0[0], v12 = v0[1];
    int v13[8][8] = {{0}}, v17[8] = {0};
    for (int v14 = 0; v14 < v12; v14++) {
        int v15 = v0[2 + v14 * 2], v16 = v0[3 + v14 * 2];
        v13[v15][v16] = 1;
    }
    for (int v19 = 0; v19 < v11; v19++) {
        int v23 = -1;
        for (int v20 = 0; v20 < v11; v20++) {
            if (v17[v20]) continue;
            int v21 = 1;
            for (int v22 = 0; v22 < v11; v22++) {
                if (v13[v22][v20] && !v17[v22]) v21 = 0;
            }
            if (v21) { v23 = v20; break; }
        }
        if (v23 < 0) { strcpy(v72, "CYCLE"); return v72; }
        v17[v23] = 1;
        v75(v23);
    }
    if (!v72[0]) strcpy(v72, "EMPTY");
    return v72;
}
