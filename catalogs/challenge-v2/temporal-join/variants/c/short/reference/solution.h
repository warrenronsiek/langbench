#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v14[131072];
static void v3(const char *text) {
    if (v14[0] != 0) strcat(v14, " ");
    strcat(v14, text);
}
static void v2(long long v23) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", v23);
    v3(number);
}
static long long number_min(long long v11, long long v17) { return v11 < v17 ? v11 : v17; }
static long long number_max(long long v11, long long v17) { return v11 > v17 ? v11 : v17; }

static char *solve(const char *line) {
    v14[0] = 0;
    long long v22[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v22[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v1 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v12 = 0;
    long long v13 = 0;
    long long v15 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v18 = 0;
    long long v19 = 0;
    long long v20 = 0;
    long long v21 = 0;
    long long v23 = 0;
    long long v25 = 0;
    long long v0[32] = {0};
    long long v4[32] = {0};
    long long v5[32] = {0};
    long long v6[32] = {0};
    long long v24[2] = {0};
    v25 = v22[0];
    v10 = v22[1];
    v12 = v22[2];
    v24[0] = (-1000);
    v24[1] = (-1000);
    v16 = 0;
    v1 = 3;
    for (v13 = 0; v13 < v12; v13++) {
        v9 = v22[v1];
        v19 = v22[(v1 + 1)];
        v7 = v22[(v1 + 2)];
        v8 = v22[(v1 + 3)];
        v21 = v22[(v1 + 4)];
        v23 = v22[(v1 + 5)];
        v1 += 6;
        v20 = ((v19 * 16) + v7);
        if (v9 == 0) {
            v24[v19] = number_max(v24[v19], v21);
            if ((v21 >= (v24[v19] - v10)) && (v0[v20] == 0)) {
                v0[v20] = 1;
                v4[v20] = v8;
                v5[v20] = v21;
                v6[v20] = v23;
            }
        }
        else {
            if (v9 == 1) {
                v0[v20] = 0;
            }
            else {
                v16 += 1;
                v15 = 0;
                for (v11 = 0; v11 < 16; v11++) {
                    if ((v0[v11] == 1) && ((v21 - v25) < v5[v11]) && (v5[v11] <= v21)) {
                        for (v17 = 0; v17 < 16; v17++) {
                            v18 = (16 + v17);
                            if ((v0[v18] == 1) && (v4[v11] == v4[v18])) {
                                if (((v21 - v25) < v5[v18]) && (v5[v18] <= v21)) {
                                    v15 += 1;
                                }
                            }
                        }
                    }
                }
                v3("Q");
                v2(v15);
                for (v11 = 0; v11 < 16; v11++) {
                    if ((v0[v11] == 1) && ((v21 - v25) < v5[v11]) && (v5[v11] <= v21)) {
                        for (v17 = 0; v17 < 16; v17++) {
                            v18 = (16 + v17);
                            if ((v0[v18] == 1) && (v4[v11] == v4[v18])) {
                                if (((v21 - v25) < v5[v18]) && (v5[v18] <= v21)) {
                                    v2(v11);
                                    v2(v17);
                                    v2((v6[v11] + v6[v18]));
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (v16 == 0) {
        v3("EMPTY");
    }
    return v14;
}
