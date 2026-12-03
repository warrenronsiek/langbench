#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v17[131072];
static void v14(const char *text) {
    if (v17[0] != 0) strcat(v17, " ");
    strcat(v17, text);
}
static void v13(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v14(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v17[0] = 0;
    long long v22[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v22[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v3 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v6 = 0;
    long long v8 = 0;
    long long v9 = 0;
    long long v11 = 0;
    long long v15 = 0;
    long long v16 = 0;
    long long v18 = 0;
    long long v19 = 0;
    long long v20 = 0;
    long long v24 = 0;
    long long v25 = 0;
    long long v26 = 0;
    long long v7[3] = {0};
    long long v21[8] = {0};
    long long v12[8] = {0};
    long long v0[8] = {0};
    long long v10[24] = {0};
    long long v23[3] = {0};
    long long v1[8] = {0};
    long long v2[8] = {0};
    v16 = v22[0];
    v26 = v22[1];
    v5 = v22[2];
    for (v25 = 0; v25 < v26; v25++) {
        v7[v25] = v22[(3 + v25)];
    }
    v11 = (3 + v26);
    for (v15 = 0; v15 < v16; v15++) {
        v21[v15] = v22[v11];
        v12[v15] = v22[(v11 + 1)];
        v0[v15] = v22[(v11 + 2)];
        v11 += 3;
        for (v25 = 0; v25 < v26; v25++) {
            v10[((v15 * 3) + v25)] = v22[v11];
            v11 += 1;
        }
    }
    v6 = 1;
    for (v15 = 0; v15 < v16; v15++) {
        v6 *= (v26 + 1);
    }
    v4 = (-1);
    v3 = 0;
    for (v8 = 0; v8 < v6; v8++) {
        v18 = v8;
        for (v19 = 0; v19 < v16; v19++) {
            v15 = ((v16 - v19) - 1);
            v1[v15] = (v18 % (v26 + 1));
            v18 = (v18 / (v26 + 1));
        }
        for (v25 = 0; v25 < v26; v25++) {
            v23[v25] = 0;
        }
        v24 = 1;
        v20 = 0;
        v9 = 0;
        for (v15 = 0; v15 < v16; v15++) {
            v25 = v1[v15];
            if (v25 < v26) {
                if ((v0[v15] & (1 << v25)) == 0) {
                    v24 = 0;
                }
                v23[v25] += v12[v15];
                if (v23[v25] > v7[v25]) {
                    v24 = 0;
                }
                v20 += v21[v15];
                v9 += v10[((v15 * 3) + v25)];
            }
        }
        if (v9 > v5) {
            v24 = 0;
        }
        if (v24 == 1) {
            if ((v20 > v4) || ((v20 == v4) && (v9 < v3))) {
                v4 = v20;
                v3 = v9;
                for (v15 = 0; v15 < v16; v15++) {
                    v2[v15] = v1[v15];
                }
            }
        }
    }
    v13(v4);
    v13(v3);
    v14("|");
    for (v15 = 0; v15 < v16; v15++) {
        if (v2[v15] == v26) {
            v14("-");
        }
        else {
            v13(v2[v15]);
        }
    }
    return v17;
}
