#include <stdio.h>
#include <stdlib.h>
#include <string.h>
char *solve(char *line) {
    long long v20[20000], v2[10000];
    long long token_count = 0, answer_count = 0;
    char *part = strtok(line, " \t\r\n");
    while (part) { v20[token_count++] = atoll(part); part = strtok(NULL, " \t\r\n"); }
    static char output[65536];
    output[0] = 0;
    long long v0 = 0;
    long long v3 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v7 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v13 = 0;
    long long v14 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v18 = 0;
    long long v19 = 0;
    long long v23 = 0;
    long long v1[72] = {0};
    long long v21[72] = {0};
    long long v22[6] = {0};
    v2[answer_count++] = 0;
    v18 = v20[0];
    v11 = v20[1];
    v4 = 2;
    memset(v1, 0, sizeof(v1));
    memset(v21, 0, sizeof(v21));
    memset(v22, 0, sizeof(v22));
    v13 = 0;
    for (long long v12 = 0; v12 < v11; v12++) {
        v9 = v20[v4];
        v17 = v20[(v4 + 1)];
        v4 += 2;
        if ((v9 == 0)) {
            v0 = v20[v4];
            v3 = v20[(v4 + 1)];
            v7 = v20[(v4 + 2)];
            v4 += 3;
            v5 = (((v0 * 8) + v3) - 1);
            v1[((v17 * 24) + v5)] = (v7 + 1);
        }
        if ((v9 == 1)) {
            v14 = v20[v4];
            v4 += 1;
            for (long long v15 = 0; v15 < v14; v15++) {
                v5 = (((v20[v4] * 8) + v20[(v4 + 1)]) - 1);
                v4 += 2;
                v21[((v17 * 24) + v5)] = 1;
            }
        }
        if ((v9 == 2)) {
            v7 = v20[v4];
            v4 += 1;
            for (long long v6 = 0; v6 < 24; v6++) {
                if ((v1[((v17 * 24) + v6)] == (v7 + 1))) {
                    v21[((v17 * 24) + v6)] = 1;
                }
            }
        }
        if ((v9 == 3)) {
            v19 = v20[v4];
            v4 += 1;
            for (long long v6 = 0; v6 < 24; v6++) {
                if ((v1[((v19 * 24) + v6)] != 0)) {
                    v1[((v17 * 24) + v6)] = v1[((v19 * 24) + v6)];
                }
                if ((v21[((v19 * 24) + v6)] != 0)) {
                    v21[((v17 * 24) + v6)] = 1;
                }
            }
        }
        if ((v9 == 4)) {
            v13 += 1;
            v2[answer_count++] = v17;
            v10 = 0;
            v16 = 0;
            for (long long v6 = 0; v6 < 24; v6++) {
                if ((v1[((v17 * 24) + v6)] != 0)) {
                    v10 += 1;
                }
                if ((v21[((v17 * 24) + v6)] != 0)) {
                    v16 += 1;
                }
            }
            v2[answer_count++] = v10;
            for (long long v6 = 0; v6 < 24; v6++) {
                if ((v1[((v17 * 24) + v6)] != 0)) {
                    v2[answer_count++] = (v6 / 8);
                    v2[answer_count++] = ((v6 % 8) + 1);
                    v2[answer_count++] = (v1[((v17 * 24) + v6)] - 1);
                }
            }
            v2[answer_count++] = v16;
            for (long long v6 = 0; v6 < 24; v6++) {
                if ((v21[((v17 * 24) + v6)] != 0)) {
                    v2[answer_count++] = (v6 / 8);
                    v2[answer_count++] = ((v6 % 8) + 1);
                }
            }
            v23 = 0;
            for (long long v8 = 0; v8 < 6; v8++) {
                v22[v8] = 0;
                for (long long v6 = 0; v6 < 24; v6++) {
                    if (((v1[((v17 * 24) + v6)] == (v8 + 1)) && !(v21[((v17 * 24) + v6)] != 0))) {
                        v22[v8] = 1;
                    }
                }
                v23 += v22[v8];
            }
            v2[answer_count++] = v23;
            for (long long v8 = 0; v8 < 6; v8++) {
                if ((v22[v8] != 0)) {
                    v2[answer_count++] = v8;
                }
            }
        }
    }
    v2[0] = v13;
    v2[answer_count++] = v18;
    for (long long v17 = 0; v17 < v18; v17++) {
        v2[answer_count++] = v17;
        v10 = 0;
        v16 = 0;
        for (long long v6 = 0; v6 < 24; v6++) {
            if ((v1[((v17 * 24) + v6)] != 0)) {
                v10 += 1;
            }
            if ((v21[((v17 * 24) + v6)] != 0)) {
                v16 += 1;
            }
        }
        v2[answer_count++] = v10;
        for (long long v6 = 0; v6 < 24; v6++) {
            if ((v1[((v17 * 24) + v6)] != 0)) {
                v2[answer_count++] = (v6 / 8);
                v2[answer_count++] = ((v6 % 8) + 1);
                v2[answer_count++] = (v1[((v17 * 24) + v6)] - 1);
            }
        }
        v2[answer_count++] = v16;
        for (long long v6 = 0; v6 < 24; v6++) {
            if ((v21[((v17 * 24) + v6)] != 0)) {
                v2[answer_count++] = (v6 / 8);
                v2[answer_count++] = ((v6 % 8) + 1);
            }
        }
        v23 = 0;
        for (long long v8 = 0; v8 < 6; v8++) {
            v22[v8] = 0;
            for (long long v6 = 0; v6 < 24; v6++) {
                if (((v1[((v17 * 24) + v6)] == (v8 + 1)) && !(v21[((v17 * 24) + v6)] != 0))) {
                    v22[v8] = 1;
                }
            }
            v23 += v22[v8];
        }
        v2[answer_count++] = v23;
        for (long long v8 = 0; v8 < 6; v8++) {
            if ((v22[v8] != 0)) {
                v2[answer_count++] = v8;
            }
        }
    }
    size_t used = 0;
    for (long long index = 0; index < answer_count; index++) used += snprintf(output + used, sizeof(output) - used, "%s%lld", index ? " " : "", v2[index]);
    return output;
}
