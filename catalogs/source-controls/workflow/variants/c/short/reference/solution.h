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
    int v62 = v0[0], v63 = v0[1], v64 = v0[2];
    int v65[8] = {0}, v66[8] = {0};
    const char *v70[] = {"pending", "running", "succeeded", "failed", "cancelled"};
    for (int v67 = 0; v67 < v64; v67++) {
        int v9 = v0[3 + v67 * 2], v68 = v0[4 + v67 * 2];
        if (v9 == 0 && v65[v68] == 0) { v65[v68] = 1; v66[v68]++; }
        else if (v9 == 1 && v65[v68] == 1) v65[v68] = 2;
        else if (v9 == 2 && v65[v68] == 1) v65[v68] = v66[v68] < v63 ? 0 : 3;
        else if (v9 == 3 && (v65[v68] == 0 || v65[v68] == 1)) v65[v68] = 4;
    }
    for (int v68 = 0; v68 < v62; v68++) {
        char v71[64]; snprintf(v71, sizeof(v71), "%s:%d", v70[v65[v68]], v66[v68]); v74(v71);
    }
    return v72;
}
