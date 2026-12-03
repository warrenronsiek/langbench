#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v13[131072];
static void v10(const char *text) {
    if (v13[0] != 0) strcat(v13, " ");
    strcat(v13, text);
}
static void v9(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v10(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v13[0] = 0;
    long long v18[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v18[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v2 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v7 = 0;
    long long v11 = 0;
    long long v12 = 0;
    long long v14 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v20 = 0;
    long long v21 = 0;
    long long v3[3] = {0};
    long long v15[8] = {0};
    long long v8[8] = {0};
    long long v0[8] = {0};
    long long v6[24] = {0};
    long long v19[3] = {0};
    long long v1[8] = {0};
    v12 = v18[0];
    v21 = v18[1];
    v2 = v18[2];
    for (v20 = 0; v20 < v21; v20++) {
        v3[v20] = v18[(3 + v20)];
    }
    v7 = (3 + v21);
    for (v11 = 0; v11 < v12; v11++) {
        v15[v11] = v18[v7];
        v8[v11] = v18[(v7 + 1)];
        v0[v11] = v18[(v7 + 2)];
        v7 += 3;
        for (v20 = 0; v20 < v21; v20++) {
            v6[((v11 * 3) + v20)] = v18[v7];
            v7 += 1;
        }
    }
    v14 = 0;
    v5 = 0;
    for (v11 = 0; v11 < v12; v11++) {
        v16 = v21;
        v17 = 10000;
        for (v20 = 0; v20 < v21; v20++) {
            if (((v0[v11] & (1 << v20)) != 0) && ((v19[v20] + v8[v11]) <= v3[v20])) {
                v4 = v6[((v11 * 3) + v20)];
                if (((v5 + v4) <= v2) && (v4 < v17)) {
                    v16 = v20;
                    v17 = v4;
                }
            }
        }
        v1[v11] = v16;
        if (v16 < v21) {
            v19[v16] += v8[v11];
            v14 += v15[v11];
            v5 += v17;
        }
    }
    v9(v14);
    v9(v5);
    v10("|");
    for (v11 = 0; v11 < v12; v11++) {
        if (v1[v11] == v21) {
            v10("-");
        }
        else {
            v9(v1[v11]);
        }
    }
    return v13;
}
