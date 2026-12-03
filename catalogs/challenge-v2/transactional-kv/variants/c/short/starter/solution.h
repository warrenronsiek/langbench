#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v11[131072];
static void v5(const char *text) {
    if (v11[0] != 0) strcat(v11, " ");
    strcat(v11, text);
}
static void v4(long long v14) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", v14);
    v5(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v11[0] = 0;
    long long v13[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v13[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v0 = 0;
    long long v1 = 0;
    long long v3 = 0;
    long long v6 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v14 = 0;
    long long v2[8] = {0};
    long long v12[8] = {0};
    v7 = v13[0];
    v9 = v13[1];
    for (v6 = 0; v6 < v7; v6++) {
        v2[v6] = v13[(2 + v6)];
    }
    v0 = 0;
    v3 = (2 + v7);
    for (v10 = 0; v10 < v9; v10++) {
        v8 = v13[v3];
        v1 = v13[(v3 + 1)];
        v14 = v13[(v3 + 2)];
        v3 += 3;
        if (v8 == 0) {
            v5("G");
            if (v0 == 1) {
                v4(v12[v1]);
            }
            else {
                v4(v2[v1]);
            }
        }
        else {
            if (v8 == 1) {
                if (v0 == 1) {
                    v12[v1] = v14;
                }
                else {
                    v2[v1] = v14;
                }
                v5("W");
            }
            else {
                if (v8 == 2) {
                    if (v0 == 1) {
                        v5("BUSY");
                    }
                    else {
                        for (v6 = 0; v6 < v7; v6++) {
                            v12[v6] = v2[v6];
                        }
                        v0 = 1;
                        v5("B");
                    }
                }
                else {
                    if (v8 == 3) {
                        if (v0 == 0) {
                            v5("NONE");
                        }
                        else {
                            for (v6 = 0; v6 < v7; v6++) {
                                v2[v6] = v12[v6];
                            }
                            v0 = 0;
                            v5("C");
                        }
                    }
                    else {
                        if (v8 == 4) {
                            if (v0 == 0) {
                                v5("NONE");
                            }
                            else {
                                v0 = 0;
                                v5("R");
                            }
                        }
                        else {
                            if (v8 == 7) {
                                v2[v1] = v14;
                                v5("W");
                            }
                            else {
                                v5("NONE");
                            }
                        }
                    }
                }
            }
        }
    }
    v5("|");
    for (v6 = 0; v6 < v7; v6++) {
        v4(v2[v6]);
    }
    return v11;
}
