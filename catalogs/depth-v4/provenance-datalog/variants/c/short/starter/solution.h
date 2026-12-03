#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v23[131072];
static void v13(const char *text) {
    if (v23[0] != 0) strcat(v23, " ");
    strcat(v23, text);
}
static void v12(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v13(number);
}
static long long number_min(long long v22, long long v28) { return v22 < v28 ? v22 : v28; }
static long long number_max(long long v22, long long v28) { return v22 > v28 ? v22 : v28; }

static char *solve(const char *line) {
    v23[0] = 0;
    long long v42[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v42[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v1 = 0;
    long long v2 = 0;
    long long v3 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v6 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v14 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v18 = 0;
    long long v19 = 0;
    long long v20 = 0;
    long long v21 = 0;
    long long v22 = 0;
    long long v24 = 0;
    long long v25 = 0;
    long long v26 = 0;
    long long v27 = 0;
    long long v28 = 0;
    long long v29 = 0;
    long long v30 = 0;
    long long v34 = 0;
    long long v36 = 0;
    long long v37 = 0;
    long long v38 = 0;
    long long v39 = 0;
    long long v41 = 0;
    long long v15[14] = {0};
    long long v0[14] = {0};
    long long v43[36] = {0};
    long long v32[216] = {0};
    long long v33[216] = {0};
    long long v31[216] = {0};
    long long v35[216] = {0};
    long long v44[3] = {0};
    long long v40[9] = {0};
    v9 = v42[0];
    v25 = v42[1];
    v39 = v42[2];
    v30 = v42[3];
    v7 = v42[4];
    v2 = ((v25 * v9) * v9);
    v8 = 5;
    for (v38 = 0; v38 < v39; v38++) {
        v24 = v42[v8];
        v22 = v42[(v8 + 1)];
        v28 = v42[(v8 + 2)];
        v8 += 3;
        if (v24 >= 0) {
            v0[v38] = 1;
            v15[v38] = ((((v24 * v9) + v22) * v9) + v28);
        }
    }
    v17 = 0;
    for (v29 = 0; v29 < v30; v29++) {
        v19 = v42[v8];
        v18 = v42[(v8 + 1)];
        v20 = v42[(v8 + 2)];
        v4 = v42[(v8 + 3)];
        v8 += 4;
        for (v34 = 0; v34 < (v4 * 3); v34++) {
            v40[v34] = v42[(v8 + v34)];
        }
        v8 += (v4 * 3);
        for (v16 = 0; v16 < v9; v16++) {
            v44[0] = v16;
            for (v37 = 0; v37 < v9; v37++) {
                v44[1] = v37;
                for (v41 = 0; v41 < v9; v41++) {
                    v44[2] = v41;
                    v22 = v18;
                    v28 = v20;
                    if (v22 < 0) {
                        v22 = v44[((-v22) - 1)];
                    }
                    if (v28 < 0) {
                        v28 = v44[((-v28) - 1)];
                    }
                    v32[v17] = ((((v19 * v9) + v22) * v9) + v28);
                    v33[v17] = v4;
                    for (v34 = 0; v34 < v4; v34++) {
                        v24 = v40[(v34 * 3)];
                        v22 = v40[((v34 * 3) + 1)];
                        v28 = v40[((v34 * 3) + 2)];
                        if (v22 < 0) {
                            v22 = v44[((-v22) - 1)];
                        }
                        if (v28 < 0) {
                            v28 = v44[((-v28) - 1)];
                        }
                        v3 = ((((v24 * v9) + v22) * v9) + v28);
                        if (v34 == 0) {
                            v31[v17] = v3;
                        }
                        else {
                            v35[v17] = v3;
                        }
                    }
                    v10 = 0;
                    for (v11 = 0; v11 < v17; v11++) {
                        v14 = 1;
                        if (v32[v11] != v32[v17]) {
                            v14 = 0;
                        }
                        if (v33[v11] != v33[v17]) {
                            v14 = 0;
                        }
                        if ((v4 >= 1) && (v31[v11] != v31[v17])) {
                            v14 = 0;
                        }
                        if ((v4 == 2) && (v35[v11] != v35[v17])) {
                            v14 = 0;
                        }
                        if (v14 != 0) {
                            v10 = 1;
                        }
                    }
                    if (v10 == 0) {
                        v17 += 1;
                    }
                }
            }
        }
    }
    for (v6 = 0; v6 < v7; v6++) {
        v21 = v42[v8];
        v8 += 1;
        if (v21 == 0) {
            v38 = v42[v8];
            v24 = v42[(v8 + 1)];
            v22 = v42[(v8 + 2)];
            v28 = v42[(v8 + 3)];
            v8 += 4;
            v0[v38] = 1;
            v15[v38] = ((((v24 * v9) + v22) * v9) + v28);
            v13("W");
            v12(v38);
        }
        else {
            if (v21 == 1) {
                v38 = v42[v8];
                v8 += 1;
                v0[v38] = 0;
                v13("D");
                v12(v38);
            }
            else {
                for (v1 = 0; v1 < v2; v1++) {
                    v43[v1] = 0;
                }
                for (v38 = 0; v38 < v39; v38++) {
                    if (v0[v38] != 0) {
                        v43[v15[v38]] = 1;
                    }
                }
                v5 = 1;
                while (v5 != 0) {
                    v5 = 0;
                    for (v29 = 0; v29 < v17; v29++) {
                        v36 = 1;
                        if ((v33[v29] >= 1) && (v43[v31[v29]] == 0)) {
                            v36 = 0;
                        }
                        if ((v33[v29] == 2) && (v43[v35[v29]] == 0)) {
                            v36 = 0;
                        }
                        if ((v36 != 0) && (v43[v32[v29]] == 0)) {
                            v43[v32[v29]] = 1;
                            v5 = 1;
                        }
                    }
                }
                if (v21 == 3) {
                    v13("S");
                    v27 = 0;
                    for (v1 = 0; v1 < v2; v1++) {
                        v27 += v43[v1];
                    }
                    v12(v27);
                    for (v1 = 0; v1 < v2; v1++) {
                        if (v43[v1] != 0) {
                            v12(v1);
                        }
                    }
                }
                else {
                    v24 = v42[v8];
                    v22 = v42[(v8 + 1)];
                    v28 = v42[(v8 + 2)];
                    v8 += 3;
                    v26 = ((((v24 * v9) + v22) * v9) + v28);
                    if (v21 == 2) {
                        v13("A");
                        v12(v43[v26]);
                    }
                    else {
                        v13("U");
                        v12(v21);
                    }
                }
            }
        }
    }
    for (v1 = 0; v1 < v2; v1++) {
        v43[v1] = 0;
    }
    for (v38 = 0; v38 < v39; v38++) {
        if (v0[v38] != 0) {
            v43[v15[v38]] = 1;
        }
    }
    v5 = 1;
    while (v5 != 0) {
        v5 = 0;
        for (v29 = 0; v29 < v17; v29++) {
            v36 = 1;
            if ((v33[v29] >= 1) && (v43[v31[v29]] == 0)) {
                v36 = 0;
            }
            if ((v33[v29] == 2) && (v43[v35[v29]] == 0)) {
                v36 = 0;
            }
            if ((v36 != 0) && (v43[v32[v29]] == 0)) {
                v43[v32[v29]] = 1;
                v5 = 1;
            }
        }
    }
    v13("F");
    v27 = 0;
    for (v1 = 0; v1 < v2; v1++) {
        v27 += v43[v1];
    }
    v12(v27);
    for (v1 = 0; v1 < v2; v1++) {
        if (v43[v1] != 0) {
            v12(v1);
        }
    }
    return v23;
}
