#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v26[131072];
static void v13(const char *text) {
    if (v26[0] != 0) strcat(v26, " ");
    strcat(v26, text);
}
static void v12(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v13(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v26[0] = 0;
    long long v34[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v34[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v0 = 0;
    long long v1 = 0;
    long long v3 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v6 = 0;
    long long v7 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v14 = 0;
    long long v18 = 0;
    long long v19 = 0;
    long long v20 = 0;
    long long v25 = 0;
    long long v27 = 0;
    long long v28 = 0;
    long long v29 = 0;
    long long v30 = 0;
    long long v33 = 0;
    long long v35 = 0;
    long long v36 = 0;
    long long v9[8] = {0};
    long long v17[8] = {0};
    long long v31[8] = {0};
    long long v15[8] = {0};
    long long v8[64] = {0};
    long long v32[8] = {0};
    long long v2[8] = {0};
    long long v16[8] = {0};
    long long v22[24] = {0};
    long long v24[24] = {0};
    long long v21[24] = {0};
    long long v23[24] = {0};
    v19 = v34[0];
    v5 = v34[1];
    v6 = v34[2];
    v1 = v34[3];
    v11 = v34[4];
    v7 = 5;
    for (v18 = 0; v18 < v19; v18++) {
        v9[v18] = v34[v7];
        v17[v18] = v34[(v7 + 1)];
        v31[v18] = v34[(v7 + 2)];
        v15[v18] = v34[(v7 + 3)];
        v7 += 4;
    }
    for (v10 = 0; v10 < v11; v10++) {
        v3 = v34[v7];
        v0 = v34[(v7 + 1)];
        v8[((v3 * 8) + v0)] = 1;
        v7 += 2;
    }
    v30 = v19;
    v33 = 0;
    v35 = 0;
    v36 = 0;
    v20 = 0;
    while (v30 > 0) {
        for (v18 = 0; v18 < v19; v18++) {
            if ((v32[v18] == 1) && (v16[v18] == v33)) {
                v35 -= v17[v18];
                v36 -= v31[v18];
                if (v2[v18] <= v15[v18]) {
                    if (v2[v18] < v1) {
                        v32[v18] = 0;
                    }
                    else {
                        v32[v18] = 3;
                        v30 -= 1;
                    }
                }
                else {
                    v32[v18] = 2;
                    v30 -= 1;
                }
            }
        }
        for (v28 = 0; v28 < v19; v28++) {
            for (v18 = 0; v18 < v19; v18++) {
                if (v32[v18] == 0) {
                    v4 = 0;
                    for (v27 = 0; v27 < v19; v27++) {
                        if (v8[((v27 * 8) + v18)] == 1) {
                            if ((v32[v27] == 3) || (v32[v27] == 4)) {
                                v4 = 1;
                            }
                        }
                    }
                    if (v4 == 1) {
                        v32[v18] = 4;
                        v30 -= 1;
                    }
                }
            }
        }
        for (v18 = 0; v18 < v19; v18++) {
            if (v32[v18] == 0) {
                v29 = 1;
                for (v27 = 0; v27 < v19; v27++) {
                    if ((v8[((v27 * 8) + v18)] == 1) && (v32[v27] != 2)) {
                        v29 = 0;
                    }
                }
                if ((v29 == 1) && ((v35 + v17[v18]) <= v5) && ((v36 + v31[v18]) <= v6)) {
                    v32[v18] = 1;
                    v2[v18] += 1;
                    v16[v18] = (v33 + v9[v18]);
                    v35 += v17[v18];
                    v36 += v31[v18];
                    v22[v20] = v18;
                    v24[v20] = v33;
                    v21[v20] = v16[v18];
                    if (v2[v18] <= v15[v18]) {
                        v23[v20] = 0;
                    }
                    else {
                        v23[v20] = 1;
                    }
                    v20 += 1;
                }
            }
        }
        if (v30 == 0) {
            break;
        }
        v25 = 10000;
        for (v18 = 0; v18 < v19; v18++) {
            if (v32[v18] == 1) {
                v25 = number_min(v25, v16[v18]);
            }
        }
        v33 = v25;
    }
    v13("L");
    v12(v20);
    for (v14 = 0; v14 < v20; v14++) {
        v12(v22[v14]);
        v12(v24[v14]);
        v12(v21[v14]);
        if (v23[v14] == 1) {
            v13("S");
        }
        else {
            v13("F");
        }
    }
    v13("|");
    v12(v33);
    v13("|");
    for (v18 = 0; v18 < v19; v18++) {
        if (v32[v18] == 2) {
            v13("S");
        }
        else {
            if (v32[v18] == 3) {
                v13("F");
            }
            else {
                v13("B");
            }
        }
        v12(v2[v18]);
    }
    return v26;
}
