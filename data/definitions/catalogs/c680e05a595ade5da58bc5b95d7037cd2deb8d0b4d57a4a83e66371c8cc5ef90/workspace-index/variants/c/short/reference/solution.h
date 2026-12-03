// Workspace index, legacy command protocol (one independent batch per line).
// First token: command count. Remaining records:
// 0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
// 4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
// The implementation below is the definition of existing behavior and receipts.
// Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v69[131072];
static void v40(const char *text) {
    if (v69[0] != 0) strcat(v69, " ");
    strcat(v69, text);
}
static void v39(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v40(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v69[0] = 0;
    long long v91[512] = {0}, v90[512] = {0}, v89[512] = {0};
    long long v19[16384] = {0}, character_count = 0, token_count = 0;
    char input[16384]; strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v90[token_count] = character_count; v89[token_count] = strlen(part);
        for (size_t byte = 0; byte < strlen(part); byte++) v19[character_count++] = (unsigned char)part[byte];
        v91[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v1 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v12 = 0;
    long long v18 = 0;
    long long v20 = 0;
    long long v21 = 0;
    long long v22 = 0;
    long long v23 = 0;
    long long v25 = 0;
    long long v26 = 0;
    long long v27 = 0;
    long long v30 = 0;
    long long v31 = 0;
    long long v32 = 0;
    long long v33 = 0;
    long long v34 = 0;
    long long v35 = 0;
    long long v41 = 0;
    long long v42 = 0;
    long long v44 = 0;
    long long v45 = 0;
    long long v46 = 0;
    long long v47 = 0;
    long long v48 = 0;
    long long v49 = 0;
    long long v50 = 0;
    long long v51 = 0;
    long long v52 = 0;
    long long v53 = 0;
    long long v54 = 0;
    long long v56 = 0;
    long long v57 = 0;
    long long v59 = 0;
    long long v62 = 0;
    long long v63 = 0;
    long long v64 = 0;
    long long v66 = 0;
    long long v68 = 0;
    long long v71 = 0;
    long long v74 = 0;
    long long v75 = 0;
    long long v76 = 0;
    long long v77 = 0;
    long long v79 = 0;
    long long v81 = 0;
    long long v82 = 0;
    long long v83 = 0;
    long long v84 = 0;
    long long v85 = 0;
    long long v87 = 0;
    long long v88 = 0;
    long long v92 = 0;
    long long v93 = 0;
    long long v94 = 0;
    long long v0[12] = {0};
    long long v73[960] = {0};
    long long v72[12] = {0};
    long long v29[12] = {0};
    long long v70[12] = {0};
    long long v36[12] = {0};
    long long v6[12] = {0};
    long long v11[12] = {0};
    long long v37[144] = {0};
    long long v3[320] = {0};
    long long v2[4] = {0};
    long long v10[320] = {0};
    long long v9[4] = {0};
    long long v8[4] = {0};
    long long v7[4] = {0};
    long long v17[12] = {0};
    long long v65[2] = {0};
    long long v60[160] = {0};
    long long v61[2] = {0};
    long long v80[2] = {0};
    long long v43[192] = {0};
    long long v58[192] = {0};
    long long v28[96] = {0};
    long long v78[12] = {0};
    long long v24[12] = {0};
    long long v67[12] = {0};
    long long v95[12] = {0};
    long long v16[960] = {0};
    long long v15[12] = {0};
    long long v55[12] = {0};
    long long v14[320] = {0};
    long long v13[4] = {0};
    v21 = v91[0];
    v31 = 1;
    v47 = 0;
    v5 = 0;
    v46 = 0;
    v53 = 0;
    for (v22 = 0; v22 < v21; v22++) {
        v51 = v91[v31];
        v31 += 1;
        v64 = 0;
        v4 = 0;
        if (v51 == 0) {
            v65[0] = v31;
            v4 = v91[(v31 + 1)];
            v64 = 1;
            v31 += 2;
        } else {
            if ((v51 == 1) || (v51 == 5) || (v51 == 7)) {
                v65[0] = v31;
                v64 = 1;
                v31 += 1;
            } else {
                if ((v51 == 2) || (v51 == 3) || (v51 == 9)) {
                    v65[0] = v31;
                    v65[1] = (v31 + 1);
                    v64 = 2;
                    v31 += 2;
                } else {
                    if (v51 == 4) {
                        v4 = v91[v31];
                        v65[0] = (v31 + 1);
                        v64 = 1;
                        v31 += 2;
                    }
                }
            }
        }
        v94 = 1;
        for (v63 = 0; v63 < v64; v63++) {
            v88 = v65[v63];
            v77 = v90[v88];
            v76 = v89[v88];
            v44 = 0;
            v75 = 0;
            if (v19[v77] == 64) {
                v1 = (v19[(v77 + 1)] - 48);
                if (v2[v1] == 0) {
                    v94 = 0;
                } else {
                    for (v18 = 0; v18 < v2[v1]; v18++) {
                        v43[v44] = v3[((v1 * 80) + v18)];
                        v44 += 1;
                    }
                }
                v75 = 2;
            }
            for (v18 = v75; v18 < v76; v18++) {
                v43[v44] = v19[(v77 + v18)];
                v44 += 1;
            }
            v59 = 1;
            v58[0] = 47;
            v25 = 0;
            v82 = 0;
            while (v82 < v44) {
                if (v43[v82] == 47) {
                    v82 += 1;
                    continue;
                }
                v27 = v82;
                while ((v82 < v44) && (v43[v82] != 47)) {
                    v82 += 1;
                }
                v26 = (v82 - v27);
                if ((v26 == 1) && (v43[v27] == 46)) {
                    continue;
                }
                if ((v26 == 2) && (v43[v27] == 46) && (v43[(v27 + 1)] == 46)) {
                    if (v25 > 0) {
                        v25 -= 1;
                        v59 = v28[v25];
                    }
                    continue;
                }
                v28[v25] = v59;
                v25 += 1;
                if (v59 > 1) {
                    v58[v59] = 47;
                    v59 += 1;
                }
                for (v18 = v27; v18 < (v27 + v26); v18++) {
                    v58[v59] = v43[v18];
                    v59 += 1;
                }
            }
            if (v59 > 64) {
                v94 = 0;
            } else {
                v61[v63] = v59;
                for (v18 = 0; v18 < v59; v18++) {
                    v60[((v63 * 80) + v18)] = v58[v18];
                }
            }
            v80[v63] = (-1);
            for (v45 = 0; v45 < v46; v45++) {
                v41 = 1;
                if ((v0[v45] == 0) || (v72[v45] != v59)) {
                    v41 = 0;
                } else {
                    for (v18 = 0; v18 < v59; v18++) {
                        if (v73[((v45 * 80) + v18)] != v58[v18]) {
                            v41 = 0;
                        }
                    }
                }
                if (v41 == 1) {
                    v80[v63] = v45;
                }
            }
        }
        for (v45 = 0; v45 < v46; v45++) {
            v17[v45] = 0;
        }
        v56 = 0;
        v57 = (v47 + 1);
        if (v94 == 0) {
            v40("ERR");
            continue;
        }
        v49 = (-1);
        if (v64 > 0) {
            v49 = v80[0];
        }
        if (v51 == 0) {
            v20 = 0;
            if (v61[0] == 1) {
                v20 = 1;
            }
            if (v49 < 0) {
                for (v45 = 0; v45 < v46; v45++) {
                    if (v0[v45] == 1) {
                        v23 = number_min(v61[0], v72[v45]);
                        v41 = 1;
                        for (v18 = 0; v18 < v23; v18++) {
                            if (v60[v18] != v73[((v45 * 80) + v18)]) {
                                v41 = 0;
                            }
                        }
                        if (v41 == 1) {
                            if ((v61[0] < v72[v45]) && (v73[((v45 * 80) + v23)] == 47)) {
                                v20 = 1;
                            }
                            if ((v72[v45] < v61[0]) && (v60[v23] == 47)) {
                                v20 = 1;
                            }
                        }
                    }
                }
            }
            if (v20 == 1) {
                v40("COLLISION");
            } else {
                if ((v49 < 0) && (v46 == 12)) {
                    v40("FULL");
                } else {
                    if ((v49 >= 0) && (v29[v49] == v4)) {
                        v40("NOOP");
                        v39(v49);
                    } else {
                        if (v49 < 0) {
                            v49 = v46;
                            v46 += 1;
                            v0[v49] = 1;
                            v72[v49] = v61[0];
                            for (v18 = 0; v18 < v61[0]; v18++) {
                                v73[((v49 * 80) + v18)] = v60[v18];
                            }
                        }
                        v29[v49] = v4;
                        v70[v49] = v57;
                        v17[v49] = 1;
                        v56 = 1;
                        v40("PUT");
                        v39(v49);
                    }
                }
            }
        } else {
            if (v51 == 1) {
                if (v49 < 0) {
                    v40("MISS");
                } else {
                    v17[v49] = 1;
                    for (v45 = 0; v45 < v46; v45++) {
                        if (v37[((v45 * 12) + v49)] == 1) {
                            v17[v45] = 1;
                            v70[v45] = v57;
                        }
                        v37[((v45 * 12) + v49)] = 0;
                        v37[((v49 * 12) + v45)] = 0;
                    }
                    v0[v49] = 0;
                    v56 = 1;
                    v40("REMOVE");
                    v39(v49);
                }
            } else {
                if ((v51 == 2) || (v51 == 3)) {
                    v33 = v80[1];
                    if ((v49 < 0) || (v33 < 0)) {
                        v40("MISS");
                    } else {
                        v35 = 0;
                        if (v51 == 2) {
                            v35 = 1;
                        }
                        if (v37[((v49 * 12) + v33)] == v35) {
                            v40("NOOP");
                        } else {
                            v37[((v49 * 12) + v33)] = v35;
                            v70[v49] = v57;
                            v17[v49] = 1;
                            v56 = 1;
                            v40("EDGE");
                        }
                        v39(v49);
                        v39(v33);
                    }
                } else {
                    if (v51 == 4) {
                        v41 = 1;
                        if (v2[v4] != v61[0]) {
                            v41 = 0;
                        } else {
                            for (v18 = 0; v18 < v61[0]; v18++) {
                                if (v3[((v4 * 80) + v18)] != v60[v18]) {
                                    v41 = 0;
                                }
                            }
                        }
                        if (v41 == 1) {
                            v40("NOOP");
                        } else {
                            v2[v4] = v61[0];
                            for (v18 = 0; v18 < v61[0]; v18++) {
                                v3[((v4 * 80) + v18)] = v60[v18];
                            }
                            v56 = 1;
                            v40("ALIAS");
                        }
                        v39(v4);
                    } else {
                        if (v51 == 5) {
                            v48 = (-1);
                            for (v85 = 0; v85 < 4; v85++) {
                                v41 = 1;
                                if (v9[v85] != v61[0]) {
                                    v41 = 0;
                                } else {
                                    for (v18 = 0; v18 < v61[0]; v18++) {
                                        if (v10[((v85 * 80) + v18)] != v60[v18]) {
                                            v41 = 0;
                                        }
                                    }
                                }
                                if (v41 == 1) {
                                    v48 = v85;
                                }
                            }
                            v53 += 1;
                            v40("LOOK");
                            if (v48 >= 0) {
                                v39(v8[v48]);
                                v40("HIT");
                            } else {
                                v39(v49);
                                v40("MISS");
                                for (v85 = 0; v85 < 4; v85++) {
                                    if ((v9[v85] == 0) && (v48 < 0)) {
                                        v48 = v85;
                                    }
                                }
                                if (v48 < 0) {
                                    v48 = 0;
                                    for (v85 = 0; v85 < 4; v85++) {
                                        if (v7[v85] < v7[v48]) {
                                            v48 = v85;
                                        }
                                    }
                                }
                                v9[v48] = v61[0];
                                v8[v48] = v49;
                                for (v18 = 0; v18 < v61[0]; v18++) {
                                    v10[((v48 * 80) + v18)] = v60[v18];
                                }
                            }
                            v7[v48] = v53;
                        } else {
                            if (v51 == 6) {
                                v30 = 0;
                                for (v45 = 0; v45 < v46; v45++) {
                                    v95[v45] = 0;
                                    if ((v0[v45] == 1) && (v36[v45] > 0)) {
                                        v30 += 1;
                                    }
                                }
                                v40("DIRTY");
                                v39(v30);
                                for (v87 = 0; v87 < v30; v87++) {
                                    v83 = (-1);
                                    for (v12 = 0; v12 < v46; v12++) {
                                        if ((v0[v12] == 1) && (v36[v12] > 0) && (v95[v12] == 0)) {
                                            if (v83 < 0) {
                                                v83 = v12;
                                            } else {
                                                v52 = 0;
                                                v42 = 1;
                                                v23 = number_min(v72[v12], v72[v83]);
                                                for (v18 = 0; v18 < v23; v18++) {
                                                    if ((v42 == 1) && (v73[((v12 * 80) + v18)] != v73[((v83 * 80) + v18)])) {
                                                        if (v73[((v12 * 80) + v18)] < v73[((v83 * 80) + v18)]) {
                                                            v52 = 1;
                                                        }
                                                        v42 = 0;
                                                    }
                                                }
                                                if ((v42 == 1) && (v72[v12] < v72[v83])) {
                                                    v52 = 1;
                                                }
                                                if ((v36[v12] < v36[v83]) || ((v36[v12] == v36[v83]) && (v52 == 1))) {
                                                    v83 = v12;
                                                }
                                            }
                                        }
                                    }
                                    v95[v83] = 1;
                                    v39(v83);
                                    v39(v36[v83]);
                                    v39(v70[v83]);
                                    if (v69[0] != 0) strcat(v69, " ");
                                    for (v18 = 0; v18 < v72[v83]; v18++) {
                                        { size_t end = strlen(v69); v69[end] = (char)(v73[((v83 * 80) + v18)]); v69[end + 1] = 0; }
                                    }
                                }
                            } else {
                                if (v51 == 7) {
                                    if (v49 < 0) {
                                        v40("MISS");
                                    } else {
                                        for (v45 = 0; v45 < v46; v45++) {
                                            v78[v45] = 0;
                                            v24[v45] = 0;
                                        }
                                        v78[v49] = 1;
                                        for (v74 = 0; v74 < v46; v74++) {
                                            for (v71 = 0; v71 < v46; v71++) {
                                                for (v33 = 0; v33 < v46; v33++) {
                                                    if ((v78[v71] == 1) && (v37[((v71 * 12) + v33)] == 1)) {
                                                        v78[v33] = 1;
                                                    }
                                                }
                                            }
                                        }
                                        v30 = 0;
                                        for (v45 = 0; v45 < v46; v45++) {
                                            v30 += v78[v45];
                                        }
                                        v32 = 0;
                                        v66 = 0;
                                        for (v87 = 0; v87 < v30; v87++) {
                                            v83 = (-1);
                                            for (v12 = 0; v12 < v46; v12++) {
                                                if ((v78[v12] == 1) && (v24[v12] == 0)) {
                                                    v79 = 1;
                                                    for (v33 = 0; v33 < v46; v33++) {
                                                        if ((v37[((v12 * 12) + v33)] == 1) && (v24[v33] == 0)) {
                                                            v79 = 0;
                                                        }
                                                    }
                                                    if (v79 == 1) {
                                                        if (v83 < 0) {
                                                            v83 = v12;
                                                        } else {
                                                            v52 = 0;
                                                            v42 = 1;
                                                            v23 = number_min(v72[v12], v72[v83]);
                                                            for (v18 = 0; v18 < v23; v18++) {
                                                                if ((v42 == 1) && (v73[((v12 * 80) + v18)] != v73[((v83 * 80) + v18)])) {
                                                                    if (v73[((v12 * 80) + v18)] < v73[((v83 * 80) + v18)]) {
                                                                        v52 = 1;
                                                                    }
                                                                    v42 = 0;
                                                                }
                                                            }
                                                            if ((v42 == 1) && (v72[v12] < v72[v83])) {
                                                                v52 = 1;
                                                            }
                                                            if (v52 == 1) {
                                                                v83 = v12;
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                            if (v83 < 0) {
                                                v32 = 1;
                                                break;
                                            }
                                            v67[v66] = v83;
                                            v66 += 1;
                                            v24[v83] = 1;
                                        }
                                        if (v32 == 1) {
                                            v40("CYCLE");
                                        } else {
                                            v30 = 0;
                                            for (v87 = 0; v87 < v66; v87++) {
                                                if (v36[v67[v87]] > 0) {
                                                    v30 += 1;
                                                }
                                            }
                                            v40("BUILD");
                                            v39(v30);
                                            for (v87 = 0; v87 < v66; v87++) {
                                                v45 = v67[v87];
                                                if (v36[v45] > 0) {
                                                    for (v33 = 0; v33 < v46; v33++) {
                                                        v78[v33] = 0;
                                                    }
                                                    v78[v45] = 1;
                                                    for (v74 = 0; v74 < v46; v74++) {
                                                        for (v71 = 0; v71 < v46; v71++) {
                                                            for (v33 = 0; v33 < v46; v33++) {
                                                                if ((v78[v71] == 1) && (v37[((v71 * 12) + v33)] == 1)) {
                                                                    v78[v33] = 1;
                                                                }
                                                            }
                                                        }
                                                    }
                                                    v93 = 0;
                                                    for (v33 = 0; v33 < v46; v33++) {
                                                        if (v78[v33] == 1) {
                                                            v93 += v29[v33];
                                                        }
                                                    }
                                                    v5 += 1;
                                                    v6[v45] = v5;
                                                    v11[v45] = v93;
                                                    v36[v45] = 0;
                                                    v39(v45);
                                                    v39(v5);
                                                    v39(v93);
                                                }
                                            }
                                            v40("TOTAL");
                                            v39(v11[v49]);
                                        }
                                    }
                                } else {
                                    if (v51 == 8) {
                                        v30 = 0;
                                        for (v45 = 0; v45 < v46; v45++) {
                                            if (v0[v45] == 1) {
                                                v30 += 1;
                                            }
                                        }
                                        v40("STATE");
                                        v39(v47);
                                        v39(v5);
                                        v39(v30);
                                        for (v45 = 0; v45 < v46; v45++) {
                                            if (v0[v45] == 1) {
                                                v39(v45);
                                                if (v69[0] != 0) strcat(v69, " ");
                                                for (v18 = 0; v18 < v72[v45]; v18++) {
                                                    { size_t end = strlen(v69); v69[end] = (char)(v73[((v45 * 80) + v18)]); v69[end + 1] = 0; }
                                                }
                                                v39(v29[v45]);
                                                v39(v70[v45]);
                                                v39(v36[v45]);
                                                v39(v6[v45]);
                                                v39(v11[v45]);
                                                v30 = 0;
                                                for (v33 = 0; v33 < v46; v33++) {
                                                    v30 += v37[((v45 * 12) + v33)];
                                                }
                                                v39(v30);
                                                for (v33 = 0; v33 < v46; v33++) {
                                                    if (v37[((v45 * 12) + v33)] == 1) {
                                                        v39(v33);
                                                    }
                                                }
                                            }
                                        }
                                        v30 = 0;
                                        for (v1 = 0; v1 < 4; v1++) {
                                            if (v2[v1] > 0) {
                                                v30 += 1;
                                            }
                                        }
                                        v40("ALIASES");
                                        v39(v30);
                                        for (v1 = 0; v1 < 4; v1++) {
                                            if (v2[v1] > 0) {
                                                v39(v1);
                                                if (v69[0] != 0) strcat(v69, " ");
                                                for (v18 = 0; v18 < v2[v1]; v18++) {
                                                    { size_t end = strlen(v69); v69[end] = (char)(v3[((v1 * 80) + v18)]); v69[end + 1] = 0; }
                                                }
                                            }
                                        }
                                        v30 = 0;
                                        for (v85 = 0; v85 < 4; v85++) {
                                            if (v9[v85] > 0) {
                                                v30 += 1;
                                            }
                                        }
                                        v40("CACHE");
                                        v39(v30);
                                        v62 = 0;
                                        for (v87 = 0; v87 < v30; v87++) {
                                            v84 = (-1);
                                            for (v85 = 0; v85 < 4; v85++) {
                                                if ((v9[v85] > 0) && (v7[v85] > v62)) {
                                                    if ((v84 < 0) || (v7[v85] < v7[v84])) {
                                                        v84 = v85;
                                                    }
                                                }
                                            }
                                            v62 = v7[v84];
                                            if (v69[0] != 0) strcat(v69, " ");
                                            for (v18 = 0; v18 < v9[v84]; v18++) {
                                                { size_t end = strlen(v69); v69[end] = (char)(v10[((v84 * 80) + v18)]); v69[end + 1] = 0; }
                                            }
                                            v39(v8[v84]);
                                        }
                                    } else {
                                        if (v51 == 9) {
                                            if (v49 >= 0) {
                                                v81 = 1;
                                                if (v61[0] != v61[1]) {
                                                    v81 = 0;
                                                } else {
                                                    for (v18 = 0; v18 < v61[0]; v18++) {
                                                        if (v60[v18] != v60[(80 + v18)]) {
                                                            v81 = 0;
                                                        }
                                                    }
                                                }
                                                v20 = 0;
                                                if (v61[1] == 1) {
                                                    v20 = 1;
                                                }
                                                for (v45 = 0; v45 < v46; v45++) {
                                                    if ((v0[v45] == 1) && (v45 != v49)) {
                                                        v23 = number_min(v61[1], v72[v45]);
                                                        v41 = 1;
                                                        for (v18 = 0; v18 < v23; v18++) {
                                                            if (v60[(80 + v18)] != v73[((v45 * 80) + v18)]) {
                                                                v41 = 0;
                                                            }
                                                        }
                                                        if (v41 == 1) {
                                                            if (v61[1] == v72[v45]) {
                                                                v20 = 1;
                                                            } else {
                                                                if (v61[1] < v72[v45]) {
                                                                    if (v73[((v45 * 80) + v23)] == 47) {
                                                                        v20 = 1;
                                                                    }
                                                                } else {
                                                                    if (v60[(80 + v23)] == 47) {
                                                                        v20 = 1;
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                                if (v81 == 1) {
                                                    v40("NOOP");
                                                    v39(v49);
                                                } else {
                                                    if (v20 == 1) {
                                                        v40("COLLISION");
                                                    } else {
                                                        v72[v49] = v61[1];
                                                        for (v18 = 0; v18 < v61[1]; v18++) {
                                                            v73[((v49 * 80) + v18)] = v60[(80 + v18)];
                                                        }
                                                        v70[v49] = v57;
                                                        v17[v49] = 1;
                                                        v56 = 1;
                                                        v40("RENAMED");
                                                        v39(v49);
                                                    }
                                                }
                                            } else {
                                                v54 = 0;
                                                for (v45 = 0; v45 < v46; v45++) {
                                                    v55[v45] = 0;
                                                    if ((v0[v45] == 1) && (v72[v45] > v61[0])) {
                                                        v50 = 1;
                                                        for (v18 = 0; v18 < v61[0]; v18++) {
                                                            if (v73[((v45 * 80) + v18)] != v60[v18]) {
                                                                v50 = 0;
                                                            }
                                                        }
                                                        if (v73[((v45 * 80) + v61[0])] != 47) {
                                                            v50 = 0;
                                                        }
                                                        if (v50 == 1) {
                                                            v55[v45] = 1;
                                                            v54 += 1;
                                                        }
                                                    }
                                                }
                                                v81 = 1;
                                                v34 = 0;
                                                if (v61[0] != v61[1]) {
                                                    v81 = 0;
                                                }
                                                for (v18 = 0; v18 < number_min(v61[0], v61[1]); v18++) {
                                                    if (v60[v18] != v60[(80 + v18)]) {
                                                        v81 = 0;
                                                    }
                                                }
                                                if (v61[1] > v61[0]) {
                                                    v34 = 1;
                                                    for (v18 = 0; v18 < v61[0]; v18++) {
                                                        if (v60[v18] != v60[(80 + v18)]) {
                                                            v34 = 0;
                                                        }
                                                    }
                                                    if (v60[(80 + v61[0])] != 47) {
                                                        v34 = 0;
                                                    }
                                                }
                                                if ((v61[0] == 1) || (v61[1] == 1)) {
                                                    v40("ROOT");
                                                } else {
                                                    if (v54 == 0) {
                                                        v40("MISS");
                                                    } else {
                                                        if (v81 == 1) {
                                                            v40("SAME");
                                                        } else {
                                                            if (v34 == 1) {
                                                                v40("CYCLE");
                                                            } else {
                                                                v92 = 0;
                                                                for (v45 = 0; v45 < v46; v45++) {
                                                                    v15[v45] = v72[v45];
                                                                    if (v55[v45] == 1) {
                                                                        v15[v45] = ((v61[1] + v72[v45]) - v61[0]);
                                                                    }
                                                                    if (v15[v45] > 64) {
                                                                        v92 = 1;
                                                                    } else {
                                                                        for (v18 = 0; v18 < v15[v45]; v18++) {
                                                                            if (v55[v45] == 0) {
                                                                                v16[((v45 * 80) + v18)] = v73[((v45 * 80) + v18)];
                                                                            } else {
                                                                                if (v18 < v61[1]) {
                                                                                    v16[((v45 * 80) + v18)] = v60[(80 + v18)];
                                                                                } else {
                                                                                    v16[((v45 * 80) + v18)] = v73[((((v45 * 80) + v18) - v61[1]) + v61[0])];
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                for (v1 = 0; v1 < 4; v1++) {
                                                                    v50 = 1;
                                                                    if (v2[v1] < v61[0]) {
                                                                        v50 = 0;
                                                                    } else {
                                                                        for (v18 = 0; v18 < v61[0]; v18++) {
                                                                            if (v3[((v1 * 80) + v18)] != v60[v18]) {
                                                                                v50 = 0;
                                                                            }
                                                                        }
                                                                        if ((v2[v1] > v61[0]) && (v3[((v1 * 80) + v61[0])] != 47)) {
                                                                            v50 = 0;
                                                                        }
                                                                    }
                                                                    v13[v1] = v2[v1];
                                                                    if (v50 == 1) {
                                                                        v13[v1] = ((v61[1] + v2[v1]) - v61[0]);
                                                                    }
                                                                    if (v13[v1] > 64) {
                                                                        v92 = 1;
                                                                    } else {
                                                                        for (v18 = 0; v18 < v13[v1]; v18++) {
                                                                            if (v50 == 0) {
                                                                                v14[((v1 * 80) + v18)] = v3[((v1 * 80) + v18)];
                                                                            } else {
                                                                                if (v18 < v61[1]) {
                                                                                    v14[((v1 * 80) + v18)] = v60[(80 + v18)];
                                                                                } else {
                                                                                    v14[((v1 * 80) + v18)] = v3[((((v1 * 80) + v18) - v61[1]) + v61[0])];
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                v20 = 0;
                                                                if (v92 == 0) {
                                                                    for (v45 = 0; v45 < v46; v45++) {
                                                                        if (v0[v45] == 1) {
                                                                            for (v68 = (v45 + 1); v68 < v46; v68++) {
                                                                                if (v0[v68] == 1) {
                                                                                    v23 = number_min(v15[v45], v15[v68]);
                                                                                    v41 = 1;
                                                                                    for (v18 = 0; v18 < v23; v18++) {
                                                                                        if (v16[((v45 * 80) + v18)] != v16[((v68 * 80) + v18)]) {
                                                                                            v41 = 0;
                                                                                        }
                                                                                    }
                                                                                    if (v41 == 1) {
                                                                                        if (v15[v45] == v15[v68]) {
                                                                                            v20 = 1;
                                                                                        } else {
                                                                                            if (v15[v45] < v15[v68]) {
                                                                                                if (v16[((v68 * 80) + v23)] == 47) {
                                                                                                    v20 = 1;
                                                                                                }
                                                                                            } else {
                                                                                                if (v16[((v45 * 80) + v23)] == 47) {
                                                                                                    v20 = 1;
                                                                                                }
                                                                                            }
                                                                                        }
                                                                                    }
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                if (v92 == 1) {
                                                                    v40("LONG");
                                                                } else {
                                                                    if (v20 == 1) {
                                                                        v40("COLLISION");
                                                                    } else {
                                                                        for (v45 = 0; v45 < v46; v45++) {
                                                                            if (v55[v45] == 1) {
                                                                                v72[v45] = v15[v45];
                                                                                for (v18 = 0; v18 < v72[v45]; v18++) {
                                                                                    v73[((v45 * 80) + v18)] = v16[((v45 * 80) + v18)];
                                                                                }
                                                                                v70[v45] = v57;
                                                                                v17[v45] = 1;
                                                                            }
                                                                        }
                                                                        for (v1 = 0; v1 < 4; v1++) {
                                                                            v2[v1] = v13[v1];
                                                                            for (v18 = 0; v18 < v2[v1]; v18++) {
                                                                                v3[((v1 * 80) + v18)] = v14[((v1 * 80) + v18)];
                                                                            }
                                                                        }
                                                                        v56 = 1;
                                                                        v40("MOVED");
                                                                        v39(v54);
                                                                        for (v45 = 0; v45 < v46; v45++) {
                                                                            if (v55[v45] == 1) {
                                                                                v39(v45);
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
                            }
                        }
                    }
                }
            }
        }
        if (v56 == 1) {
            v47 = v57;
            for (v74 = 0; v74 < v46; v74++) {
                for (v71 = 0; v71 < v46; v71++) {
                    for (v33 = 0; v33 < v46; v33++) {
                        if ((v37[((v71 * 12) + v33)] == 1) && (v17[v33] == 1)) {
                            v17[v71] = 1;
                        }
                    }
                }
            }
            for (v45 = 0; v45 < v46; v45++) {
                if ((v0[v45] == 1) && (v17[v45] == 1) && (v36[v45] == 0)) {
                    v36[v45] = v47;
                }
            }
            for (v85 = 0; v85 < 4; v85++) {
                v9[v85] = 0;
            }
        }
    }
    return v69;
}
