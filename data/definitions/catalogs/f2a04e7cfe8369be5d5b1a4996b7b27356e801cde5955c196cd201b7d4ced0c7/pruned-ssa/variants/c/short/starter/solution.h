#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v25[131072];
static void v10(const char *text) {
    if (v25[0] != 0) strcat(v25, " ");
    strcat(v25, text);
}
static void v9(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v10(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v25[0] = 0;
    long long v33[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v33[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v0 = 0;
    long long v1 = 0;
    long long v2 = 0;
    long long v3 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v6 = 0;
    long long v13 = 0;
    long long v14 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v22 = 0;
    long long v23 = 0;
    long long v24 = 0;
    long long v26 = 0;
    long long v28 = 0;
    long long v29 = 0;
    long long v32 = 0;
    long long v34 = 0;
    long long v35 = 0;
    long long v37 = 0;
    long long v30[8] = {0};
    long long v31[16] = {0};
    long long v15[8] = {0};
    long long v7[24] = {0};
    long long v36[24] = {0};
    long long v27[8] = {0};
    long long v8[8] = {0};
    long long v11[8] = {0};
    long long v12[8] = {0};
    long long v21[8] = {0};
    long long v20[8] = {0};
    long long v18[8] = {0};
    long long v19[8] = {0};
    v22 = v33[0];
    v1 = v33[1];
    v37 = v33[2];
    if (v22 != 0) {
        v9((-7));
        return v25;
    }
    v4 = 3;
    for (v0 = 0; v0 < v1; v0++) {
        v30[v0] = v33[v4];
        v4 += 1;
        for (v29 = 0; v29 < v30[v0]; v29++) {
            v31[((v0 * 2) + v29)] = v33[v4];
            v4 += 1;
        }
        v15[v0] = v33[v4];
        v4 += 1;
        for (v14 = 0; v14 < v15[v0]; v14++) {
            v6 = v33[v4];
            v35 = v33[(v4 + 1)];
            v4 += 2;
            v7[((v0 * 3) + v14)] = v6;
            v36[((v0 * 3) + v14)] = v35;
            v21[v0] = (v21[v0] | (v35 & (~v20[v0])));
            if (v6 >= 0) {
                v20[v0] = (v20[v0] | (1 << v6));
            }
        }
    }
    v27[0] = 1;
    for (v17 = 0; v17 < v1; v17++) {
        for (v0 = 0; v0 < v1; v0++) {
            if (v27[v0] == 1) {
                for (v29 = 0; v29 < v30[v0]; v29++) {
                    v27[v31[((v0 * 2) + v29)]] = 1;
                }
            }
        }
    }
    v28 = 0;
    for (v0 = 0; v0 < v1; v0++) {
        if (v27[v0] == 1) {
            v28 = (v28 | (1 << v0));
        }
    }
    for (v0 = 0; v0 < v1; v0++) {
        v8[v0] = v28;
        if (v27[v0] == 0) {
            v8[v0] = 0;
        }
    }
    v8[0] = 1;
    v3 = 1;
    while (v3 == 1) {
        v3 = 0;
        for (v0 = 1; v0 < v1; v0++) {
            if (v27[v0] == 1) {
                v16 = v28;
                for (v26 = 0; v26 < v1; v26++) {
                    if (v27[v26] == 1) {
                        for (v29 = 0; v29 < v30[v26]; v29++) {
                            if (v31[((v26 * 2) + v29)] == v0) {
                                v16 = (v16 & v8[v26]);
                            }
                        }
                    }
                }
                v34 = (v16 | (1 << v0));
                if (v34 != v8[v0]) {
                    v8[v0] = v34;
                    v3 = 1;
                }
            }
        }
    }
    for (v0 = 0; v0 < v1; v0++) {
        v12[v0] = (-2);
        if (v27[v0] == 1) {
            v12[v0] = (-1);
            for (v2 = 0; v2 < v1; v2++) {
                if ((v2 != v0) && ((v8[v0] & (1 << v2)) != 0)) {
                    v5 = 1;
                    for (v23 = 0; v23 < v1; v23++) {
                        if ((v23 != v0) && (v23 != v2) && ((v8[v0] & (1 << v23)) != 0) && ((v8[v23] & (1 << v2)) != 0)) {
                            v5 = 0;
                        }
                    }
                    if (v5 == 1) {
                        v12[v0] = v2;
                    }
                }
            }
            for (v32 = 0; v32 < v1; v32++) {
                if ((v27[v32] == 1) && ((v32 == v0) || ((v8[v32] & (1 << v0)) == 0))) {
                    for (v26 = 0; v26 < v1; v26++) {
                        if ((v27[v26] == 1) && ((v8[v26] & (1 << v0)) != 0)) {
                            for (v29 = 0; v29 < v30[v26]; v29++) {
                                if (v31[((v26 * 2) + v29)] == v32) {
                                    v11[v0] = (v11[v0] | (1 << v32));
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    v3 = 1;
    while (v3 == 1) {
        v3 = 0;
        for (v0 = 0; v0 < v1; v0++) {
            if (v27[v0] == 1) {
                v24 = 0;
                for (v29 = 0; v29 < v30[v0]; v29++) {
                    v24 = (v24 | v18[v31[((v0 * 2) + v29)]]);
                }
                v13 = (v21[v0] | (v24 & (~v20[v0])));
                if ((v13 != v18[v0]) || (v24 != v19[v0])) {
                    v3 = 1;
                    v18[v0] = v13;
                    v19[v0] = v24;
                }
            }
        }
    }
    v9(v1);
    v9(v28);
    for (v0 = 0; v0 < v1; v0++) {
        v9(v0);
        v9(v12[v0]);
        v9(v8[v0]);
        v9(v11[v0]);
        v9(v18[v0]);
        v9(v19[v0]);
    }
    return v25;
}
