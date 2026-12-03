#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v29[131072];
static void v13(const char *text) {
    if (v29[0] != 0) strcat(v29, " ");
    strcat(v29, text);
}
static void v12(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v13(number);
}
static long long number_min(long long v20, long long v36) { return v20 < v36 ? v20 : v36; }
static long long number_max(long long v20, long long v36) { return v20 > v36 ? v20 : v36; }

static char *solve(const char *line) {
    v29[0] = 0;
    long long v42[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v42[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v0 = 0;
    long long v1 = 0;
    long long v2 = 0;
    long long v6 = 0;
    long long v7 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v16 = 0;
    long long v20 = 0;
    long long v21 = 0;
    long long v23 = 0;
    long long v24 = 0;
    long long v25 = 0;
    long long v26 = 0;
    long long v27 = 0;
    long long v28 = 0;
    long long v30 = 0;
    long long v31 = 0;
    long long v32 = 0;
    long long v33 = 0;
    long long v34 = 0;
    long long v35 = 0;
    long long v36 = 0;
    long long v37 = 0;
    long long v40 = 0;
    long long v41 = 0;
    long long v43 = 0;
    long long v44 = 0;
    long long v8[6] = {0};
    long long v22[6] = {0};
    long long v17[6] = {0};
    long long v18[96] = {0};
    long long v19[6] = {0};
    long long v4[6] = {0};
    long long v5[6] = {0};
    long long v3[6] = {0};
    long long v11[6] = {0};
    long long v15[6] = {0};
    long long v14[6] = {0};
    long long v39[32] = {0};
    long long v38[32] = {0};
    v7 = v42[0];
    v27 = v42[1];
    for (v6 = 0; v6 < v7; v6++) {
        v22[v6] = v42[(2 + v6)];
    }
    v10 = (2 + v7);
    for (v28 = 0; v28 < v27; v28++) {
        v35 = v42[v10];
        v30 = v42[(v10 + 1)];
        v31 = (v10 + 2);
        v10 = (v31 + v30);
        v9 = 0;
        if (v35 == 0) {
            v6 = v42[v31];
            v8[v6] = 0;
            v22[v6] = v42[(v31 + 1)];
            v17[v6] = 0;
            v19[v6] += 1;
            v9 = (1 << v6);
            v13("W");
            v12(v6);
            v12(v19[v6]);
        }
        else {
            if (v35 == 1) {
                v6 = v42[v31];
                v8[v6] = 1;
                v17[v6] = v42[(v31 + 1)];
                for (v41 = 0; v41 < v17[v6]; v41++) {
                    v18[((v6 * 16) + v41)] = v42[((v31 + 2) + v41)];
                }
                v19[v6] += 1;
                v9 = (1 << v6);
                v13("W");
                v12(v6);
                v12(v19[v6]);
            }
            else {
                if (v35 == 2) {
                    v33 = v42[v31];
                }
                else {
                    if ((v35 == 3) || (v35 == 5)) {
                        v9 = 0;
                    }
                    else {
                        if (v35 == 4) {
                            v6 = v42[v31];
                            v13("C");
                            if (v19[v6] == v42[(v31 + 1)]) {
                                v8[v6] = 0;
                                v22[v6] = v42[(v31 + 2)];
                                v17[v6] = 0;
                                v19[v6] += 1;
                                v9 = (1 << v6);
                                v12(1);
                            }
                            else {
                                v12(0);
                            }
                            v12(v19[v6]);
                        }
                        else {
                            v13("U");
                            v12(v35);
                        }
                    }
                }
            }
        }
        for (v6 = 0; v6 < v7; v6++) {
            v11[v6] = (1 << v6);
            if (v8[v6] == 1) {
                for (v41 = 0; v41 < v17[v6]; v41++) {
                    v40 = v18[((v6 * 16) + v41)];
                    if ((v40 >= 100) && (v40 < (100 + v7))) {
                        v11[v6] |= (1 << (v40 - 100));
                    }
                }
            }
        }
        for (v32 = 0; v32 < v7; v32++) {
            for (v6 = 0; v6 < v7; v6++) {
                if ((v11[v6] & (1 << v32)) != 0) {
                    v11[v6] |= v11[v32];
                }
            }
        }
        if (v35 == 2) {
            for (v6 = 0; v6 < v7; v6++) {
                v14[v6] = 0;
                v15[v6] = 0;
                if (v8[v6] == 0) {
                    v14[v6] = 1;
                    v15[v6] = v22[v6];
                }
            }
            for (v16 = 0; v16 < v7; v16++) {
                for (v6 = 0; v6 < v7; v6++) {
                    if (v14[v6] != 0) {
                        continue;
                    }
                    v34 = 1;
                    for (v41 = 0; v41 < v17[v6]; v41++) {
                        v40 = v18[((v6 * 16) + v41)];
                        if ((v40 >= 100) && (v40 < (100 + v7))) {
                            if (v14[(v40 - 100)] == 0) {
                                v34 = 0;
                            }
                        }
                    }
                    if (v34 == 0) {
                        continue;
                    }
                    v37 = 0;
                    v24 = 0;
                    for (v41 = 0; v41 < v17[v6]; v41++) {
                        v40 = v18[((v6 * 16) + v41)];
                        if (v24 != 0) {
                            continue;
                        }
                        if (v40 < 100) {
                            v39[v37] = v40;
                            v38[v37] = 1;
                            v37 += 1;
                        }
                        else {
                            if (v40 < 200) {
                                v39[v37] = v15[(v40 - 100)];
                                v38[v37] = v14[(v40 - 100)];
                                v37 += 1;
                            }
                            else {
                                v2 = 2;
                                if ((v40 == 206) || (v40 == 210)) {
                                    v2 = 3;
                                }
                                if (v40 == 209) {
                                    v2 = 1;
                                }
                                if (v37 < v2) {
                                    v24 = 1;
                                    continue;
                                }
                                v21 = (v37 - v2);
                                v20 = v39[v21];
                                v36 = v39[((v21 + v2) - 1)];
                                v0 = 1;
                                for (v26 = 0; v26 < v2; v26++) {
                                    if ((v0 == 1) && (v38[(v21 + v26)] != 1)) {
                                        v0 = v38[(v21 + v26)];
                                    }
                                }
                                v1 = 0;
                                if (v0 == 1) {
                                    if (v40 == 200) {
                                        v1 = (v20 + v36);
                                    }
                                    else {
                                        if (v40 == 201) {
                                            v1 = (v20 - v36);
                                        }
                                        else {
                                            if (v40 == 202) {
                                                v1 = (v20 * v36);
                                            }
                                            else {
                                                if (v40 == 203) {
                                                    if (v36 == 0) {
                                                        v0 = 2;
                                                    }
                                                    else {
                                                        v1 = (v20 / v36);
                                                    }
                                                }
                                                else {
                                                    if (v40 == 204) {
                                                        v1 = number_min(v20, v36);
                                                    }
                                                    else {
                                                        if (v40 == 205) {
                                                            v1 = number_max(v20, v36);
                                                        }
                                                        else {
                                                            if (v40 == 206) {
                                                                if (v20 != 0) {
                                                                    v1 = v39[(v21 + 1)];
                                                                }
                                                                else {
                                                                    v1 = v36;
                                                                }
                                                            }
                                                            else {
                                                                if (v40 == 207) {
                                                                    if (v20 == v36) {
                                                                        v1 = 1;
                                                                    }
                                                                }
                                                                else {
                                                                    if (v40 == 208) {
                                                                        if (v20 < v36) {
                                                                            v1 = 1;
                                                                        }
                                                                    }
                                                                    else {
                                                                        if (v40 == 209) {
                                                                            v1 = v20;
                                                                            if (v20 < 0) {
                                                                                v1 = (-v20);
                                                                            }
                                                                        }
                                                                        else {
                                                                            if (v40 == 210) {
                                                                                v23 = number_min(v39[(v21 + 1)], v36);
                                                                                v43 = number_max(v39[(v21 + 1)], v36);
                                                                                v1 = number_max(v23, number_min(v43, v20));
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                    v1 = number_max((-1000), number_min(1000, v1));
                                }
                                v37 = (v21 + 1);
                                v39[v21] = v1;
                                v38[v21] = v0;
                            }
                        }
                    }
                    if ((v24 != 0) || (v37 != 1)) {
                        v14[v6] = 3;
                    }
                    else {
                        v14[v6] = v38[0];
                        v15[v6] = v39[0];
                    }
                }
            }
            for (v6 = 0; v6 < v7; v6++) {
                if (v14[v6] == 0) {
                    v14[v6] = 4;
                }
            }
        }
        for (v6 = 0; v6 < v7; v6++) {
            if ((v11[v6] & v9) != 0) {
                v4[v6] = 0;
            }
        }
        if (v35 == 2) {
            v44 = v4[v33];
            v25 = 0;
            if (v44 == 0) {
                for (v6 = 0; v6 < v7; v6++) {
                    if ((v11[v33] & (1 << v6)) != 0) {
                        if (v4[v6] == 0) {
                            v25 += 1;
                            v4[v6] = 1;
                            v3[v6] = v14[v6];
                            v5[v6] = v15[v6];
                        }
                    }
                }
            }
            v13("E");
            v12(v33);
            v12(v3[v33]);
            v12(v5[v33]);
            v12(v44);
            v12(v25);
        }
        else {
            if (v35 == 3) {
                v13("S");
                v12(v7);
                for (v6 = 0; v6 < v7; v6++) {
                    v12(v19[v6]);
                    v12(v4[v6]);
                    if (v4[v6] != 0) {
                        v12(v3[v6]);
                        v12(v5[v6]);
                    }
                    else {
                        v12(0);
                        v12(0);
                    }
                }
            }
            else {
                if (v35 == 5) {
                    v13("A");
                    v12(v7);
                    for (v6 = 0; v6 < v7; v6++) {
                        v12(v11[v6]);
                    }
                }
            }
        }
    }
    v13("F");
    v12(v7);
    for (v6 = 0; v6 < v7; v6++) {
        v12(v8[v6]);
        v12(v17[v6]);
        v12(v19[v6]);
        v12(v4[v6]);
        if (v4[v6] != 0) {
            v12(v3[v6]);
            v12(v5[v6]);
        }
        else {
            v12(0);
            v12(0);
        }
        if (v8[v6] == 0) {
            v12(v22[v6]);
        }
        else {
            for (v41 = 0; v41 < v17[v6]; v41++) {
                v12(v18[((v6 * 16) + v41)]);
            }
        }
    }
    return v29;
}
