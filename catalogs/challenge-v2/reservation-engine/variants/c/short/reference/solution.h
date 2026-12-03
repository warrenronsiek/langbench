#include <stdio.h>
#include <stdlib.h>
#include <string.h>
char *solve(char *line) {
    long long v25[20000], v0[10000];
    long long token_count = 0, answer_count = 0;
    char *part = strtok(line, " \t\r\n");
    while (part) { v25[token_count++] = atoll(part); part = strtok(NULL, " \t\r\n"); }
    static char output[65536];
    output[0] = 0;
    long long v1 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v12 = 0;
    long long v15 = 0;
    long long v17 = 0;
    long long v21 = 0;
    long long v23[3] = {0};
    long long v22[8] = {0};
    long long v14[8] = {0};
    long long v24[8] = {0};
    long long v6[8] = {0};
    long long v16[24] = {0};
    long long v20[128] = {0};
    long long v26[8] = {0};
    v1 = v25[0];
    v17 = v25[1];
    v12 = v25[2];
    v5 = 3;
    memset(v23, 0, sizeof(v23));
    memset(v22, 0, sizeof(v22));
    memset(v14, 0, sizeof(v14));
    memset(v24, 0, sizeof(v24));
    memset(v6, 0, sizeof(v6));
    memset(v16, 0, sizeof(v16));
    memset(v20, 0, sizeof(v20));
    memset(v26, 0, sizeof(v26));
    for (long long v2 = 0; v2 < v1; v2++) {
        v23[v2] = v25[v5];
        v5 += 1;
    }
    v0[answer_count++] = (v12 + 1);
    for (long long v13 = (-1); v13 < v12; v13++) {
        if ((v13 >= 0)) {
            v10 = v25[v5];
            v11 = v25[(v5 + 1)];
            v4 = v25[(v5 + 2)];
            v9 = v25[(v5 + 3)];
            v15 = v25[(v5 + 4)];
            v7 = v25[(v5 + 5)];
            v5 += 6;
            for (long long v18 = 0; v18 < v17; v18++) {
                if ((((v22[v18] == 1) || (v22[v18] == 2)) && (v6[v18] <= v11))) {
                    if ((v22[v18] == 2)) {
                        for (long long v2 = 0; v2 < v1; v2++) {
                            v23[v2] += v16[((v18 * 3) + v2)];
                        }
                    }
                    v22[v18] = 3;
                }
            }
            if (!(v20[v4] != 0)) {
                v20[v4] = 1;
                if ((v10 == 0)) {
                    for (long long v2 = 0; v2 < v1; v2++) {
                        v23[v2] += v25[(v5 + v2)];
                    }
                }
                if (((v10 == 1) && (v22[v9] == 0))) {
                    v22[v9] = 1;
                    v14[v9] = v15;
                    v24[v9] = v13;
                    v6[v9] = v7;
                    for (long long v2 = 0; v2 < v1; v2++) {
                        v16[((v9 * 3) + v2)] = v25[(v5 + v2)];
                    }
                }
                if (((v10 == 2) && ((v22[v9] == 1) || (v22[v9] == 2)))) {
                    if ((v22[v9] == 2)) {
                        for (long long v2 = 0; v2 < v1; v2++) {
                            v23[v2] += v16[((v9 * 3) + v2)];
                        }
                    }
                    v22[v9] = 4;
                }
                if (((v10 == 3) && (v22[v9] == 2))) {
                    v22[v9] = 5;
                }
            }
            v5 += v1;
            for (long long v18 = 0; v18 < v17; v18++) {
                v26[v18] = 0;
            }
            for (long long v19 = 0; v19 < v17; v19++) {
                v21 = (-1);
                for (long long v3 = 0; v3 < v17; v3++) {
                    if (((v22[v3] == 1) && !(v26[v3] != 0))) {
                        if (((v21 < 0) || (v14[v3] < v14[v21]) || ((v14[v3] == v14[v21]) && (v24[v3] < v24[v21])))) {
                            v21 = v3;
                        }
                    }
                }
                if ((v21 >= 0)) {
                    v26[v21] = 1;
                    v8 = 1;
                    for (long long v2 = 0; v2 < v1; v2++) {
                        if ((v16[((v21 * 3) + v2)] > v23[v2])) {
                            v8 = 0;
                        }
                    }
                    if ((v8 != 0)) {
                        for (long long v2 = 0; v2 < v1; v2++) {
                            v23[v2] -= v16[((v21 * 3) + v2)];
                        }
                        v22[v21] = 2;
                    }
                }
            }
        }
        for (long long v2 = 0; v2 < v1; v2++) {
            v0[answer_count++] = v23[v2];
        }
        for (long long v18 = 0; v18 < v17; v18++) {
            v0[answer_count++] = v22[v18];
        }
    }
    size_t used = 0;
    for (long long index = 0; index < answer_count; index++) used += snprintf(output + used, sizeof(output) - used, "%s%lld", index ? " " : "", v0[index]);
    return output;
}
