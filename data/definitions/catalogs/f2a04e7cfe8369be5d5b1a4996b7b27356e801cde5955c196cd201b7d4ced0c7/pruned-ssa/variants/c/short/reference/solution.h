#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v43[131072];
static void v16(const char *text) {
    if (v43[0] != 0) strcat(v43, " ");
    strcat(v43, text);
}
static void v15(long long v66) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", v66);
    v16(number);
}
static long long number_min(long long v31, long long v56) { return v31 < v56 ? v31 : v56; }
static long long number_max(long long v31, long long v56) { return v31 > v56 ? v31 : v56; }

static char *solve(const char *line) {
    v43[0] = 0;
    long long v62[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v62[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v0 = 0;
    long long v1 = 0;
    long long v2 = 0;
    long long v3 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v7 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v12 = 0;
    long long v18 = 0;
    long long v21 = 0;
    long long v22 = 0;
    long long v23 = 0;
    long long v24 = 0;
    long long v27 = 0;
    long long v29 = 0;
    long long v30 = 0;
    long long v31 = 0;
    long long v36 = 0;
    long long v37 = 0;
    long long v38 = 0;
    long long v39 = 0;
    long long v40 = 0;
    long long v41 = 0;
    long long v42 = 0;
    long long v44 = 0;
    long long v46 = 0;
    long long v48 = 0;
    long long v49 = 0;
    long long v51 = 0;
    long long v52 = 0;
    long long v54 = 0;
    long long v56 = 0;
    long long v57 = 0;
    long long v60 = 0;
    long long v61 = 0;
    long long v63 = 0;
    long long v64 = 0;
    long long v66 = 0;
    long long v67 = 0;
    long long v68 = 0;
    long long v69 = 0;
    long long v58[8] = {0};
    long long v59[16] = {0};
    long long v25[8] = {0};
    long long v13[24] = {0};
    long long v65[24] = {0};
    long long v50[8] = {0};
    long long v14[8] = {0};
    long long v19[8] = {0};
    long long v20[8] = {0};
    long long v35[8] = {0};
    long long v34[8] = {0};
    long long v32[8] = {0};
    long long v33[8] = {0};
    long long v47[32] = {0};
    long long v45[32] = {0};
    long long v17[32] = {0};
    long long v8[4] = {0};
    long long v26[24] = {0};
    long long v53[96] = {0};
    long long v70[8] = {0};
    long long v55[512] = {0};
    long long v28[512] = {0};
    long long v6[1024] = {0};
    v38 = v62[0];
    v2 = v62[1];
    v68 = v62[2];
    v9 = 3;
    for (v1 = 0; v1 < v2; v1++) {
        v58[v1] = v62[v9];
        v9 += 1;
        for (v57 = 0; v57 < v58[v1]; v57++) {
            v59[((v1 * 2) + v57)] = v62[v9];
            v9 += 1;
        }
        v25[v1] = v62[v9];
        v9 += 1;
        for (v22 = 0; v22 < v25[v1]; v22++) {
            v11 = v62[v9];
            v64 = v62[(v9 + 1)];
            v9 += 2;
            v13[((v1 * 3) + v22)] = v11;
            v65[((v1 * 3) + v22)] = v64;
            v35[v1] = (v35[v1] | (v64 & (~v34[v1])));
            if (v11 >= 0) {
                v34[v1] = (v34[v1] | (1 << v11));
            }
        }
    }
    v50[0] = 1;
    for (v29 = 0; v29 < v2; v29++) {
        for (v1 = 0; v1 < v2; v1++) {
            if (v50[v1] == 1) {
                for (v57 = 0; v57 < v58[v1]; v57++) {
                    v50[v59[((v1 * 2) + v57)]] = 1;
                }
            }
        }
    }
    v51 = 0;
    for (v1 = 0; v1 < v2; v1++) {
        if (v50[v1] == 1) {
            v51 = (v51 | (1 << v1));
        }
    }
    for (v1 = 0; v1 < v2; v1++) {
        v14[v1] = v51;
        if (v50[v1] == 0) {
            v14[v1] = 0;
        }
    }
    v14[0] = 1;
    v4 = 1;
    while (v4 == 1) {
        v4 = 0;
        for (v1 = 1; v1 < v2; v1++) {
            if (v50[v1] == 1) {
                v27 = v51;
                for (v48 = 0; v48 < v2; v48++) {
                    if (v50[v48] == 1) {
                        for (v57 = 0; v57 < v58[v48]; v57++) {
                            if (v59[((v48 * 2) + v57)] == v1) {
                                v27 = (v27 & v14[v48]);
                            }
                        }
                    }
                }
                v63 = (v27 | (1 << v1));
                if (v63 != v14[v1]) {
                    v14[v1] = v63;
                    v4 = 1;
                }
            }
        }
    }
    for (v1 = 0; v1 < v2; v1++) {
        v20[v1] = (-2);
        if (v50[v1] == 1) {
            v20[v1] = (-1);
            for (v3 = 0; v3 < v2; v3++) {
                if ((v3 != v1) && ((v14[v1] & (1 << v3)) != 0)) {
                    v10 = 1;
                    for (v40 = 0; v40 < v2; v40++) {
                        if ((v40 != v1) && (v40 != v3) && ((v14[v1] & (1 << v40)) != 0) && ((v14[v40] & (1 << v3)) != 0)) {
                            v10 = 0;
                        }
                    }
                    if (v10 == 1) {
                        v20[v1] = v3;
                    }
                }
            }
            for (v61 = 0; v61 < v2; v61++) {
                if ((v50[v61] == 1) && ((v61 == v1) || ((v14[v61] & (1 << v1)) == 0))) {
                    for (v48 = 0; v48 < v2; v48++) {
                        if ((v50[v48] == 1) && ((v14[v48] & (1 << v1)) != 0)) {
                            for (v57 = 0; v57 < v58[v48]; v57++) {
                                if (v59[((v48 * 2) + v57)] == v61) {
                                    v19[v1] = (v19[v1] | (1 << v61));
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    v4 = 1;
    while (v4 == 1) {
        v4 = 0;
        for (v1 = 0; v1 < v2; v1++) {
            if (v50[v1] == 1) {
                v42 = 0;
                for (v57 = 0; v57 < v58[v1]; v57++) {
                    v42 = (v42 | v32[v59[((v1 * 2) + v57)]]);
                }
                v21 = (v35[v1] | (v42 & (~v34[v1])));
                if ((v21 != v32[v1]) || (v42 != v33[v1])) {
                    v4 = 1;
                    v32[v1] = v21;
                    v33[v1] = v42;
                }
            }
        }
    }
    v15(v2);
    v15(v51);
    for (v1 = 0; v1 < v2; v1++) {
        v15(v1);
        v15(v20[v1]);
        v15(v14[v1]);
        v15(v19[v1]);
        v15(v32[v1]);
        v15(v33[v1]);
    }
    if (v38 == 0) {
        return v43;
    }
    for (v54 = 0; v54 < 512; v54++) {
        v55[v54] = v54;
    }
    for (v67 = 0; v67 < v68; v67++) {
        v12 = 1;
        for (v1 = 0; v1 < v2; v1++) {
            if ((v50[v1] == 1) && ((v34[v1] & (1 << v67)) != 0)) {
                v12 = (v12 | (1 << v1));
            }
        }
        v4 = 1;
        while (v4 == 1) {
            v4 = 0;
            for (v1 = 0; v1 < v2; v1++) {
                if ((v12 & (1 << v1)) != 0) {
                    for (v61 = 0; v61 < v2; v61++) {
                        v0 = ((v61 * 4) + v67);
                        if (((v19[v1] & (1 << v61)) != 0) && ((v32[v61] & (1 << v67)) != 0) && (v47[v0] == 0)) {
                            v47[v0] = 1;
                            v12 = (v12 | (1 << v61));
                            v4 = 1;
                        }
                    }
                }
            }
        }
    }
    v1 = 0;
    while (v1 >= 0) {
        if (v70[v1] == 0) {
            v70[v1] = 1;
            for (v67 = 0; v67 < v68; v67++) {
                v0 = ((v1 * 4) + v67);
                v66 = (v67 * 128);
                if (v20[v1] >= 0) {
                    v66 = v17[((v20[v1] * 4) + v67)];
                }
                if (v47[v0] == 1) {
                    v8[v67] += 1;
                    v66 = ((v67 * 128) + v8[v67]);
                    v45[v0] = v66;
                    v28[v66] = 1;
                }
                v17[v0] = v66;
            }
            for (v22 = 0; v22 < v25[v1]; v22++) {
                v24 = ((v1 * 3) + v22);
                for (v67 = 0; v67 < v68; v67++) {
                    v53[((v24 * 4) + v67)] = v17[((v1 * 4) + v67)];
                }
                v11 = v13[v24];
                v26[v24] = (-1);
                if (v11 >= 0) {
                    v8[v11] += 1;
                    v66 = ((v11 * 128) + v8[v11]);
                    v26[v24] = v66;
                    v17[((v1 * 4) + v11)] = v66;
                }
            }
        }
        v5 = (-1);
        for (v3 = 0; v3 < v2; v3++) {
            if ((v20[v3] == v1) && (v70[v3] == 0) && (v5 == (-1))) {
                v5 = v3;
            }
        }
        if (v5 >= 0) {
            v1 = v5;
        }
        else {
            v1 = v20[v1];
        }
    }
    v7 = 0;
    for (v1 = 0; v1 < v2; v1++) {
        if (v50[v1] == 1) {
            for (v22 = 0; v22 < v25[v1]; v22++) {
                v24 = ((v1 * 3) + v22);
                v11 = v13[v24];
                if (v11 >= 0) {
                    if (v65[v24] == (1 << v11)) {
                        v7 += 1;
                        v55[v26[v24]] = v53[((v24 * 4) + v11)];
                    }
                }
            }
        }
    }
    for (v29 = 0; v29 < 32; v29++) {
        for (v54 = 0; v54 < 512; v54++) {
            v55[v54] = v55[v55[v54]];
        }
    }
    v4 = 1;
    while (v4 == 1) {
        v4 = 0;
        for (v0 = 0; v0 < 1024; v0++) {
            v6[v0] = 0;
        }
        for (v1 = 0; v1 < v2; v1++) {
            for (v67 = 0; v67 < v68; v67++) {
                v0 = ((v1 * 4) + v67);
                v69 = v45[v0];
                if ((v47[v0] == 1) && (v55[v69] == v69)) {
                    v6[((v0 * 32) + v0)] = 1;
                    for (v48 = 0; v48 < v2; v48++) {
                        if (v50[v48] == 1) {
                            for (v57 = 0; v57 < v58[v48]; v57++) {
                                if (v59[((v48 * 2) + v57)] == v1) {
                                    v66 = v17[((v48 * 4) + v67)];
                                    v66 = v55[v66];
                                    for (v40 = 0; v40 < v2; v40++) {
                                        v41 = ((v40 * 4) + v67);
                                        if ((v47[v41] == 1) && (v45[v41] == v66) && (v55[v66] == v66)) {
                                            v6[((v0 * 32) + v41)] = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        for (v46 = 0; v46 < 32; v46++) {
            for (v31 = 0; v31 < 32; v31++) {
                if (v6[((v31 * 32) + v46)] == 1) {
                    for (v56 = 0; v56 < 32; v56++) {
                        if (v6[((v46 * 32) + v56)] == 1) {
                            v6[((v31 * 32) + v56)] = 1;
                        }
                    }
                }
            }
        }
        for (v1 = 0; v1 < v2; v1++) {
            for (v67 = 0; v67 < v68; v67++) {
                v0 = ((v1 * 4) + v67);
                v69 = v45[v0];
                if ((v47[v0] == 1) && (v55[v69] == v69)) {
                    v18 = (-1);
                    v39 = 0;
                    for (v36 = 0; v36 < v2; v36++) {
                        v37 = ((v36 * 4) + v67);
                        if ((v6[((v0 * 32) + v37)] == 1) && (v6[((v37 * 32) + v0)] == 1)) {
                            for (v48 = 0; v48 < v2; v48++) {
                                if (v50[v48] == 1) {
                                    for (v57 = 0; v57 < v58[v48]; v57++) {
                                        if (v59[((v48 * 2) + v57)] == v36) {
                                            v66 = v55[v17[((v48 * 4) + v67)]];
                                            v23 = 0;
                                            for (v40 = 0; v40 < v2; v40++) {
                                                v41 = ((v40 * 4) + v67);
                                                if ((v47[v41] == 1) && (v45[v41] == v66) && (v6[((v0 * 32) + v41)] == 1) && (v6[((v41 * 32) + v0)] == 1)) {
                                                    v23 = 1;
                                                }
                                            }
                                            if (v23 == 0) {
                                                if (v18 == (-1)) {
                                                    v18 = v66;
                                                }
                                                else {
                                                    if (v18 != v66) {
                                                        v39 = 1;
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if ((v18 >= 0) && (v39 == 0)) {
                        for (v36 = 0; v36 < v2; v36++) {
                            v37 = ((v36 * 4) + v67);
                            if ((v6[((v0 * 32) + v37)] == 1) && (v6[((v37 * 32) + v0)] == 1)) {
                                v55[v45[v37]] = v18;
                            }
                        }
                        v4 = 1;
                    }
                }
            }
        }
        for (v29 = 0; v29 < 32; v29++) {
            for (v54 = 0; v54 < 512; v54++) {
                v55[v54] = v55[v55[v54]];
            }
        }
    }
    v44 = 0;
    v60 = 0;
    for (v0 = 0; v0 < 32; v0++) {
        if (v47[v0] == 1) {
            v44 += 1;
            if (v55[v45[v0]] == v45[v0]) {
                v60 += 1;
            }
        }
    }
    v15(777);
    v15(v44);
    for (v1 = 0; v1 < v2; v1++) {
        for (v67 = 0; v67 < v68; v67++) {
            v0 = ((v1 * 4) + v67);
            if (v47[v0] == 1) {
                v15(v1);
                v15(v67);
                v15(v45[v0]);
                v15(v55[v45[v0]]);
            }
        }
    }
    v15(v7);
    for (v1 = 0; v1 < v2; v1++) {
        if (v50[v1] == 1) {
            for (v22 = 0; v22 < v25[v1]; v22++) {
                v24 = ((v1 * 3) + v22);
                v11 = v13[v24];
                if (v11 >= 0) {
                    if (v65[v24] == (1 << v11)) {
                        v15(v1);
                        v15(v22);
                        v15(v26[v24]);
                        v15(v55[v26[v24]]);
                    }
                }
            }
        }
    }
    v15(v60);
    for (v1 = 0; v1 < v2; v1++) {
        for (v67 = 0; v67 < v68; v67++) {
            v0 = ((v1 * 4) + v67);
            v69 = v45[v0];
            if ((v47[v0] == 1) && (v55[v69] == v69)) {
                v49 = 0;
                for (v48 = 0; v48 < v2; v48++) {
                    if (v50[v48] == 1) {
                        for (v57 = 0; v57 < v58[v48]; v57++) {
                            if (v59[((v48 * 2) + v57)] == v1) {
                                v49 += 1;
                            }
                        }
                    }
                }
                v15(v1);
                v15(v67);
                v15(v69);
                v15(v49);
                for (v48 = 0; v48 < v2; v48++) {
                    if (v50[v48] == 1) {
                        for (v57 = 0; v57 < v58[v48]; v57++) {
                            if (v59[((v48 * 2) + v57)] == v1) {
                                v15(v48);
                                v15(v57);
                                v15(v55[v17[((v48 * 4) + v67)]]);
                            }
                        }
                    }
                }
            }
        }
    }
    v30 = 0;
    for (v1 = 0; v1 < v2; v1++) {
        if (v50[v1] == 1) {
            v30 += v25[v1];
        }
    }
    v15(v30);
    for (v1 = 0; v1 < v2; v1++) {
        if (v50[v1] == 1) {
            for (v22 = 0; v22 < v25[v1]; v22++) {
                v24 = ((v1 * 3) + v22);
                v52 = 0;
                for (v67 = 0; v67 < v68; v67++) {
                    if ((v65[v24] & (1 << v67)) != 0) {
                        v52 += 1;
                    }
                }
                v15(v1);
                v15(v22);
                v15(v26[v24]);
                v15(v52);
                for (v67 = 0; v67 < v68; v67++) {
                    if ((v65[v24] & (1 << v67)) != 0) {
                        v15(v67);
                        v15(v55[v53[((v24 * 4) + v67)]]);
                    }
                }
            }
        }
    }
    v15(888);
    for (v67 = 0; v67 < v68; v67++) {
        v15(v8[v67]);
    }
    return v43;
}
