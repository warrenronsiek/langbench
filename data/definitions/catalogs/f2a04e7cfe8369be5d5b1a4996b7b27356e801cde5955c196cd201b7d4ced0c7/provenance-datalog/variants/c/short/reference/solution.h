#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v39[131072];
static void v18(const char *text) {
    if (v39[0] != 0) strcat(v39, " ");
    strcat(v39, text);
}
static void v17(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v18(number);
}
static long long number_min(long long v34, long long v48) { return v34 < v48 ? v34 : v48; }
static long long number_max(long long v34, long long v48) { return v34 > v48 ? v34 : v48; }

static char *solve(const char *line) {
    v39[0] = 0;
    long long v68[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v68[token_count++] = strtoll(part, NULL, 10);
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
    long long v12 = 0;
    long long v14 = 0;
    long long v15 = 0;
    long long v16 = 0;
    long long v19 = 0;
    long long v20 = 0;
    long long v21 = 0;
    long long v23 = 0;
    long long v24 = 0;
    long long v25 = 0;
    long long v26 = 0;
    long long v27 = 0;
    long long v28 = 0;
    long long v29 = 0;
    long long v30 = 0;
    long long v31 = 0;
    long long v32 = 0;
    long long v33 = 0;
    long long v34 = 0;
    long long v35 = 0;
    long long v36 = 0;
    long long v40 = 0;
    long long v41 = 0;
    long long v44 = 0;
    long long v45 = 0;
    long long v46 = 0;
    long long v47 = 0;
    long long v48 = 0;
    long long v49 = 0;
    long long v50 = 0;
    long long v54 = 0;
    long long v56 = 0;
    long long v57 = 0;
    long long v58 = 0;
    long long v59 = 0;
    long long v60 = 0;
    long long v61 = 0;
    long long v62 = 0;
    long long v63 = 0;
    long long v64 = 0;
    long long v65 = 0;
    long long v67 = 0;
    long long v22[14] = {0};
    long long v0[14] = {0};
    long long v69[36] = {0};
    long long v52[216] = {0};
    long long v53[216] = {0};
    long long v51[216] = {0};
    long long v55[216] = {0};
    long long v70[3] = {0};
    long long v66[9] = {0};
    long long v42[36] = {0};
    long long v43[123552] = {0};
    long long v13[3432] = {0};
    long long v37[3432] = {0};
    long long v38[16384] = {0};
    v14 = v68[0];
    v41 = v68[1];
    v62 = v68[2];
    v50 = v68[3];
    v8 = v68[4];
    v2 = ((v41 * v14) * v14);
    v9 = 5;
    for (v61 = 0; v61 < v62; v61++) {
        v40 = v68[v9];
        v34 = v68[(v9 + 1)];
        v48 = v68[(v9 + 2)];
        v9 += 3;
        if (v40 >= 0) {
            v0[v61] = 1;
            v22[v61] = ((((v40 * v14) + v34) * v14) + v48);
        }
    }
    v28 = 0;
    for (v49 = 0; v49 < v50; v49++) {
        v30 = v68[v9];
        v29 = v68[(v9 + 1)];
        v31 = v68[(v9 + 2)];
        v4 = v68[(v9 + 3)];
        v9 += 4;
        for (v54 = 0; v54 < (v4 * 3); v54++) {
            v66[v54] = v68[(v9 + v54)];
        }
        v9 += (v4 * 3);
        for (v26 = 0; v26 < v14; v26++) {
            v70[0] = v26;
            for (v60 = 0; v60 < v14; v60++) {
                v70[1] = v60;
                for (v67 = 0; v67 < v14; v67++) {
                    v70[2] = v67;
                    v34 = v29;
                    v48 = v31;
                    if (v34 < 0) {
                        v34 = v70[((-v34) - 1)];
                    }
                    if (v48 < 0) {
                        v48 = v70[((-v48) - 1)];
                    }
                    v52[v28] = ((((v30 * v14) + v34) * v14) + v48);
                    v53[v28] = v4;
                    for (v54 = 0; v54 < v4; v54++) {
                        v40 = v66[(v54 * 3)];
                        v34 = v66[((v54 * 3) + 1)];
                        v48 = v66[((v54 * 3) + 2)];
                        if (v34 < 0) {
                            v34 = v70[((-v34) - 1)];
                        }
                        if (v48 < 0) {
                            v48 = v70[((-v48) - 1)];
                        }
                        v3 = ((((v40 * v14) + v34) * v14) + v48);
                        if (v54 == 0) {
                            v51[v28] = v3;
                        }
                        else {
                            v55[v28] = v3;
                        }
                    }
                    v15 = 0;
                    for (v16 = 0; v16 < v28; v16++) {
                        v19 = 1;
                        if (v52[v16] != v52[v28]) {
                            v19 = 0;
                        }
                        if (v53[v16] != v53[v28]) {
                            v19 = 0;
                        }
                        if ((v4 >= 1) && (v51[v16] != v51[v28])) {
                            v19 = 0;
                        }
                        if ((v4 == 2) && (v55[v16] != v55[v28])) {
                            v19 = 0;
                        }
                        if (v19 != 0) {
                            v15 = 1;
                        }
                    }
                    if (v15 == 0) {
                        v28 += 1;
                    }
                }
            }
        }
    }
    for (v7 = 0; v7 < v8; v7++) {
        v33 = v68[v9];
        v9 += 1;
        if (v33 == 0) {
            v61 = v68[v9];
            v40 = v68[(v9 + 1)];
            v34 = v68[(v9 + 2)];
            v48 = v68[(v9 + 3)];
            v9 += 4;
            v0[v61] = 1;
            v22[v61] = ((((v40 * v14) + v34) * v14) + v48);
            v18("W");
            v17(v61);
        }
        else {
            if (v33 == 1) {
                v61 = v68[v9];
                v9 += 1;
                v0[v61] = 0;
                v18("D");
                v17(v61);
            }
            else {
                for (v1 = 0; v1 < v2; v1++) {
                    v69[v1] = 0;
                }
                for (v61 = 0; v61 < v62; v61++) {
                    if (v0[v61] != 0) {
                        v69[v22[v61]] = 1;
                    }
                }
                v6 = 1;
                while (v6 != 0) {
                    v6 = 0;
                    for (v49 = 0; v49 < v28; v49++) {
                        v56 = 1;
                        if ((v53[v49] >= 1) && (v69[v51[v49]] == 0)) {
                            v56 = 0;
                        }
                        if ((v53[v49] == 2) && (v69[v55[v49]] == 0)) {
                            v56 = 0;
                        }
                        if ((v56 != 0) && (v69[v52[v49]] == 0)) {
                            v69[v52[v49]] = 1;
                            v6 = 1;
                        }
                    }
                }
                if (v33 == 3) {
                    v18("S");
                    v45 = 0;
                    for (v1 = 0; v1 < v2; v1++) {
                        v45 += v69[v1];
                    }
                    v17(v45);
                    for (v1 = 0; v1 < v2; v1++) {
                        if (v69[v1] != 0) {
                            v17(v1);
                        }
                    }
                }
                else {
                    v40 = v68[v9];
                    v34 = v68[(v9 + 1)];
                    v48 = v68[(v9 + 2)];
                    v9 += 3;
                    v44 = ((((v40 * v14) + v34) * v14) + v48);
                    if (v33 == 2) {
                        v18("A");
                        v17(v69[v44]);
                    }
                    else {
                        for (v1 = 0; v1 < v2; v1++) {
                            v42[v1] = 0;
                        }
                        for (v61 = 0; v61 < v62; v61++) {
                            if (v0[v61] != 0) {
                                v65 = v22[v61];
                                v5 = (1 << v61);
                                v27 = 0;
                                for (v20 = 0; v20 < v42[v65]; v20++) {
                                    v21 = v43[((v65 * 3432) + v20)];
                                    if ((v21 & v5) == v21) {
                                        v27 = 1;
                                    }
                                }
                                if (v27 == 0) {
                                    v32 = 0;
                                    for (v20 = 0; v20 < v42[v65]; v20++) {
                                        v21 = v43[((v65 * 3432) + v20)];
                                        if ((v21 & v5) != v5) {
                                            v43[((v65 * 3432) + v32)] = v21;
                                            v32 += 1;
                                        }
                                    }
                                    v43[((v65 * 3432) + v32)] = v5;
                                    v42[v65] = (v32 + 1);
                                    v6 = 1;
                                }
                            }
                        }
                        v6 = 1;
                        while (v6 != 0) {
                            v6 = 0;
                            for (v49 = 0; v49 < v28; v49++) {
                                v65 = v52[v49];
                                if (v53[v49] == 0) {
                                    v5 = 0;
                                    v27 = 0;
                                    for (v20 = 0; v20 < v42[v65]; v20++) {
                                        v21 = v43[((v65 * 3432) + v20)];
                                        if ((v21 & v5) == v21) {
                                            v27 = 1;
                                        }
                                    }
                                    if (v27 == 0) {
                                        v32 = 0;
                                        for (v20 = 0; v20 < v42[v65]; v20++) {
                                            v21 = v43[((v65 * 3432) + v20)];
                                            if ((v21 & v5) != v5) {
                                                v43[((v65 * 3432) + v32)] = v21;
                                                v32 += 1;
                                            }
                                        }
                                        v43[((v65 * 3432) + v32)] = v5;
                                        v42[v65] = (v32 + 1);
                                        v6 = 1;
                                    }
                                }
                                else {
                                    if (v53[v49] == 1) {
                                        v23 = v51[v49];
                                        v24 = v42[v23];
                                        for (v25 = 0; v25 < v24; v25++) {
                                            v5 = v43[((v23 * 3432) + v25)];
                                            v27 = 0;
                                            for (v20 = 0; v20 < v42[v65]; v20++) {
                                                v21 = v43[((v65 * 3432) + v20)];
                                                if ((v21 & v5) == v21) {
                                                    v27 = 1;
                                                }
                                            }
                                            if (v27 == 0) {
                                                v32 = 0;
                                                for (v20 = 0; v20 < v42[v65]; v20++) {
                                                    v21 = v43[((v65 * 3432) + v20)];
                                                    if ((v21 & v5) != v5) {
                                                        v43[((v65 * 3432) + v32)] = v21;
                                                        v32 += 1;
                                                    }
                                                }
                                                v43[((v65 * 3432) + v32)] = v5;
                                                v42[v65] = (v32 + 1);
                                                v6 = 1;
                                            }
                                        }
                                    }
                                    else {
                                        v23 = v51[v49];
                                        v57 = v55[v49];
                                        v24 = v42[v23];
                                        v58 = v42[v57];
                                        for (v25 = 0; v25 < v24; v25++) {
                                            for (v59 = 0; v59 < v58; v59++) {
                                                v5 = (v43[((v23 * 3432) + v25)] | v43[((v57 * 3432) + v59)]);
                                                v27 = 0;
                                                for (v20 = 0; v20 < v42[v65]; v20++) {
                                                    v21 = v43[((v65 * 3432) + v20)];
                                                    if ((v21 & v5) == v21) {
                                                        v27 = 1;
                                                    }
                                                }
                                                if (v27 == 0) {
                                                    v32 = 0;
                                                    for (v20 = 0; v20 < v42[v65]; v20++) {
                                                        v21 = v43[((v65 * 3432) + v20)];
                                                        if ((v21 & v5) != v5) {
                                                            v43[((v65 * 3432) + v32)] = v21;
                                                            v32 += 1;
                                                        }
                                                    }
                                                    v43[((v65 * 3432) + v32)] = v5;
                                                    v42[v65] = (v32 + 1);
                                                    v6 = 1;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        if (v33 == 4) {
                            v46 = v42[v44];
                            for (v47 = 0; v47 < v46; v47++) {
                                v13[v47] = v43[((v44 * 3432) + v47)];
                            }
                            v18("E");
                        }
                        else {
                            v10 = 1;
                            v13[0] = 0;
                            for (v63 = 0; v63 < v42[v44]; v63++) {
                                v64 = v43[((v44 * 3432) + v63)];
                                v36 = 0;
                                for (v11 = 0; v11 < v10; v11++) {
                                    v12 = v13[v11];
                                    if ((v12 & v64) != 0) {
                                        v5 = v12;
                                        v27 = 0;
                                        for (v20 = 0; v20 < v36; v20++) {
                                            v21 = v37[(0 + v20)];
                                            if ((v21 & v5) == v21) {
                                                v27 = 1;
                                            }
                                        }
                                        if (v27 == 0) {
                                            v32 = 0;
                                            for (v20 = 0; v20 < v36; v20++) {
                                                v21 = v37[(0 + v20)];
                                                if ((v21 & v5) != v5) {
                                                    v37[(0 + v32)] = v21;
                                                    v32 += 1;
                                                }
                                            }
                                            v37[(0 + v32)] = v5;
                                            v36 = (v32 + 1);
                                        }
                                    }
                                    else {
                                        for (v61 = 0; v61 < v62; v61++) {
                                            if ((v64 & (1 << v61)) != 0) {
                                                v5 = (v12 | (1 << v61));
                                                v27 = 0;
                                                for (v20 = 0; v20 < v36; v20++) {
                                                    v21 = v37[(0 + v20)];
                                                    if ((v21 & v5) == v21) {
                                                        v27 = 1;
                                                    }
                                                }
                                                if (v27 == 0) {
                                                    v32 = 0;
                                                    for (v20 = 0; v20 < v36; v20++) {
                                                        v21 = v37[(0 + v20)];
                                                        if ((v21 & v5) != v5) {
                                                            v37[(0 + v32)] = v21;
                                                            v32 += 1;
                                                        }
                                                    }
                                                    v37[(0 + v32)] = v5;
                                                    v36 = (v32 + 1);
                                                }
                                            }
                                        }
                                    }
                                }
                                v10 = v36;
                                for (v11 = 0; v11 < v10; v11++) {
                                    v13[v11] = v37[v11];
                                }
                            }
                            v46 = v10;
                            v18("B");
                        }
                        v17(v44);
                        v17(v46);
                        for (v35 = 0; v35 < (1 << v62); v35++) {
                            v38[v35] = 0;
                        }
                        for (v47 = 0; v47 < v46; v47++) {
                            v38[v13[v47]] = 1;
                        }
                        for (v35 = 0; v35 < (1 << v62); v35++) {
                            if (v38[v35] != 0) {
                                v17(v35);
                            }
                        }
                    }
                }
            }
        }
    }
    for (v1 = 0; v1 < v2; v1++) {
        v69[v1] = 0;
    }
    for (v61 = 0; v61 < v62; v61++) {
        if (v0[v61] != 0) {
            v69[v22[v61]] = 1;
        }
    }
    v6 = 1;
    while (v6 != 0) {
        v6 = 0;
        for (v49 = 0; v49 < v28; v49++) {
            v56 = 1;
            if ((v53[v49] >= 1) && (v69[v51[v49]] == 0)) {
                v56 = 0;
            }
            if ((v53[v49] == 2) && (v69[v55[v49]] == 0)) {
                v56 = 0;
            }
            if ((v56 != 0) && (v69[v52[v49]] == 0)) {
                v69[v52[v49]] = 1;
                v6 = 1;
            }
        }
    }
    v18("F");
    v45 = 0;
    for (v1 = 0; v1 < v2; v1++) {
        v45 += v69[v1];
    }
    v17(v45);
    for (v1 = 0; v1 < v2; v1++) {
        if (v69[v1] != 0) {
            v17(v1);
        }
    }
    return v39;
}
