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
static char *v38;
static int v4;
static long long v43(void);
static long long v44(void) {
    if (v38[v4] == '(') {
        v4++;
        long long v10 = v43();
        v4++;
        return v10;
    }
    long long v10 = 0;
    while (isdigit((unsigned char)v38[v4])) v10 = v10 * 10 + v38[v4++] - '0';
    return v10;
}
static long long v41(void) {
    long long v10 = v44();
    if (v38[v4] == '^') {
        v4++;
        long long v40 = v41();
        long long v93 = 1;
        for (long long v92 = 0; v92 < v40; v92++) v93 *= v10;
        v10 = v93;
    }
    return v10;
}
static long long v42(void) {
    long long v10 = v41();
    while (v38[v4] == '*') { v4++; v10 *= v41(); }
    return v10;
}
static long long v43(void) {
    long long v10 = v42();
    while (v38[v4] == '+') { v4++; v10 += v42(); }
    return v10;
}
char *solve(char *v102) {
    v38 = v102;
    v4 = 0;
    v72[0] = 0;
    v75(v43());
    return v72;
}
