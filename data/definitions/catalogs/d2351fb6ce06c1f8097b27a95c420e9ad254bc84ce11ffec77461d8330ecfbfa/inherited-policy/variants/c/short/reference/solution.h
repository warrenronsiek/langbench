#include <stdio.h>
#include <stdlib.h>
#include <string.h>
char *solve(char *line) {
    long long v35[20000], v2[10000];
    long long token_count = 0, answer_count = 0;
    char *part = strtok(line, " \t\r\n");
    while (part) { v35[token_count++] = atoll(part); part = strtok(NULL, " \t\r\n"); }
    static char output[65536];
    output[0] = 0;
    long long v1 = 0;
    long long v3 = 0;
    long long v6 = 0;
    long long v7 = 0;
    long long v9 = 0;
    long long v11 = 0;
    long long v12 = 0;
    long long v14 = 0;
    long long v19 = 0;
    long long v20 = 0;
    long long v21 = 0;
    long long v24 = 0;
    long long v26 = 0;
    long long v27 = 0;
    long long v30 = 0;
    long long v34 = 0;
    long long v36 = 0;
    long long v17[36] = {0};
    long long v25[6] = {0};
    long long v33[12] = {0};
    long long v31[12] = {0};
    long long v29[12] = {0};
    long long v22[12] = {0};
    long long v23[60] = {0};
    long long v0[12] = {0};
    long long v18[6] = {0};
    long long v13[12] = {0};
    long long v8[49] = {0};
    v2[answer_count++] = 0;
    v27 = v35[0];
    v9 = v35[1];
    v30 = v35[2];
    v14 = v35[3];
    v6 = 4;
    memset(v17, 0, sizeof(v17));
    memset(v25, 0, sizeof(v25));
    memset(v33, 0, sizeof(v33));
    memset(v31, 0, sizeof(v31));
    memset(v29, 0, sizeof(v29));
    memset(v22, 0, sizeof(v22));
    memset(v23, 0, sizeof(v23));
    memset(v0, 0, sizeof(v0));
    memset(v18, 0, sizeof(v18));
    memset(v13, 0, sizeof(v13));
    memset(v8, 0, sizeof(v8));
    for (long long v10 = 0; v10 < v9; v10++) {
        v17[((v35[v6] * 6) + v35[(v6 + 1)])] = 1;
        v6 += 2;
    }
    for (long long v32 = 0; v32 < v30; v32++) {
        v33[v32] = v35[v6];
        v31[v32] = v35[(v6 + 1)];
        v29[v32] = v35[(v6 + 2)];
        v22[v32] = v35[(v6 + 3)];
        v0[v32] = 1;
        v6 += 4;
        for (long long v21 = 0; v21 < v22[v32]; v21++) {
            v23[((v32 * 5) + v21)] = v35[v6];
            v6 += 1;
        }
    }
    v24 = 0;
    for (long long v15 = 0; v15 < v14; v15++) {
        v11 = v35[v6];
        v12 = v35[(v6 + 1)];
        v26 = v35[(v6 + 2)];
        v20 = v35[(v6 + 3)];
        v6 += 4;
        for (long long v19 = 0; v19 < v20; v19++) {
            v18[v19] = v35[v6];
            v6 += 1;
        }
        if ((v11 == 0)) {
            v17[((v12 * 6) + v26)] = 1;
        }
        if ((v11 == 1)) {
            v17[((v12 * 6) + v26)] = 0;
        }
        if ((v11 == 2)) {
            v0[v12] = 1;
        }
        if ((v11 == 3)) {
            v0[v12] = 0;
        }
        if ((v11 == 4)) {
            v24 += 1;
            for (long long v28 = 0; v28 < v27; v28++) {
                v25[v28] = ((v28 == v12) ? 1 : 0);
            }
            for (long long v5 = 0; v5 < v27; v5++) {
                for (long long v28 = 0; v28 < v27; v28++) {
                    for (long long v16 = 0; v16 < v27; v16++) {
                        if (((v25[v28] != 0) && (v17[((v28 * 6) + v16)] != 0))) {
                            v25[v16] = 1;
                        }
                    }
                }
            }
            v1 = 0;
            v7 = 0;
            v36 = 0;
            for (long long v32 = 0; v32 < v30; v32++) {
                v13[v32] = 0;
                if (((v0[v32] != 0) && (v25[v33[v32]] != 0) && ((v29[v32] == v26) || (v29[v32] == 3)))) {
                    for (long long v4 = 0; v4 < 49; v4++) {
                        v8[v4] = 0;
                    }
                    v21 = v22[v32];
                    while ((v21 >= 0)) {
                        v19 = v20;
                        while ((v19 >= 0)) {
                            v3 = ((v21 * 7) + v19);
                            if ((v21 == v22[v32])) {
                                v8[v3] = ((v19 == v20) ? 1 : 0);
                            }
                            else {
                                v34 = v23[((v32 * 5) + v21)];
                                if ((v34 == 5)) {
                                    v8[v3] = (((v8[(((v21 + 1) * 7) + v19)] != 0) || ((v19 < v20) && (v8[(v3 + 1)] != 0))) ? 1 : 0);
                                }
                                else {
                                    v8[v3] = (((v19 < v20) && ((v34 == 4) || (v34 == v18[v19])) && (v8[((((v21 + 1) * 7) + v19) + 1)] != 0)) ? 1 : 0);
                                }
                            }
                            v19 -= 1;
                        }
                        v21 -= 1;
                    }
                    if ((v8[0] != 0)) {
                        v13[v32] = 1;
                        v36 += 1;
                        if ((v31[v32] == 1)) {
                            v1 = 1;
                        }
                        else {
                            v7 = 1;
                        }
                    }
                }
            }
            v2[answer_count++] = (((v1 != 0) && !(v7 != 0)) ? 1 : 0);
            v2[answer_count++] = v36;
            for (long long v32 = 0; v32 < v30; v32++) {
                if ((v13[v32] != 0)) {
                    v2[answer_count++] = v32;
                }
            }
        }
    }
    v2[0] = v24;
    size_t used = 0;
    for (long long index = 0; index < answer_count; index++) used += snprintf(output + used, sizeof(output) - used, "%s%lld", index ? " " : "", v2[index]);
    return output;
}
