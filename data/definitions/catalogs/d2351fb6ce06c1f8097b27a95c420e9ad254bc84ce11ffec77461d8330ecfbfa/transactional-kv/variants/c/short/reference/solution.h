#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v18[131072];
static void v9(const char *text) {
    if (v18[0] != 0) strcat(v18, " ");
    strcat(v18, text);
}
static void v8(long long v29) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", v29);
    v9(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v18[0] = 0;
    long long v28[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v28[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v0 = 0;
    long long v2 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v6 = 0;
    long long v7 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v12 = 0;
    long long v13 = 0;
    long long v14 = 0;
    long long v15 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v19 = 0;
    long long v26 = 0;
    long long v27 = 0;
    long long v29 = 0;
    long long v3[8] = {0};
    long long v30[8] = {0};
    long long v1[8] = {0};
    long long v31[32] = {0};
    long long v20[32] = {0};
    long long v32[32] = {0};
    long long v24[128] = {0};
    long long v23[128] = {0};
    long long v25[128] = {0};
    long long v22[16] = {0};
    long long v21[4] = {0};
    v12 = v28[0];
    v15 = v28[1];
    for (v11 = 0; v11 < v12; v11++) {
        v3[v11] = v28[(2 + v11)];
    }
    v6 = 0;
    v5 = (2 + v12);
    for (v16 = 0; v16 < v15; v16++) {
        v13 = v28[v5];
        v0 = v28[(v5 + 1)];
        v29 = v28[(v5 + 2)];
        v5 += 3;
        v10 = (v6 - 1);
        if (v13 == 0) {
            v9("G");
            if (v6 == 0) {
                v8(v3[v0]);
            }
            else {
                v20[((v10 * 8) + v0)] = 1;
                v8(v31[((v10 * 8) + v0)]);
            }
        }
        else {
            if (v13 == 1) {
                if (v6 == 0) {
                    v3[v0] = v29;
                    v30[v0] += 1;
                }
                else {
                    v31[((v10 * 8) + v0)] = v29;
                    v32[((v10 * 8) + v0)] = 1;
                }
                v9("W");
            }
            else {
                if (v13 == 2) {
                    if (v6 == 4) {
                        v9("LIMIT");
                    }
                    else {
                        for (v11 = 0; v11 < v12; v11++) {
                            v7 = ((v6 * 8) + v11);
                            if (v6 == 0) {
                                v31[v7] = v3[v11];
                                v1[v11] = v30[v11];
                            }
                            else {
                                v31[v7] = v31[((v10 * 8) + v11)];
                            }
                            v20[v7] = 0;
                            v32[v7] = 0;
                        }
                        for (v14 = 0; v14 < 4; v14++) {
                            v22[((v6 * 4) + v14)] = 0;
                        }
                        v21[v6] = 0;
                        v6 += 1;
                        v9("B");
                    }
                }
                else {
                    if (v13 == 3) {
                        if (v6 == 0) {
                            v9("NONE");
                        }
                        else {
                            if (v6 > 1) {
                                for (v11 = 0; v11 < v12; v11++) {
                                    v2 = ((v10 * 8) + v11);
                                    v19 = (((v10 - 1) * 8) + v11);
                                    v31[v19] = v31[v2];
                                    v20[v19] = number_max(v20[v19], v20[v2]);
                                    v32[v19] = number_max(v32[v19], v32[v2]);
                                }
                                v6 -= 1;
                                v9("C");
                            }
                            else {
                                v4 = 0;
                                for (v11 = 0; v11 < v12; v11++) {
                                    if (((v20[v11] + v32[v11]) > 0) && (v30[v11] != v1[v11])) {
                                        v4 = 1;
                                    }
                                }
                                if (v4 == 1) {
                                    v9("CONFLICT");
                                }
                                else {
                                    for (v11 = 0; v11 < v12; v11++) {
                                        if (v32[v11] == 1) {
                                            v3[v11] = v31[v11];
                                            v30[v11] += 1;
                                        }
                                    }
                                    v9("C");
                                }
                                v6 = 0;
                            }
                        }
                    }
                    else {
                        if (v13 == 4) {
                            if (v6 == 0) {
                                v9("NONE");
                            }
                            else {
                                v6 -= 1;
                                v9("R");
                            }
                        }
                        else {
                            if (v13 == 5) {
                                if (v6 == 0) {
                                    v9("NONE");
                                }
                                else {
                                    v26 = ((v10 * 4) + v0);
                                    v21[v10] += 1;
                                    v22[v26] = v21[v10];
                                    for (v11 = 0; v11 < v12; v11++) {
                                        v7 = ((v26 * 8) + v11);
                                        v27 = ((v10 * 8) + v11);
                                        v24[v7] = v31[v27];
                                        v23[v7] = v20[v27];
                                        v25[v7] = v32[v27];
                                    }
                                    v9("S");
                                }
                            }
                            else {
                                if (v13 == 6) {
                                    if (v6 == 0) {
                                        v9("NONE");
                                    }
                                    else {
                                        v26 = ((v10 * 4) + v0);
                                        if (v22[v26] == 0) {
                                            v9("MISS");
                                        }
                                        else {
                                            v17 = v22[v26];
                                            for (v11 = 0; v11 < v12; v11++) {
                                                v7 = ((v10 * 8) + v11);
                                                v27 = ((v26 * 8) + v11);
                                                v31[v7] = v24[v27];
                                                v20[v7] = v23[v27];
                                                v32[v7] = v25[v27];
                                            }
                                            for (v14 = 0; v14 < 4; v14++) {
                                                if (v22[((v10 * 4) + v14)] > v17) {
                                                    v22[((v10 * 4) + v14)] = 0;
                                                }
                                            }
                                            v9("R");
                                        }
                                    }
                                }
                                else {
                                    if (v13 == 7) {
                                        v3[v0] = v29;
                                        v30[v0] += 1;
                                        v9("W");
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    v9("|");
    for (v11 = 0; v11 < v12; v11++) {
        v8(v3[v11]);
    }
    return v18;
}
