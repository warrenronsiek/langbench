// Workspace index, legacy command protocol (one independent batch per line).
// First token: command count. Remaining records:
// 0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
// 4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
// The implementation below is the definition of existing behavior and receipts.
// Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v60[131072];
static void v35(const char *text) {
    if (v60[0] != 0) strcat(v60, " ");
    strcat(v60, text);
}
static void v34(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v35(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v60[0] = 0;
    long long v82[512] = {0}, v81[512] = {0}, v80[512] = {0};
    long long v15[16384] = {0}, character_count = 0, token_count = 0;
    char input[16384]; strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v81[token_count] = character_count; v80[token_count] = strlen(part);
        for (size_t byte = 0; byte < strlen(part); byte++) v15[character_count++] = (unsigned char)part[byte];
        v82[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v1 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v12 = 0;
    long long v14 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v18 = 0;
    long long v19 = 0;
    long long v21 = 0;
    long long v22 = 0;
    long long v23 = 0;
    long long v26 = 0;
    long long v27 = 0;
    long long v28 = 0;
    long long v29 = 0;
    long long v30 = 0;
    long long v36 = 0;
    long long v37 = 0;
    long long v39 = 0;
    long long v40 = 0;
    long long v41 = 0;
    long long v42 = 0;
    long long v43 = 0;
    long long v44 = 0;
    long long v45 = 0;
    long long v46 = 0;
    long long v47 = 0;
    long long v48 = 0;
    long long v49 = 0;
    long long v51 = 0;
    long long v54 = 0;
    long long v55 = 0;
    long long v56 = 0;
    long long v58 = 0;
    long long v62 = 0;
    long long v65 = 0;
    long long v66 = 0;
    long long v67 = 0;
    long long v68 = 0;
    long long v70 = 0;
    long long v72 = 0;
    long long v73 = 0;
    long long v74 = 0;
    long long v75 = 0;
    long long v76 = 0;
    long long v78 = 0;
    long long v79 = 0;
    long long v83 = 0;
    long long v84 = 0;
    long long v0[12] = {0};
    long long v64[960] = {0};
    long long v63[12] = {0};
    long long v25[12] = {0};
    long long v61[12] = {0};
    long long v31[12] = {0};
    long long v6[12] = {0};
    long long v11[12] = {0};
    long long v32[144] = {0};
    long long v3[320] = {0};
    long long v2[4] = {0};
    long long v10[320] = {0};
    long long v9[4] = {0};
    long long v8[4] = {0};
    long long v7[4] = {0};
    long long v13[12] = {0};
    long long v57[2] = {0};
    long long v52[160] = {0};
    long long v53[2] = {0};
    long long v71[2] = {0};
    long long v38[192] = {0};
    long long v50[192] = {0};
    long long v24[96] = {0};
    long long v69[12] = {0};
    long long v20[12] = {0};
    long long v59[12] = {0};
    long long v85[12] = {0};
    v17 = v82[0];
    v27 = 1;
    v42 = 0;
    v5 = 0;
    v41 = 0;
    v47 = 0;
    for (v18 = 0; v18 < v17; v18++) {
        v45 = v82[v27];
        v27 += 1;
        v56 = 0;
        v4 = 0;
        if (v45 == 0) {
            v57[0] = v27;
            v4 = v82[(v27 + 1)];
            v56 = 1;
            v27 += 2;
        } else {
            if ((v45 == 1) || (v45 == 5) || (v45 == 7)) {
                v57[0] = v27;
                v56 = 1;
                v27 += 1;
            } else {
                if ((v45 == 2) || (v45 == 3) || (v45 == 9)) {
                    v57[0] = v27;
                    v57[1] = (v27 + 1);
                    v56 = 2;
                    v27 += 2;
                } else {
                    if (v45 == 4) {
                        v4 = v82[v27];
                        v57[0] = (v27 + 1);
                        v56 = 1;
                        v27 += 2;
                    }
                }
            }
        }
        v84 = 1;
        for (v55 = 0; v55 < v56; v55++) {
            v79 = v57[v55];
            v68 = v81[v79];
            v67 = v80[v79];
            v39 = 0;
            v66 = 0;
            if (v15[v68] == 64) {
                v1 = (v15[(v68 + 1)] - 48);
                if (v2[v1] == 0) {
                    v84 = 0;
                } else {
                    for (v14 = 0; v14 < v2[v1]; v14++) {
                        v38[v39] = v3[((v1 * 80) + v14)];
                        v39 += 1;
                    }
                }
                v66 = 2;
            }
            for (v14 = v66; v14 < v67; v14++) {
                v38[v39] = v15[(v68 + v14)];
                v39 += 1;
            }
            v51 = 1;
            v50[0] = 47;
            v21 = 0;
            v73 = 0;
            while (v73 < v39) {
                if (v38[v73] == 47) {
                    v73 += 1;
                    continue;
                }
                v23 = v73;
                while ((v73 < v39) && (v38[v73] != 47)) {
                    v73 += 1;
                }
                v22 = (v73 - v23);
                if ((v22 == 1) && (v38[v23] == 46)) {
                    continue;
                }
                if ((v22 == 2) && (v38[v23] == 46) && (v38[(v23 + 1)] == 46)) {
                    if (v21 > 0) {
                        v21 -= 1;
                        v51 = v24[v21];
                    }
                    continue;
                }
                v24[v21] = v51;
                v21 += 1;
                if (v51 > 1) {
                    v50[v51] = 47;
                    v51 += 1;
                }
                for (v14 = v23; v14 < (v23 + v22); v14++) {
                    v50[v51] = v38[v14];
                    v51 += 1;
                }
            }
            if (v51 > 64) {
                v84 = 0;
            } else {
                v53[v55] = v51;
                for (v14 = 0; v14 < v51; v14++) {
                    v52[((v55 * 80) + v14)] = v50[v14];
                }
            }
            v71[v55] = (-1);
            for (v40 = 0; v40 < v41; v40++) {
                v36 = 1;
                if ((v0[v40] == 0) || (v63[v40] != v51)) {
                    v36 = 0;
                } else {
                    for (v14 = 0; v14 < v51; v14++) {
                        if (v64[((v40 * 80) + v14)] != v50[v14]) {
                            v36 = 0;
                        }
                    }
                }
                if (v36 == 1) {
                    v71[v55] = v40;
                }
            }
        }
        for (v40 = 0; v40 < v41; v40++) {
            v13[v40] = 0;
        }
        v48 = 0;
        v49 = (v42 + 1);
        if (v84 == 0) {
            v35("ERR");
            continue;
        }
        v44 = (-1);
        if (v56 > 0) {
            v44 = v71[0];
        }
        if (v45 == 0) {
            v16 = 0;
            if (v53[0] == 1) {
                v16 = 1;
            }
            if (v44 < 0) {
                for (v40 = 0; v40 < v41; v40++) {
                    if (v0[v40] == 1) {
                        v19 = number_min(v53[0], v63[v40]);
                        v36 = 1;
                        for (v14 = 0; v14 < v19; v14++) {
                            if (v52[v14] != v64[((v40 * 80) + v14)]) {
                                v36 = 0;
                            }
                        }
                        if (v36 == 1) {
                            if ((v53[0] < v63[v40]) && (v64[((v40 * 80) + v19)] == 47)) {
                                v16 = 1;
                            }
                            if ((v63[v40] < v53[0]) && (v52[v19] == 47)) {
                                v16 = 1;
                            }
                        }
                    }
                }
            }
            if (v16 == 1) {
                v35("COLLISION");
            } else {
                if ((v44 < 0) && (v41 == 12)) {
                    v35("FULL");
                } else {
                    if ((v44 >= 0) && (v25[v44] == v4)) {
                        v35("NOOP");
                        v34(v44);
                    } else {
                        if (v44 < 0) {
                            v44 = v41;
                            v41 += 1;
                            v0[v44] = 1;
                            v63[v44] = v53[0];
                            for (v14 = 0; v14 < v53[0]; v14++) {
                                v64[((v44 * 80) + v14)] = v52[v14];
                            }
                        }
                        v25[v44] = v4;
                        v61[v44] = v49;
                        v13[v44] = 1;
                        v48 = 1;
                        v35("PUT");
                        v34(v44);
                    }
                }
            }
        } else {
            if (v45 == 1) {
                if (v44 < 0) {
                    v35("MISS");
                } else {
                    v13[v44] = 1;
                    for (v40 = 0; v40 < v41; v40++) {
                        if (v32[((v40 * 12) + v44)] == 1) {
                            v13[v40] = 1;
                            v61[v40] = v49;
                        }
                        v32[((v40 * 12) + v44)] = 0;
                        v32[((v44 * 12) + v40)] = 0;
                    }
                    v0[v44] = 0;
                    v48 = 1;
                    v35("REMOVE");
                    v34(v44);
                }
            } else {
                if ((v45 == 2) || (v45 == 3)) {
                    v29 = v71[1];
                    if ((v44 < 0) || (v29 < 0)) {
                        v35("MISS");
                    } else {
                        v30 = 0;
                        if (v45 == 2) {
                            v30 = 1;
                        }
                        if (v32[((v44 * 12) + v29)] == v30) {
                            v35("NOOP");
                        } else {
                            v32[((v44 * 12) + v29)] = v30;
                            v61[v44] = v49;
                            v13[v44] = 1;
                            v48 = 1;
                            v35("EDGE");
                        }
                        v34(v44);
                        v34(v29);
                    }
                } else {
                    if (v45 == 4) {
                        v36 = 1;
                        if (v2[v4] != v53[0]) {
                            v36 = 0;
                        } else {
                            for (v14 = 0; v14 < v53[0]; v14++) {
                                if (v3[((v4 * 80) + v14)] != v52[v14]) {
                                    v36 = 0;
                                }
                            }
                        }
                        if (v36 == 1) {
                            v35("NOOP");
                        } else {
                            v2[v4] = v53[0];
                            for (v14 = 0; v14 < v53[0]; v14++) {
                                v3[((v4 * 80) + v14)] = v52[v14];
                            }
                            v48 = 1;
                            v35("ALIAS");
                        }
                        v34(v4);
                    } else {
                        if (v45 == 5) {
                            v43 = (-1);
                            for (v76 = 0; v76 < 4; v76++) {
                                v36 = 1;
                                if (v9[v76] != v53[0]) {
                                    v36 = 0;
                                } else {
                                    for (v14 = 0; v14 < v53[0]; v14++) {
                                        if (v10[((v76 * 80) + v14)] != v52[v14]) {
                                            v36 = 0;
                                        }
                                    }
                                }
                                if (v36 == 1) {
                                    v43 = v76;
                                }
                            }
                            v47 += 1;
                            v35("LOOK");
                            if (v43 >= 0) {
                                v34(v8[v43]);
                                v35("HIT");
                            } else {
                                v34(v44);
                                v35("MISS");
                                for (v76 = 0; v76 < 4; v76++) {
                                    if ((v9[v76] == 0) && (v43 < 0)) {
                                        v43 = v76;
                                    }
                                }
                                if (v43 < 0) {
                                    v43 = 0;
                                    for (v76 = 0; v76 < 4; v76++) {
                                        if (v7[v76] < v7[v43]) {
                                            v43 = v76;
                                        }
                                    }
                                }
                                v9[v43] = v53[0];
                                v8[v43] = v44;
                                for (v14 = 0; v14 < v53[0]; v14++) {
                                    v10[((v43 * 80) + v14)] = v52[v14];
                                }
                            }
                            v7[v43] = v47;
                        } else {
                            if (v45 == 6) {
                                v26 = 0;
                                for (v40 = 0; v40 < v41; v40++) {
                                    v85[v40] = 0;
                                    if ((v0[v40] == 1) && (v31[v40] > 0)) {
                                        v26 += 1;
                                    }
                                }
                                v35("DIRTY");
                                v34(v26);
                                for (v78 = 0; v78 < v26; v78++) {
                                    v74 = (-1);
                                    for (v12 = 0; v12 < v41; v12++) {
                                        if ((v0[v12] == 1) && (v31[v12] > 0) && (v85[v12] == 0)) {
                                            if (v74 < 0) {
                                                v74 = v12;
                                            } else {
                                                v46 = 0;
                                                v37 = 1;
                                                v19 = number_min(v63[v12], v63[v74]);
                                                for (v14 = 0; v14 < v19; v14++) {
                                                    if ((v37 == 1) && (v64[((v12 * 80) + v14)] != v64[((v74 * 80) + v14)])) {
                                                        if (v64[((v12 * 80) + v14)] < v64[((v74 * 80) + v14)]) {
                                                            v46 = 1;
                                                        }
                                                        v37 = 0;
                                                    }
                                                }
                                                if ((v37 == 1) && (v63[v12] < v63[v74])) {
                                                    v46 = 1;
                                                }
                                                if ((v31[v12] < v31[v74]) || ((v31[v12] == v31[v74]) && (v46 == 1))) {
                                                    v74 = v12;
                                                }
                                            }
                                        }
                                    }
                                    v85[v74] = 1;
                                    v34(v74);
                                    v34(v31[v74]);
                                    v34(v61[v74]);
                                    if (v60[0] != 0) strcat(v60, " ");
                                    for (v14 = 0; v14 < v63[v74]; v14++) {
                                        { size_t end = strlen(v60); v60[end] = (char)(v64[((v74 * 80) + v14)]); v60[end + 1] = 0; }
                                    }
                                }
                            } else {
                                if (v45 == 7) {
                                    if (v44 < 0) {
                                        v35("MISS");
                                    } else {
                                        for (v40 = 0; v40 < v41; v40++) {
                                            v69[v40] = 0;
                                            v20[v40] = 0;
                                        }
                                        v69[v44] = 1;
                                        for (v65 = 0; v65 < v41; v65++) {
                                            for (v62 = 0; v62 < v41; v62++) {
                                                for (v29 = 0; v29 < v41; v29++) {
                                                    if ((v69[v62] == 1) && (v32[((v62 * 12) + v29)] == 1)) {
                                                        v69[v29] = 1;
                                                    }
                                                }
                                            }
                                        }
                                        v26 = 0;
                                        for (v40 = 0; v40 < v41; v40++) {
                                            v26 += v69[v40];
                                        }
                                        v28 = 0;
                                        v58 = 0;
                                        for (v78 = 0; v78 < v26; v78++) {
                                            v74 = (-1);
                                            for (v12 = 0; v12 < v41; v12++) {
                                                if ((v69[v12] == 1) && (v20[v12] == 0)) {
                                                    v70 = 1;
                                                    for (v29 = 0; v29 < v41; v29++) {
                                                        if ((v32[((v12 * 12) + v29)] == 1) && (v20[v29] == 0)) {
                                                            v70 = 0;
                                                        }
                                                    }
                                                    if (v70 == 1) {
                                                        if (v74 < 0) {
                                                            v74 = v12;
                                                        } else {
                                                            v46 = 0;
                                                            v37 = 1;
                                                            v19 = number_min(v63[v12], v63[v74]);
                                                            for (v14 = 0; v14 < v19; v14++) {
                                                                if ((v37 == 1) && (v64[((v12 * 80) + v14)] != v64[((v74 * 80) + v14)])) {
                                                                    if (v64[((v12 * 80) + v14)] < v64[((v74 * 80) + v14)]) {
                                                                        v46 = 1;
                                                                    }
                                                                    v37 = 0;
                                                                }
                                                            }
                                                            if ((v37 == 1) && (v63[v12] < v63[v74])) {
                                                                v46 = 1;
                                                            }
                                                            if (v46 == 1) {
                                                                v74 = v12;
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                            if (v74 < 0) {
                                                v28 = 1;
                                                break;
                                            }
                                            v59[v58] = v74;
                                            v58 += 1;
                                            v20[v74] = 1;
                                        }
                                        if (v28 == 1) {
                                            v35("CYCLE");
                                        } else {
                                            v26 = 0;
                                            for (v78 = 0; v78 < v58; v78++) {
                                                if (v31[v59[v78]] > 0) {
                                                    v26 += 1;
                                                }
                                            }
                                            v35("BUILD");
                                            v34(v26);
                                            for (v78 = 0; v78 < v58; v78++) {
                                                v40 = v59[v78];
                                                if (v31[v40] > 0) {
                                                    for (v29 = 0; v29 < v41; v29++) {
                                                        v69[v29] = 0;
                                                    }
                                                    v69[v40] = 1;
                                                    for (v65 = 0; v65 < v41; v65++) {
                                                        for (v62 = 0; v62 < v41; v62++) {
                                                            for (v29 = 0; v29 < v41; v29++) {
                                                                if ((v69[v62] == 1) && (v32[((v62 * 12) + v29)] == 1)) {
                                                                    v69[v29] = 1;
                                                                }
                                                            }
                                                        }
                                                    }
                                                    v83 = 0;
                                                    for (v29 = 0; v29 < v41; v29++) {
                                                        if (v69[v29] == 1) {
                                                            v83 += v25[v29];
                                                        }
                                                    }
                                                    v5 += 1;
                                                    v6[v40] = v5;
                                                    v11[v40] = v83;
                                                    v31[v40] = 0;
                                                    v34(v40);
                                                    v34(v5);
                                                    v34(v83);
                                                }
                                            }
                                            v35("TOTAL");
                                            v34(v11[v44]);
                                        }
                                    }
                                } else {
                                    if (v45 == 8) {
                                        v26 = 0;
                                        for (v40 = 0; v40 < v41; v40++) {
                                            if (v0[v40] == 1) {
                                                v26 += 1;
                                            }
                                        }
                                        v35("STATE");
                                        v34(v42);
                                        v34(v5);
                                        v34(v26);
                                        for (v40 = 0; v40 < v41; v40++) {
                                            if (v0[v40] == 1) {
                                                v34(v40);
                                                if (v60[0] != 0) strcat(v60, " ");
                                                for (v14 = 0; v14 < v63[v40]; v14++) {
                                                    { size_t end = strlen(v60); v60[end] = (char)(v64[((v40 * 80) + v14)]); v60[end + 1] = 0; }
                                                }
                                                v34(v25[v40]);
                                                v34(v61[v40]);
                                                v34(v31[v40]);
                                                v34(v6[v40]);
                                                v34(v11[v40]);
                                                v26 = 0;
                                                for (v29 = 0; v29 < v41; v29++) {
                                                    v26 += v32[((v40 * 12) + v29)];
                                                }
                                                v34(v26);
                                                for (v29 = 0; v29 < v41; v29++) {
                                                    if (v32[((v40 * 12) + v29)] == 1) {
                                                        v34(v29);
                                                    }
                                                }
                                            }
                                        }
                                        v26 = 0;
                                        for (v1 = 0; v1 < 4; v1++) {
                                            if (v2[v1] > 0) {
                                                v26 += 1;
                                            }
                                        }
                                        v35("ALIASES");
                                        v34(v26);
                                        for (v1 = 0; v1 < 4; v1++) {
                                            if (v2[v1] > 0) {
                                                v34(v1);
                                                if (v60[0] != 0) strcat(v60, " ");
                                                for (v14 = 0; v14 < v2[v1]; v14++) {
                                                    { size_t end = strlen(v60); v60[end] = (char)(v3[((v1 * 80) + v14)]); v60[end + 1] = 0; }
                                                }
                                            }
                                        }
                                        v26 = 0;
                                        for (v76 = 0; v76 < 4; v76++) {
                                            if (v9[v76] > 0) {
                                                v26 += 1;
                                            }
                                        }
                                        v35("CACHE");
                                        v34(v26);
                                        v54 = 0;
                                        for (v78 = 0; v78 < v26; v78++) {
                                            v75 = (-1);
                                            for (v76 = 0; v76 < 4; v76++) {
                                                if ((v9[v76] > 0) && (v7[v76] > v54)) {
                                                    if ((v75 < 0) || (v7[v76] < v7[v75])) {
                                                        v75 = v76;
                                                    }
                                                }
                                            }
                                            v54 = v7[v75];
                                            if (v60[0] != 0) strcat(v60, " ");
                                            for (v14 = 0; v14 < v9[v75]; v14++) {
                                                { size_t end = strlen(v60); v60[end] = (char)(v10[((v75 * 80) + v14)]); v60[end + 1] = 0; }
                                            }
                                            v34(v8[v75]);
                                        }
                                    } else {
                                        if (v45 == 9) {
                                            if (v44 < 0) {
                                                v35("MISS");
                                            } else {
                                                v72 = 1;
                                                if (v53[0] != v53[1]) {
                                                    v72 = 0;
                                                } else {
                                                    for (v14 = 0; v14 < v53[0]; v14++) {
                                                        if (v52[v14] != v52[(80 + v14)]) {
                                                            v72 = 0;
                                                        }
                                                    }
                                                }
                                                v16 = 0;
                                                if (v53[1] == 1) {
                                                    v16 = 1;
                                                }
                                                for (v40 = 0; v40 < v41; v40++) {
                                                    if ((v0[v40] == 1) && (v40 != v44)) {
                                                        v19 = number_min(v53[1], v63[v40]);
                                                        v36 = 1;
                                                        for (v14 = 0; v14 < v19; v14++) {
                                                            if (v52[(80 + v14)] != v64[((v40 * 80) + v14)]) {
                                                                v36 = 0;
                                                            }
                                                        }
                                                        if (v36 == 1) {
                                                            if (v53[1] == v63[v40]) {
                                                                v16 = 1;
                                                            } else {
                                                                if (v53[1] < v63[v40]) {
                                                                    if (v64[((v40 * 80) + v19)] == 47) {
                                                                        v16 = 1;
                                                                    }
                                                                } else {
                                                                    if (v52[(80 + v19)] == 47) {
                                                                        v16 = 1;
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                                if (v72 == 1) {
                                                    v35("NOOP");
                                                    v34(v44);
                                                } else {
                                                    if (v16 == 1) {
                                                        v35("COLLISION");
                                                    } else {
                                                        v63[v44] = v53[1];
                                                        for (v14 = 0; v14 < v53[1]; v14++) {
                                                            v64[((v44 * 80) + v14)] = v52[(80 + v14)];
                                                        }
                                                        v61[v44] = v49;
                                                        v13[v44] = 1;
                                                        v48 = 1;
                                                        v35("RENAMED");
                                                        v34(v44);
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
        }
        if (v48 == 1) {
            v42 = v49;
            for (v65 = 0; v65 < v41; v65++) {
                for (v62 = 0; v62 < v41; v62++) {
                    for (v29 = 0; v29 < v41; v29++) {
                        if ((v32[((v62 * 12) + v29)] == 1) && (v13[v29] == 1)) {
                            v13[v62] = 1;
                        }
                    }
                }
            }
            for (v40 = 0; v40 < v41; v40++) {
                if ((v0[v40] == 1) && (v13[v40] == 1) && (v31[v40] == 0)) {
                    v31[v40] = v42;
                }
            }
            for (v76 = 0; v76 < 4; v76++) {
                v9[v76] = 0;
            }
        }
    }
    return v60;
}
