#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v12[131072];
static void v3(const char *text) {
    if (v12[0] != 0) strcat(v12, " ");
    strcat(v12, text);
}
static void v2(long long v19) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", v19);
    v3(number);
}
static long long number_min(long long v9, long long v15) { return v9 < v15 ? v9 : v15; }
static long long number_max(long long v9, long long v15) { return v9 > v15 ? v9 : v15; }

static char *solve(const char *line) {
    v12[0] = 0;
    long long v18[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v18[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v1 = 0;
    long long v6 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v13 = 0;
    long long v14 = 0;
    long long v15 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v19 = 0;
    long long v0[32] = {0};
    long long v4[32] = {0};
    long long v5[32] = {0};
    v10 = v18[2];
    v14 = 0;
    v1 = 3;
    for (v11 = 0; v11 < v10; v11++) {
        v8 = v18[v1];
        v16 = v18[(v1 + 1)];
        v6 = v18[(v1 + 2)];
        v7 = v18[(v1 + 3)];
        v19 = v18[(v1 + 5)];
        v1 += 6;
        v17 = ((v16 * 16) + v6);
        if ((v8 == 0) && (v0[v17] == 0)) {
            v0[v17] = 1;
            v4[v17] = v7;
            v5[v17] = v19;
        }
        else {
            if (v8 == 2) {
                v14 += 1;
                v13 = 0;
                for (v9 = 0; v9 < 16; v9++) {
                    for (v15 = 0; v15 < 16; v15++) {
                        if ((v0[v9] == 1) && (v0[(16 + v15)] == 1) && (v4[v9] == v4[(16 + v15)])) {
                            v13 += 1;
                        }
                    }
                }
                v3("Q");
                v2(v13);
                for (v9 = 0; v9 < 16; v9++) {
                    for (v15 = 0; v15 < 16; v15++) {
                        if ((v0[v9] == 1) && (v0[(16 + v15)] == 1) && (v4[v9] == v4[(16 + v15)])) {
                            v2(v9);
                            v2(v15);
                            v2((v5[v9] + v5[(16 + v15)]));
                        }
                    }
                }
            }
        }
    }
    if (v14 == 0) {
        v3("EMPTY");
    }
    return v12;
}
