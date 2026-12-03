#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v59[131072];
static void v27(const char *text) {
    if (v59[0] != 0) strcat(v59, " ");
    strcat(v59, text);
}
static void v26(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v27(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v59[0] = 0;
    static long long v75[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v75[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v0 = 0;
    long long v1 = 0;
    long long v3 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v12 = 0;
    long long v13 = 0;
    long long v14 = 0;
    long long v15 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v21 = 0;
    long long v22 = 0;
    long long v23 = 0;
    long long v24 = 0;
    long long v25 = 0;
    long long v28 = 0;
    long long v30 = 0;
    long long v32 = 0;
    long long v33 = 0;
    long long v34 = 0;
    long long v35 = 0;
    long long v36 = 0;
    long long v37 = 0;
    long long v44 = 0;
    long long v45 = 0;
    long long v46 = 0;
    long long v47 = 0;
    long long v48 = 0;
    long long v49 = 0;
    long long v50 = 0;
    long long v52 = 0;
    long long v60 = 0;
    long long v61 = 0;
    long long v62 = 0;
    long long v63 = 0;
    long long v64 = 0;
    long long v65 = 0;
    long long v66 = 0;
    long long v67 = 0;
    long long v68 = 0;
    long long v70 = 0;
    long long v71 = 0;
    long long v72 = 0;
    long long v73 = 0;
    long long v74 = 0;
    long long v76 = 0;
    long long v77 = 0;
    long long v83 = 0;
    long long v85 = 0;
    static long long v53[48] = {0};
    static long long v55[48] = {0};
    static long long v54[48] = {0};
    static long long v56[48] = {0};
    static long long v51[48] = {0};
    static long long v58[48] = {0};
    static long long v57[48] = {0};
    static long long v78[131072] = {0};
    static long long v79[131072] = {0};
    static long long v82[131072] = {0};
    static long long v81[131072] = {0};
    static long long v80[131072] = {0};
    static long long v84[131072] = {0};
    static long long v18[131072] = {0};
    static long long v86[131072] = {0};
    static long long v87[131072] = {0};
    static long long v69[131072] = {0};
    static long long v19[131072] = {0};
    static long long v20[131072] = {0};
    static long long v40[64] = {0};
    static long long v41[64] = {0};
    static long long v39[64] = {0};
    static long long v42[64] = {0};
    static long long v38[64] = {0};
    static long long v43[64] = {0};
    static long long v29[128] = {0};
    static long long v31[128] = {0};
    static long long v6[131072] = {0};
    static long long v7[131072] = {0};
    static long long v9[131072] = {0};
    static long long v8[131072] = {0};
    static long long v2[32768] = {0};
    memset(v53, 0, sizeof(v53));
    memset(v55, 0, sizeof(v55));
    memset(v54, 0, sizeof(v54));
    memset(v56, 0, sizeof(v56));
    memset(v51, 0, sizeof(v51));
    memset(v58, 0, sizeof(v58));
    memset(v57, 0, sizeof(v57));
    memset(v78, 0, sizeof(v78));
    memset(v79, 0, sizeof(v79));
    memset(v82, 0, sizeof(v82));
    memset(v81, 0, sizeof(v81));
    memset(v80, 0, sizeof(v80));
    memset(v84, 0, sizeof(v84));
    memset(v18, 0, sizeof(v18));
    memset(v86, 0, sizeof(v86));
    memset(v87, 0, sizeof(v87));
    memset(v69, 0, sizeof(v69));
    memset(v19, 0, sizeof(v19));
    memset(v20, 0, sizeof(v20));
    memset(v40, 0, sizeof(v40));
    memset(v41, 0, sizeof(v41));
    memset(v39, 0, sizeof(v39));
    memset(v42, 0, sizeof(v42));
    memset(v38, 0, sizeof(v38));
    memset(v43, 0, sizeof(v43));
    memset(v29, 0, sizeof(v29));
    memset(v31, 0, sizeof(v31));
    memset(v6, 0, sizeof(v6));
    memset(v7, 0, sizeof(v7));
    memset(v9, 0, sizeof(v9));
    memset(v8, 0, sizeof(v8));
    memset(v2, 0, sizeof(v2));
    v50 = v75[0];
    for (v52 = 0; v52 < v50; v52++) {
        v53[v52] = v75[(1 + (v52 * 5))];
        v55[v52] = v75[(2 + (v52 * 5))];
        v54[v52] = v75[(3 + (v52 * 5))];
        v56[v52] = v75[(4 + (v52 * 5))];
        v51[v52] = v75[(5 + (v52 * 5))];
        v58[v52] = 0;
        if ((v53[v52] < 5) || (v53[v52] == 18)) {
            v58[v52] = 1;
        }
        else {
            if ((v53[v52] == 6) || (v53[v52] == 19)) {
                if ((v58[v54[v52]] == 1) && (v58[v56[v52]] == 1)) {
                    v58[v52] = 1;
                }
            }
        }
    }
    for (v77 = 0; v77 < 3; v77++) {
        v78[v77] = (v77 + 1);
        v81[v77] = v77;
    }
    v76 = 3;
    v49 = 0;
    v28 = 0;
    v37 = 1;
    v40[0] = (v50 - 1);
    v32 = 0;
    while ((v37 > 0) && (v32 == 0)) {
        v44 = (v37 - 1);
        v24 = v40[v44];
        v22 = v53[v24];
        v23 = v39[v44];
        v62 = v41[v44];
        v65 = 0;
        v33 = 0;
        v12 = (-1);
        v11 = v23;
        v85 = 0;
        if (v62 == 0) {
            v42[v44] = v28;
            if (v22 < 3) {
                v65 = v22;
                v33 = 1;
            }
            else {
                if (v22 == 3) {
                    v73 = (-1);
                    for (v30 = 0; v30 < v28; v30++) {
                        if (v29[v30] == v55[v24]) {
                            v73 = v31[v30];
                        }
                    }
                    if (v73 == (-1)) {
                        v32 = 1;
                    }
                    else {
                        v49 += 1;
                        v17 = 1;
                        v19[0] = v73;
                        v20[0] = 0;
                        while (v17 > 0) {
                            v21 = (v17 - 1);
                            v15 = v19[v21];
                            while (v81[v15] != v15) {
                                v15 = v81[v15];
                            }
                            v19[v21] = v15;
                            if (v84[v15] == v49) {
                                v17 -= 1;
                                continue;
                            }
                            v16 = v78[v15];
                            if (v16 <= 3) {
                                v64 = v15;
                                if ((v16 == 0) && (v80[v15] == (-1))) {
                                    v64 = v76;
                                    v76 += 1;
                                    v81[v64] = v64;
                                    v80[v64] = v23;
                                }
                                v18[v15] = v64;
                                v84[v15] = v49;
                                v17 -= 1;
                            }
                            else {
                                if (v20[v21] == 0) {
                                    v20[v21] = 1;
                                    v13 = v79[v15];
                                    while (v81[v13] != v13) {
                                        v13 = v81[v13];
                                    }
                                    v19[v17] = v13;
                                    v20[v17] = 0;
                                    v17 += 1;
                                }
                                else {
                                    if ((v20[v21] == 1) && ((v16 == 4) || (v16 == 5))) {
                                        v20[v21] = 2;
                                        v13 = v82[v15];
                                        while (v81[v13] != v13) {
                                            v13 = v81[v13];
                                        }
                                        v19[v17] = v13;
                                        v20[v17] = 0;
                                        v17 += 1;
                                    }
                                    else {
                                        v64 = v76;
                                        v76 += 1;
                                        v78[v64] = v16;
                                        v81[v64] = v64;
                                        v13 = v79[v15];
                                        while (v81[v13] != v13) {
                                            v13 = v81[v13];
                                        }
                                        v79[v64] = v18[v13];
                                        if ((v16 == 4) || (v16 == 5)) {
                                            v13 = v82[v15];
                                            while (v81[v13] != v13) {
                                                v13 = v81[v13];
                                            }
                                            v82[v64] = v18[v13];
                                        }
                                        v18[v15] = v64;
                                        v84[v15] = v49;
                                        v17 -= 1;
                                    }
                                }
                            }
                        }
                        while (v81[v73] != v73) {
                            v73 = v81[v73];
                        }
                        v65 = v18[v73];
                    }
                    v33 = 1;
                }
                else {
                    if (v22 == 18) {
                        v25 = v76;
                        v76 += 1;
                        v81[v25] = v25;
                        v80[v25] = v23;
                        v65 = v76;
                        v76 += 1;
                        v81[v65] = v65;
                        v78[v65] = 7;
                        v79[v65] = v25;
                        v33 = 1;
                    }
                    else {
                        if ((v22 == 14) || (v22 == 15)) {
                            v41[v44] = 1;
                            v12 = v54[v24];
                            v11 = (v23 + 1);
                            if (v22 == 15) {
                                v35 = v76;
                                v76 += 1;
                                v81[v35] = v35;
                                v80[v35] = v11;
                                v71 = v76;
                                v76 += 1;
                                v81[v71] = v71;
                                v80[v71] = v11;
                                v38[v44] = v35;
                                v43[v44] = v71;
                                v29[v28] = (v55[v24] % 8);
                                v31[v28] = v35;
                                v28 += 1;
                                v29[v28] = (v55[v24] / 8);
                                v31[v28] = v71;
                                v28 += 1;
                            }
                        }
                        else {
                            v41[v44] = 1;
                            v12 = v54[v24];
                            if (v22 == 4) {
                                v61 = v76;
                                v76 += 1;
                                v81[v61] = v61;
                                v80[v61] = v23;
                                v38[v44] = v61;
                                v29[v28] = v55[v24];
                                v31[v28] = v61;
                                v28 += 1;
                            }
                        }
                    }
                }
            }
        }
        else {
            if (v62 == 1) {
                v47 = v57[v54[v24]];
                if (v22 == 4) {
                    v65 = v76;
                    v76 += 1;
                    v81[v65] = v65;
                    v78[v65] = 4;
                    v79[v65] = v38[v44];
                    v82[v65] = v47;
                    v28 = v42[v44];
                    v33 = 1;
                }
                else {
                    if ((v22 == 13) || (v22 == 14)) {
                        if (v22 == 14) {
                            v73 = v47;
                            v0 = v58[v54[v24]];
                            v68 = 1;
                            v69[0] = v73;
                            v49 += 1;
                            while (v68 > 0) {
                                v68 -= 1;
                                v46 = v69[v68];
                                while (v81[v46] != v46) {
                                    v46 = v81[v46];
                                }
                                if (v84[v46] == v49) {
                                    continue;
                                }
                                v84[v46] = v49;
                                if (v78[v46] == 0) {
                                    if (v80[v46] > v23) {
                                        if (v0 == 1) {
                                            v80[v46] = (-1);
                                        }
                                        else {
                                            v80[v46] = v23;
                                        }
                                    }
                                }
                                else {
                                    if (v78[v46] >= 4) {
                                        v69[v68] = v79[v46];
                                        v68 += 1;
                                        if ((v78[v46] == 4) || (v78[v46] == 5)) {
                                            v69[v68] = v82[v46];
                                            v68 += 1;
                                        }
                                    }
                                }
                            }
                        }
                        v29[v28] = v55[v24];
                        v31[v28] = v47;
                        v28 += 1;
                        v41[v44] = 2;
                        v12 = v56[v24];
                    }
                    else {
                        if (v22 == 15) {
                            v86[0] = v38[v44];
                            v87[0] = v47;
                            v85 = 1;
                            v41[v44] = 2;
                            v12 = v56[v24];
                            v11 = (v23 + 1);
                        }
                        else {
                            if ((v22 == 7) || (v22 == 8)) {
                                v34 = v76;
                                v76 += 1;
                                v81[v34] = v34;
                                v80[v34] = v23;
                                v70 = v76;
                                v76 += 1;
                                v81[v70] = v70;
                                v80[v70] = v23;
                                v60 = v76;
                                v76 += 1;
                                v81[v60] = v60;
                                v78[v60] = 5;
                                v79[v60] = v34;
                                v82[v60] = v70;
                                v86[0] = v47;
                                v87[0] = v60;
                                v85 = 1;
                                v65 = v34;
                                if (v22 == 8) {
                                    v65 = v70;
                                }
                                v33 = 1;
                            }
                            else {
                                if (v22 == 10) {
                                    v65 = v76;
                                    v76 += 1;
                                    v81[v65] = v65;
                                    v78[v65] = 6;
                                    v79[v65] = v47;
                                    v33 = 1;
                                }
                                else {
                                    if ((v22 == 11) || (v22 == 20)) {
                                        v65 = v76;
                                        v76 += 1;
                                        v81[v65] = v65;
                                        v80[v65] = v23;
                                        v14 = v76;
                                        v76 += 1;
                                        v81[v14] = v14;
                                        v78[v14] = 6;
                                        if (v22 == 20) {
                                            v78[v14] = 7;
                                        }
                                        v79[v14] = v65;
                                        v86[0] = v47;
                                        v87[0] = v14;
                                        v85 = 1;
                                        v33 = 1;
                                    }
                                    else {
                                        v38[v44] = v47;
                                        v41[v44] = 2;
                                        v12 = v56[v24];
                                        if (v22 == 9) {
                                            v86[0] = v47;
                                            v87[0] = 1;
                                            v85 = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            else {
                if (v62 == 2) {
                    v47 = v38[v44];
                    v66 = v57[v56[v24]];
                    if ((v22 == 13) || (v22 == 14)) {
                        v65 = v66;
                        v28 = v42[v44];
                        v33 = 1;
                    }
                    else {
                        if (v22 == 15) {
                            v86[0] = v43[v44];
                            v87[0] = v66;
                            v85 = 1;
                            v41[v44] = 3;
                        }
                        else {
                            if (v22 == 9) {
                                v43[v44] = v66;
                                v41[v44] = 3;
                                v12 = v51[v24];
                            }
                            else {
                                if (v22 == 5) {
                                    v65 = v76;
                                    v76 += 1;
                                    v81[v65] = v65;
                                    v80[v65] = v23;
                                    v45 = v76;
                                    v76 += 1;
                                    v81[v45] = v45;
                                    v78[v45] = 4;
                                    v79[v45] = v66;
                                    v82[v45] = v65;
                                    v86[0] = v47;
                                    v87[0] = v45;
                                    v85 = 1;
                                    v33 = 1;
                                }
                                else {
                                    if (v22 == 6) {
                                        v65 = v76;
                                        v76 += 1;
                                        v81[v65] = v65;
                                        v78[v65] = 5;
                                        v79[v65] = v47;
                                        v82[v65] = v66;
                                        v33 = 1;
                                    }
                                    else {
                                        if (v22 == 12) {
                                            v63 = v76;
                                            v76 += 1;
                                            v81[v63] = v63;
                                            v78[v63] = 6;
                                            v79[v63] = v66;
                                            v86[0] = v47;
                                            v87[0] = v63;
                                            v85 = 1;
                                            v65 = 2;
                                            v33 = 1;
                                        }
                                        else {
                                            if ((v22 == 16) || (v22 == 17)) {
                                                v86[0] = v47;
                                                v87[0] = 0;
                                                v86[1] = v66;
                                                v87[1] = 0;
                                                v85 = 2;
                                                v65 = 0;
                                                if (v22 == 17) {
                                                    v65 = 1;
                                                }
                                                v33 = 1;
                                            }
                                            else {
                                                if (v22 == 19) {
                                                    v48 = v76;
                                                    v76 += 1;
                                                    v81[v48] = v48;
                                                    v78[v48] = 7;
                                                    v79[v48] = v47;
                                                    v86[0] = v66;
                                                    v87[0] = v48;
                                                    v85 = 1;
                                                    v65 = v66;
                                                    v33 = 1;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                else {
                    if (v62 == 3) {
                        if (v22 == 15) {
                            v0 = 1;
                            v73 = v38[v44];
                            v68 = 1;
                            v69[0] = v73;
                            v49 += 1;
                            while (v68 > 0) {
                                v68 -= 1;
                                v46 = v69[v68];
                                while (v81[v46] != v46) {
                                    v46 = v81[v46];
                                }
                                if (v84[v46] == v49) {
                                    continue;
                                }
                                v84[v46] = v49;
                                if (v78[v46] == 0) {
                                    if (v80[v46] > v23) {
                                        if (v0 == 1) {
                                            v80[v46] = (-1);
                                        }
                                        else {
                                            v80[v46] = v23;
                                        }
                                    }
                                }
                                else {
                                    if (v78[v46] >= 4) {
                                        v69[v68] = v79[v46];
                                        v68 += 1;
                                        if ((v78[v46] == 4) || (v78[v46] == 5)) {
                                            v69[v68] = v82[v46];
                                            v68 += 1;
                                        }
                                    }
                                }
                            }
                            v73 = v43[v44];
                            v68 = 1;
                            v69[0] = v73;
                            v49 += 1;
                            while (v68 > 0) {
                                v68 -= 1;
                                v46 = v69[v68];
                                while (v81[v46] != v46) {
                                    v46 = v81[v46];
                                }
                                if (v84[v46] == v49) {
                                    continue;
                                }
                                v84[v46] = v49;
                                if (v78[v46] == 0) {
                                    if (v80[v46] > v23) {
                                        if (v0 == 1) {
                                            v80[v46] = (-1);
                                        }
                                        else {
                                            v80[v46] = v23;
                                        }
                                    }
                                }
                                else {
                                    if (v78[v46] >= 4) {
                                        v69[v68] = v79[v46];
                                        v68 += 1;
                                        if ((v78[v46] == 4) || (v78[v46] == 5)) {
                                            v69[v68] = v82[v46];
                                            v68 += 1;
                                        }
                                    }
                                }
                            }
                            v12 = v51[v24];
                            v41[v44] = 4;
                        }
                        else {
                            v65 = v57[v51[v24]];
                            v86[0] = v43[v44];
                            v87[0] = v65;
                            v85 = 1;
                            v33 = 1;
                        }
                    }
                    else {
                        if (v62 == 4) {
                            v65 = v57[v51[v24]];
                            v28 = v42[v44];
                            v33 = 1;
                        }
                    }
                }
            }
        }
        while ((v85 > 0) && (v32 == 0)) {
            v85 -= 1;
            v36 = v86[v85];
            v72 = v87[v85];
            while (v81[v36] != v36) {
                v36 = v81[v36];
            }
            while (v81[v72] != v72) {
                v72 = v81[v72];
            }
            if (v36 == v72) {
                continue;
            }
            if ((v78[v36] != 0) && (v78[v72] == 0)) {
                v74 = v36;
                v36 = v72;
                v72 = v74;
            }
            if (v78[v36] == 0) {
                v68 = 1;
                v69[0] = v72;
                v49 += 1;
                while ((v68 > 0) && (v32 == 0)) {
                    v68 -= 1;
                    v46 = v69[v68];
                    while (v81[v46] != v46) {
                        v46 = v81[v46];
                    }
                    if (v46 == v36) {
                        v32 = 1;
                    }
                    else {
                        if (v84[v46] != v49) {
                            v84[v46] = v49;
                            if (v78[v46] == 0) {
                                v80[v46] = number_min(v80[v46], v80[v36]);
                            }
                            else {
                                if (v78[v46] >= 4) {
                                    v69[v68] = v79[v46];
                                    v68 += 1;
                                    if ((v78[v46] == 4) || (v78[v46] == 5)) {
                                        v69[v68] = v82[v46];
                                        v68 += 1;
                                    }
                                }
                            }
                        }
                    }
                }
                if (v32 == 0) {
                    v81[v36] = v72;
                }
            }
            else {
                if (v78[v36] != v78[v72]) {
                    v32 = 1;
                }
                else {
                    if (v78[v36] >= 4) {
                        v86[v85] = v79[v36];
                        v87[v85] = v79[v72];
                        v85 += 1;
                        if ((v78[v36] == 4) || (v78[v36] == 5)) {
                            v86[v85] = v82[v36];
                            v87[v85] = v82[v72];
                            v85 += 1;
                        }
                    }
                }
            }
        }
        if (v33 == 1) {
            v57[v24] = v65;
            v37 -= 1;
        }
        else {
            if (v12 != (-1)) {
                v40[v37] = v12;
                v41[v37] = 0;
                v39[v37] = v11;
                v37 += 1;
            }
        }
    }
    if (v32 == 1) {
        v27("E");
    }
    else {
        v3 = 0;
        v83 = 0;
        v49 += 1;
        v17 = 1;
        v19[0] = v57[(v50 - 1)];
        v20[0] = 0;
        while (v17 > 0) {
            v21 = (v17 - 1);
            v15 = v19[v21];
            while (v81[v15] != v15) {
                v15 = v81[v15];
            }
            v19[v21] = v15;
            v16 = v78[v15];
            if (v84[v15] == v49) {
                v17 -= 1;
                continue;
            }
            if ((v16 >= 4) && (v20[v21] == 0)) {
                v20[v21] = 1;
                v19[v17] = v79[v15];
                v20[v17] = 0;
                v17 += 1;
            }
            else {
                if (((v16 == 4) || (v16 == 5)) && (v20[v21] == 1)) {
                    v20[v21] = 2;
                    v19[v17] = v82[v15];
                    v20[v17] = 0;
                    v17 += 1;
                }
                else {
                    v4 = (-1);
                    v10 = (-1);
                    if (v16 == 0) {
                        v4 = v83;
                        v83 += 1;
                    }
                    else {
                        if (v16 >= 4) {
                            v13 = v79[v15];
                            while (v81[v13] != v13) {
                                v13 = v81[v13];
                            }
                            v4 = v18[v13];
                            if ((v16 == 4) || (v16 == 5)) {
                                v13 = v82[v15];
                                while (v81[v13] != v13) {
                                    v13 = v81[v13];
                                }
                                v10 = v18[v13];
                            }
                        }
                    }
                    v1 = ((((v16 * 1000003) + ((v4 + 2) * 9176)) + ((v10 + 2) * 131)) % 32768);
                    v5 = (v2[v1] - 1);
                    while (v5 != (-1)) {
                        if ((v6[v5] == v16) && (v7[v5] == v4) && (v9[v5] == v10)) {
                            break;
                        }
                        v5 = (v8[v5] - 1);
                    }
                    if (v5 == (-1)) {
                        v5 = v3;
                        v3 += 1;
                        v6[v5] = v16;
                        v7[v5] = v4;
                        v9[v5] = v10;
                        v8[v5] = v2[v1];
                        v2[v1] = (v5 + 1);
                    }
                    v18[v15] = v5;
                    v84[v15] = v49;
                    v17 -= 1;
                }
            }
        }
        v67 = v57[(v50 - 1)];
        while (v81[v67] != v67) {
            v67 = v81[v67];
        }
        v27("T");
        v26(v3);
        v26(v18[v67]);
        for (v5 = 0; v5 < v3; v5++) {
            v26(v6[v5]);
            v26(v7[v5]);
            v26(v9[v5]);
        }
    }
    return v59;
}
