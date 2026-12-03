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
    long long v3 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v13 = 0;
    long long v15 = 0;
    long long v18 = 0;
    long long v22 = 0;
    long long v23 = 0;
    long long v24 = 0;
    long long v25 = 0;
    long long v26 = 0;
    long long v27 = 0;
    long long v32 = 0;
    long long v40 = 0;
    long long v50 = 0;
    long long v55 = 0;
    long long v56 = 0;
    long long v61 = 0;
    long long v66 = 0;
    long long v54[2048] = {0};
    long long v51[2048] = {0};
    long long v53[2048] = {0};
    long long v21[2048] = {0};
    long long v19[2048] = {0};
    long long v20[2048] = {0};
    long long v30[2048] = {0};
    long long v28[2048] = {0};
    long long v42[2048] = {0};
    long long v41[2048] = {0};
    long long v43[4] = {0};
    long long v49[24] = {0};
    long long v44[24] = {0};
    long long v48[24] = {0};
    long long v35[5] = {0};
    long long v33[5] = {0};
    long long v39[16384] = {0};
    long long v37[16384] = {0};
    long long v36[2] = {0};
    long long v17[8192] = {0};
    long long v16[8192] = {0};
    v11 = v67[0];
    v61 = v67[1];
    v32 = v67[2];
    v8 = 3;
    memset(v54, 0, sizeof(v54));
    memset(v51, 0, sizeof(v51));
    memset(v53, 0, sizeof(v53));
    memset(v21, 0, sizeof(v21));
    memset(v19, 0, sizeof(v19));
    memset(v20, 0, sizeof(v20));
    memset(v30, 0, sizeof(v30));
    memset(v28, 0, sizeof(v28));
    memset(v42, 0, sizeof(v42));
    memset(v41, 0, sizeof(v41));
    memset(v43, 0, sizeof(v43));
    memset(v49, 0, sizeof(v49));
    memset(v44, 0, sizeof(v44));
    memset(v48, 0, sizeof(v48));
    memset(v35, 0, sizeof(v35));
    memset(v33, 0, sizeof(v33));
    memset(v39, 0, sizeof(v39));
    memset(v37, 0, sizeof(v37));
    memset(v36, 0, sizeof(v36));
    memset(v17, 0, sizeof(v17));
    memset(v16, 0, sizeof(v16));
    v50 = 0;
    for (long long v12 = 0; v12 < v11; v12++) {
        v13 = v67[v8];
        v10 = v67[(v8 + 1)];
        v8 += 2;
        if ((v13 < v10)) {
            v54[v50] = v13;
            v51[v50] = v10;
            v50 += 1;
        }
    }
    for (long long v62 = 0; v62 < v61; v62++) {
        v43[v62] = v67[v8];
        v8 += 1;
        for (long long v46 = 0; v46 < v43[v62]; v46++) {
            v56 = ((v62 * 6) + v46);
            v49[v56] = v67[v8];
            v44[v56] = v67[(v8 + 1)];
            v48[v56] = v67[(v8 + 2)];
            v8 += 3;
        }
    }
    for (long long v34 = 0; v34 < v32; v34++) {
        v35[v34] = v67[v8];
        v33[v34] = v67[(v8 + 1)];
        v8 += 2;
    }
    for (long long v62 = 0; v62 < v61; v62++) {
        v18 = 0;
        for (long long v52 = 0; v52 < v50; v52++) {
            v22 = v53[v52];
            v30[0] = v54[v52];
            v28[0] = v51[v52];
            v27 = 1;
            for (long long v46 = 0; v46 < v43[v62]; v46++) {
                v56 = ((v62 * 6) + v46);
                v40 = 0;
                for (long long v29 = 0; v29 < v27; v29++) {
                    v13 = v30[v29];
                    v10 = v28[v29];
                    v26 = (v13 > (v49[v56] - v22) ? v13 : (v49[v56] - v22));
                    v25 = (v10 < (v44[v56] - v22) ? v10 : (v44[v56] - v22));
                    if ((v26 < v25)) {
                        v21[v18] = v26;
                        v19[v18] = v25;
                        v20[v18] = (v22 + v48[v56]);
                        v18 += 1;
                        if ((v13 < v26)) {
                            v42[v40] = v13;
                            v41[v40] = v26;
                            v40 += 1;
                        }
                        if ((v25 < v10)) {
                            v42[v40] = v25;
                            v41[v40] = v10;
                            v40 += 1;
                        }
                    }
                    else {
                        v42[v40] = v13;
                        v41[v40] = v10;
                        v40 += 1;
                    }
                }
                v27 = v40;
                for (long long v29 = 0; v29 < v27; v29++) {
                    v30[v29] = v42[v29];
                    v28[v29] = v41[v29];
                }
            }
            for (long long v29 = 0; v29 < v27; v29++) {
                v21[v18] = v30[v29];
                v19[v18] = v28[v29];
                v20[v18] = v22;
                v18 += 1;
            }
        }
        v50 = v18;
        for (long long v52 = 0; v52 < v50; v52++) {
            v54[v52] = v21[v52];
            v51[v52] = v19[v52];
            v53[v52] = v20[v52];
        }
    }
    for (long long v52 = 0; v52 < v50; v52++) {
        v13 = v54[v52];
        v10 = v51[v52];
        v55 = v53[v52];
        v56 = v36[0];
        v39[v56] = (v13 + v55);
        v37[v56] = (v10 + v55);
        v36[0] += 1;
        for (long long v34 = 0; v34 < v32; v34++) {
            v24 = (v13 > (v35[v34] - v55) ? v13 : (v35[v34] - v55));
            v23 = (v10 < (v33[v34] - v55) ? v10 : (v33[v34] - v55));
            if ((v24 < v23)) {
                v56 = (8192 + v36[1]);
                v39[v56] = v24;
                v37[v56] = v23;
                v36[1] += 1;
            }
        }
    }
    for (long long v31 = 0; v31 < 2; v31++) {
        v3 = (v31 * 8192);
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
