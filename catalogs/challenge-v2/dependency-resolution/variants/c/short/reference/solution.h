#include <stdio.h>
#include <stdlib.h>
#include <string.h>
char *solve(char *line) {
    long long v41[20000], v0[10000];
    long long token_count = 0, answer_count = 0;
    char *part = strtok(line, " \t\r\n");
    while (part) { v41[token_count++] = atoll(part); part = strtok(NULL, " \t\r\n"); }
    static char output[65536];
    output[0] = 0;
    long long v2 = 0;
    long long v7 = 0;
    long long v9 = 0;
    long long v12 = 0;
    long long v13 = 0;
    long long v15 = 0;
    long long v16 = 0;
    long long v20 = 0;
    long long v21 = 0;
    long long v25 = 0;
    long long v29 = 0;
    long long v37 = 0;
    long long v38 = 0;
    long long v39 = 0;
    long long v40 = 0;
    long long v42 = 0;
    long long v14[6] = {0};
    long long v28[6] = {0};
    long long v26[6] = {0};
    long long v34[30] = {0};
    long long v36[30] = {0};
    long long v32[30] = {0};
    long long v35[30] = {0};
    long long v33[30] = {0};
    long long v30[30] = {0};
    long long v1[6] = {0};
    long long v24[6] = {0};
    long long v11[36] = {0};
    long long v4[6] = {0};
    long long v18[6] = {0};
    v21 = v41[0];
    v25 = v41[1];
    v29 = v41[2];
    v7 = 3;
    memset(v14, 0, sizeof(v14));
    memset(v28, 0, sizeof(v28));
    memset(v26, 0, sizeof(v26));
    memset(v34, 0, sizeof(v34));
    memset(v36, 0, sizeof(v36));
    memset(v32, 0, sizeof(v32));
    memset(v35, 0, sizeof(v35));
    memset(v33, 0, sizeof(v33));
    memset(v30, 0, sizeof(v30));
    memset(v1, 0, sizeof(v1));
    memset(v24, 0, sizeof(v24));
    memset(v11, 0, sizeof(v11));
    memset(v4, 0, sizeof(v4));
    memset(v18, 0, sizeof(v18));
    for (long long v22 = 0; v22 < v21; v22++) {
        v14[v22] = v41[v7];
        v26[v22] = 3;
        v7 += 1;
    }
    for (long long v27 = 0; v27 < v25; v27++) {
        v20 = v41[v7];
        v28[v20] = (v28[v20] > v41[(v7 + 1)] ? v28[v20] : v41[(v7 + 1)]);
        v26[v20] = (v26[v20] < v41[(v7 + 2)] ? v26[v20] : v41[(v7 + 2)]);
        v7 += 3;
    }
    for (long long v31 = 0; v31 < v29; v31++) {
        v34[v31] = v41[v7];
        v36[v31] = v41[(v7 + 1)];
        v32[v31] = v41[(v7 + 2)];
        v35[v31] = v41[(v7 + 3)];
        v33[v31] = v41[(v7 + 4)];
        v30[v31] = v41[(v7 + 5)];
        v7 += 6;
    }
    for (long long v22 = 0; v22 < v21; v22++) {
        v1[v22] = (-1);
    }
    v9 = 0;
    v12 = 0;
    while ((v9 >= 0)) {
        v15 = (v1[v9] + 1);
        while ((v15 <= 3)) {
            if (((v15 == 0) || ((v14[v9] & (1 << (v15 - 1))) != 0))) {
                break;
            }
            v15 += 1;
        }
        if ((v15 > 3)) {
            v1[v9] = (-1);
            v9 -= 1;
            continue;
        }
        v1[v9] = v15;
        v42 = 1;
        for (long long v22 = 0; v22 < (v9 + 1); v22++) {
            if (((v28[v22] > 0) && ((v1[v22] < v28[v22]) || (v1[v22] > v26[v22])))) {
                v42 = 0;
            }
        }
        for (long long v31 = 0; v31 < v29; v31++) {
            v39 = v34[v31];
            v40 = v35[v31];
            if (((v39 <= v9) && (v40 <= v9) && (v1[v39] == v36[v31]))) {
                v13 = (((v33[v31] <= v1[v40]) && (v1[v40] <= v30[v31])) ? 1 : 0);
                if ((((v32[v31] == 0) && !(v13 != 0)) || ((v32[v31] == 1) && (v13 != 0)))) {
                    v42 = 0;
                }
            }
        }
        if (!(v42 != 0)) {
            continue;
        }
        if (((v9 + 1) < v21)) {
            v9 += 1;
            v1[v9] = (-1);
            continue;
        }
        for (long long v22 = 0; v22 < v21; v22++) {
            v24[v22] = ((v28[v22] > 0) ? 1 : 0);
            v4[v22] = 0;
        }
        for (long long v10 = 0; v10 < 36; v10++) {
            v11[v10] = 0;
        }
        for (long long v31 = 0; v31 < v29; v31++) {
            v39 = v34[v31];
            v40 = v35[v31];
            if (((v1[v39] == v36[v31]) && (v32[v31] == 0))) {
                v11[((v40 * 6) + v39)] = 1;
            }
        }
        for (long long v6 = 0; v6 < v21; v6++) {
            for (long long v8 = 0; v8 < v21; v8++) {
                for (long long v19 = 0; v19 < v21; v19++) {
                    if (((v24[v19] != 0) && (v11[((v8 * 6) + v19)] != 0))) {
                        v24[v8] = 1;
                    }
                }
            }
        }
        v38 = 0;
        for (long long v22 = 0; v22 < v21; v22++) {
            if ((v1[v22] > 0)) {
                v38 += 1;
                if (!(v24[v22] != 0)) {
                    v42 = 0;
                }
            }
        }
        v16 = 0;
        for (long long v3 = 0; v3 < v38; v3++) {
            v37 = (-1);
            for (long long v5 = 0; v5 < v21; v5++) {
                if (((v1[v5] > 0) && !(v4[v5] != 0))) {
                    v2 = 1;
                    for (long long v23 = 0; v23 < v21; v23++) {
                        if (((v11[((v23 * 6) + v5)] != 0) && !(v4[v23] != 0))) {
                            v2 = 0;
                        }
                    }
                    if (((v2 != 0) && (v37 < 0))) {
                        v37 = v5;
                    }
                }
            }
            if ((v37 < 0)) {
                v42 = 0;
            }
            else {
                v4[v37] = 1;
                v18[v16] = v37;
                v16 += 1;
            }
        }
        if ((v42 != 0)) {
            v12 = 1;
            v0[answer_count++] = 1;
            for (long long v22 = 0; v22 < v21; v22++) {
                v0[answer_count++] = v1[v22];
            }
            v0[answer_count++] = v16;
            for (long long v17 = 0; v17 < v16; v17++) {
                v0[answer_count++] = v18[v17];
            }
            break;
        }
    }
    if (!(v12 != 0)) {
        v0[answer_count++] = 0;
    }
    size_t used = 0;
    for (long long index = 0; index < answer_count; index++) used += snprintf(output + used, sizeof(output) - used, "%s%lld", index ? " " : "", v0[index]);
    return output;
}
