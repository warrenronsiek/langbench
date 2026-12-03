#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v15[131072];
static void v6(const char *text) {
    if (v15[0] != 0) strcat(v15, " ");
    strcat(v15, text);
}
static void v5(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v6(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v15[0] = 0;
    long long v23[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v23[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v0 = 0;
    long long v3 = 0;
    long long v4 = 0;
    long long v7 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v18 = 0;
    long long v19 = 0;
    long long v21 = 0;
    long long v22 = 0;
    long long v2[8] = {0};
    long long v8[8] = {0};
    long long v1[64] = {0};
    long long v20[8] = {0};
    long long v13[8] = {0};
    long long v14[8] = {0};
    long long v12[8] = {0};
    v10 = v23[0];
    v4 = v23[4];
    v0 = 5;
    for (v9 = 0; v9 < v10; v9++) {
        v2[v9] = v23[v0];
        v8[v9] = v23[(v0 + 3)];
        v0 += 4;
    }
    for (v3 = 0; v3 < v4; v3++) {
        v1[((v23[v0] * 8) + v23[(v0 + 1)])] = 1;
        v0 += 2;
    }
    v22 = 0;
    v11 = 0;
    for (v21 = 0; v21 < v10; v21++) {
        for (v17 = 0; v17 < v10; v17++) {
            for (v9 = 0; v9 < v10; v9++) {
                if (v20[v9] == 0) {
                    for (v16 = 0; v16 < v10; v16++) {
                        if ((v1[((v16 * 8) + v9)] == 1) && (v20[v16] >= 3)) {
                            v20[v9] = 4;
                        }
                    }
                }
            }
        }
        v19 = (-1);
        for (v9 = 0; v9 < v10; v9++) {
            if (v20[v9] == 0) {
                v18 = 1;
                for (v16 = 0; v16 < v10; v16++) {
                    if ((v1[((v16 * 8) + v9)] == 1) && (v20[v16] != 2)) {
                        v18 = 0;
                    }
                }
                if ((v18 == 1) && (v19 == (-1))) {
                    v19 = v9;
                }
            }
        }
        if (v19 == (-1)) {
            break;
        }
        v13[v11] = v19;
        v14[v11] = v22;
        v22 += v2[v19];
        v12[v11] = v22;
        v11 += 1;
        if (v8[v19] > 0) {
            v20[v19] = 3;
        }
        else {
            v20[v19] = 2;
        }
    }
    v6("L");
    v5(v11);
    for (v7 = 0; v7 < v11; v7++) {
        v9 = v13[v7];
        v5(v9);
        v5(v14[v7]);
        v5(v12[v7]);
        if (v20[v9] == 2) {
            v6("S");
        }
        else {
            v6("F");
        }
    }
    v6("|");
    v5(v22);
    v6("|");
    for (v9 = 0; v9 < v10; v9++) {
        if (v20[v9] == 2) {
            v6("S");
            v5(1);
        }
        else {
            if (v20[v9] == 3) {
                v6("F");
                v5(1);
            }
            else {
                v6("B");
                v5(0);
            }
        }
    }
    return v15;
}
