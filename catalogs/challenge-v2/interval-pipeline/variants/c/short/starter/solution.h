#include <stdio.h>
#include <stdlib.h>
#include <string.h>
char *solve(char *line) {
    long long v67[20000], v0[10000];
    long long token_count = 0, answer_count = 0;
    char *part = strtok(line, " \t\r\n");
    while (part) { v67[token_count++] = atoll(part); part = strtok(NULL, " \t\r\n"); }
    static char output[65536];
    output[0] = 0;
    long long v1 = 0;
    long long v2 = 0;
    long long v3 = 0;
    long long v5 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v13 = 0;
    long long v14 = 0;
    long long v15 = 0;
    long long v23 = 0;
    long long v24 = 0;
    long long v32 = 0;
    long long v55 = 0;
    long long v56 = 0;
    long long v61 = 0;
    long long v66 = 0;
    long long v60[8] = {0};
    long long v58[8] = {0};
    long long v47[6] = {0};
    long long v45[6] = {0};
    long long v48[6] = {0};
    long long v65[5] = {0};
    long long v63[5] = {0};
    long long v4[14] = {0};
    long long v39[2048] = {0};
    long long v37[2048] = {0};
    long long v36[2] = {0};
    long long v17[1024] = {0};
    long long v16[1024] = {0};
    v11 = v67[0];
    v61 = v67[1];
    v32 = v67[2];
    v8 = 3;
    memset(v60, 0, sizeof(v60));
    memset(v58, 0, sizeof(v58));
    memset(v47, 0, sizeof(v47));
    memset(v45, 0, sizeof(v45));
    memset(v48, 0, sizeof(v48));
    memset(v65, 0, sizeof(v65));
    memset(v63, 0, sizeof(v63));
    memset(v4, 0, sizeof(v4));
    memset(v39, 0, sizeof(v39));
    memset(v37, 0, sizeof(v37));
    memset(v36, 0, sizeof(v36));
    memset(v17, 0, sizeof(v17));
    memset(v16, 0, sizeof(v16));
    for (long long v59 = 0; v59 < v11; v59++) {
        v60[v59] = v67[v8];
        v58[v59] = v67[(v8 + 1)];
        v8 += 2;
    }
    v9 = 0;
    for (long long v62 = 0; v62 < v61; v62++) {
        v7 = v67[v8];
        v8 += 1;
        if ((v62 == 0)) {
            v9 = v7;
        }
        for (long long v46 = 0; v46 < v7; v46++) {
            if ((v62 == 0)) {
                v47[v46] = v67[v8];
                v45[v46] = v67[(v8 + 1)];
                v48[v46] = v67[(v8 + 2)];
            }
            v8 += 3;
        }
    }
    for (long long v64 = 0; v64 < v32; v64++) {
        v65[v64] = v67[v8];
        v63[v64] = v67[(v8 + 1)];
        v8 += 2;
    }
    for (long long v59 = 0; v59 < v11; v59++) {
        v13 = v60[v59];
        v10 = v58[v59];
        v5 = 2;
        v4[0] = v13;
        v4[1] = v10;
        for (long long v46 = 0; v46 < v9; v46++) {
            if (((v13 < v47[v46]) && (v47[v46] < v10))) {
                v4[v5] = v47[v46];
                v5 += 1;
            }
            if (((v13 < v45[v46]) && (v45[v46] < v10))) {
                v4[v5] = v45[v46];
                v5 += 1;
            }
        }
        for (long long v57 = 0; v57 < v5; v57++) {
            for (long long v6 = 0; v6 < (v5 - 1); v6++) {
                if ((v4[v6] > v4[(v6 + 1)])) {
                    v66 = v4[v6];
                    v4[v6] = v4[(v6 + 1)];
                    v4[(v6 + 1)] = v66;
                }
            }
        }
        for (long long v6 = 0; v6 < (v5 - 1); v6++) {
            v2 = v4[v6];
            v1 = v4[(v6 + 1)];
            if ((v2 < v1)) {
                v55 = 0;
                v14 = 0;
                for (long long v46 = 0; v46 < v9; v46++) {
                    if ((!(v14 != 0) && (v47[v46] <= v2) && (v2 < v45[v46]))) {
                        v55 = v48[v46];
                        v14 = 1;
                    }
                }
                v56 = v36[0];
                v39[v56] = (v2 + v55);
                v37[v56] = (v1 + v55);
                v36[0] += 1;
                for (long long v64 = 0; v64 < v32; v64++) {
                    v24 = (v2 > (v65[v64] - v55) ? v2 : (v65[v64] - v55));
                    v23 = (v1 < (v63[v64] - v55) ? v1 : (v63[v64] - v55));
                    if ((v24 < v23)) {
                        v56 = (1024 + v36[1]);
                        v39[v56] = v24;
                        v37[v56] = v23;
                        v36[1] += 1;
                    }
                }
            }
        }
    }
    for (long long v31 = 0; v31 < 2; v31++) {
        v3 = (v31 * 1024);
        v7 = v36[v31];
        for (long long v57 = 0; v57 < v7; v57++) {
            for (long long v38 = 0; v38 < (v7 - 1); v38++) {
                v56 = (v3 + v38);
                if (((v39[v56] > v39[(v56 + 1)]) || ((v39[v56] == v39[(v56 + 1)]) && (v37[v56] > v37[(v56 + 1)])))) {
                    v66 = v39[v56];
                    v39[v56] = v39[(v56 + 1)];
                    v39[(v56 + 1)] = v66;
                    v66 = v37[v56];
                    v37[v56] = v37[(v56 + 1)];
                    v37[(v56 + 1)] = v66;
                }
            }
        }
        v15 = 0;
        if ((v7 > 0)) {
            v13 = v39[v3];
            v10 = v37[v3];
            for (long long v38 = 1; v38 < v7; v38++) {
                v56 = (v3 + v38);
                if ((v39[v56] <= v10)) {
                    v10 = (v10 > v37[v56] ? v10 : v37[v56]);
                }
                else {
                    v17[v15] = v13;
                    v16[v15] = v10;
                    v15 += 1;
                    v13 = v39[v56];
                    v10 = v37[v56];
                }
            }
            v17[v15] = v13;
            v16[v15] = v10;
            v15 += 1;
        }
        v0[answer_count++] = v15;
        for (long long v38 = 0; v38 < v15; v38++) {
            v0[answer_count++] = v17[v38];
            v0[answer_count++] = v16[v38];
        }
    }
    size_t used = 0;
    for (long long index = 0; index < answer_count; index++) used += snprintf(output + used, sizeof(output) - used, "%s%lld", index ? " " : "", v0[index]);
    return output;
}
