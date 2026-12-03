#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v58[131072];
static void v27(const char *text) {
    if (v58[0] != 0) strcat(v58, " ");
    strcat(v58, text);
}
static void v26(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v27(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v58[0] = 0;
    static long long v73[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v73[token_count++] = strtoll(part, NULL, 10);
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
    long long v43 = 0;
    long long v44 = 0;
    long long v45 = 0;
    long long v46 = 0;
    long long v47 = 0;
    long long v48 = 0;
    long long v49 = 0;
    long long v51 = 0;
    long long v59 = 0;
    long long v60 = 0;
    long long v61 = 0;
    long long v62 = 0;
    long long v63 = 0;
    long long v64 = 0;
    long long v65 = 0;
    long long v66 = 0;
    long long v67 = 0;
    long long v69 = 0;
    long long v70 = 0;
    long long v71 = 0;
    long long v72 = 0;
    long long v74 = 0;
    long long v75 = 0;
    long long v81 = 0;
    long long v83 = 0;
    static long long v52[48] = {0};
    static long long v54[48] = {0};
    static long long v53[48] = {0};
    static long long v55[48] = {0};
    static long long v50[48] = {0};
    static long long v57[48] = {0};
    static long long v56[48] = {0};
    static long long v76[131072] = {0};
    static long long v77[131072] = {0};
    static long long v80[131072] = {0};
    static long long v79[131072] = {0};
    static long long v78[131072] = {0};
    static long long v82[131072] = {0};
    static long long v18[131072] = {0};
    static long long v84[131072] = {0};
    static long long v85[131072] = {0};
    static long long v68[131072] = {0};
    static long long v19[131072] = {0};
    static long long v20[131072] = {0};
    static long long v39[64] = {0};
    static long long v40[64] = {0};
    static long long v38[64] = {0};
    static long long v41[64] = {0};
    static long long v37[64] = {0};
    static long long v42[64] = {0};
    static long long v29[128] = {0};
    static long long v31[128] = {0};
    static long long v6[131072] = {0};
    static long long v7[131072] = {0};
    static long long v9[131072] = {0};
    static long long v8[131072] = {0};
    static long long v2[32768] = {0};
    memset(v52, 0, sizeof(v52));
    memset(v54, 0, sizeof(v54));
    memset(v53, 0, sizeof(v53));
    memset(v55, 0, sizeof(v55));
    memset(v50, 0, sizeof(v50));
    memset(v57, 0, sizeof(v57));
    memset(v56, 0, sizeof(v56));
    memset(v76, 0, sizeof(v76));
    memset(v77, 0, sizeof(v77));
    memset(v80, 0, sizeof(v80));
    memset(v79, 0, sizeof(v79));
    memset(v78, 0, sizeof(v78));
    memset(v82, 0, sizeof(v82));
    memset(v18, 0, sizeof(v18));
    memset(v84, 0, sizeof(v84));
    memset(v85, 0, sizeof(v85));
    memset(v68, 0, sizeof(v68));
    memset(v19, 0, sizeof(v19));
    memset(v20, 0, sizeof(v20));
    memset(v39, 0, sizeof(v39));
    memset(v40, 0, sizeof(v40));
    memset(v38, 0, sizeof(v38));
    memset(v41, 0, sizeof(v41));
    memset(v37, 0, sizeof(v37));
    memset(v42, 0, sizeof(v42));
    memset(v29, 0, sizeof(v29));
    memset(v31, 0, sizeof(v31));
    memset(v6, 0, sizeof(v6));
    memset(v7, 0, sizeof(v7));
    memset(v9, 0, sizeof(v9));
    memset(v8, 0, sizeof(v8));
    memset(v2, 0, sizeof(v2));
    v49 = v73[0];
    for (v51 = 0; v51 < v49; v51++) {
        v52[v51] = v73[(1 + (v51 * 5))];
        v54[v51] = v73[(2 + (v51 * 5))];
        v53[v51] = v73[(3 + (v51 * 5))];
        v55[v51] = v73[(4 + (v51 * 5))];
        v50[v51] = v73[(5 + (v51 * 5))];
        v57[v51] = 0;
        if ((v52[v51] < 5) || (v52[v51] == 18)) {
            v57[v51] = 1;
        }
        else {
            if ((v52[v51] == 6) || (v52[v51] == 19)) {
                if ((v57[v53[v51]] == 1) && (v57[v55[v51]] == 1)) {
                    v57[v51] = 1;
                }
            }
        }
    }
    for (v75 = 0; v75 < 3; v75++) {
        v76[v75] = (v75 + 1);
        v79[v75] = v75;
    }
    v74 = 3;
    v48 = 0;
    v28 = 0;
    v36 = 1;
    v39[0] = (v49 - 1);
    v32 = 0;
    while ((v36 > 0) && (v32 == 0)) {
        v43 = (v36 - 1);
        v24 = v39[v43];
        v22 = v52[v24];
        v23 = v38[v43];
        v61 = v40[v43];
        v64 = 0;
        v33 = 0;
        v12 = (-1);
        v11 = v23;
        v83 = 0;
        if (v61 == 0) {
            v41[v43] = v28;
            if (v22 < 3) {
                v64 = v22;
                v33 = 1;
            }
            else {
                if (v22 == 3) {
                    v71 = (-1);
                    for (v30 = 0; v30 < v28; v30++) {
                        if (v29[v30] == v54[v24]) {
                            v71 = v31[v30];
                        }
                    }
                    if (v71 == (-1)) {
                        v32 = 1;
                    }
                    else {
                        v48 += 1;
                        v17 = 1;
                        v19[0] = v71;
                        v20[0] = 0;
                        while (v17 > 0) {
                            v21 = (v17 - 1);
                            v15 = v19[v21];
                            while (v79[v15] != v15) {
                                v15 = v79[v15];
                            }
                            v19[v21] = v15;
                            if (v82[v15] == v48) {
                                v17 -= 1;
                                continue;
                            }
                            v16 = v76[v15];
                            if (v16 <= 3) {
                                v63 = v15;
                                if ((v16 == 0) && (v78[v15] == (-1))) {
                                    v63 = v74;
                                    v74 += 1;
                                    v79[v63] = v63;
                                    v78[v63] = v23;
                                }
                                v18[v15] = v63;
                                v82[v15] = v48;
                                v17 -= 1;
                            }
                            else {
                                if (v20[v21] == 0) {
                                    v20[v21] = 1;
                                    v13 = v77[v15];
                                    while (v79[v13] != v13) {
                                        v13 = v79[v13];
                                    }
                                    v19[v17] = v13;
                                    v20[v17] = 0;
                                    v17 += 1;
                                }
                                else {
                                    if ((v20[v21] == 1) && ((v16 == 4) || (v16 == 5))) {
                                        v20[v21] = 2;
                                        v13 = v80[v15];
                                        while (v79[v13] != v13) {
                                            v13 = v79[v13];
                                        }
                                        v19[v17] = v13;
                                        v20[v17] = 0;
                                        v17 += 1;
                                    }
                                    else {
                                        v63 = v74;
                                        v74 += 1;
                                        v76[v63] = v16;
                                        v79[v63] = v63;
                                        v13 = v77[v15];
                                        while (v79[v13] != v13) {
                                            v13 = v79[v13];
                                        }
                                        v77[v63] = v18[v13];
                                        if ((v16 == 4) || (v16 == 5)) {
                                            v13 = v80[v15];
                                            while (v79[v13] != v13) {
                                                v13 = v79[v13];
                                            }
                                            v80[v63] = v18[v13];
                                        }
                                        v18[v15] = v63;
                                        v82[v15] = v48;
                                        v17 -= 1;
                                    }
                                }
                            }
                        }
                        while (v79[v71] != v71) {
                            v71 = v79[v71];
                        }
                        v64 = v18[v71];
                    }
                    v33 = 1;
                }
                else {
                    if (v22 == 18) {
                        v25 = v74;
                        v74 += 1;
                        v79[v25] = v25;
                        v78[v25] = v23;
                        v64 = v74;
                        v74 += 1;
                        v79[v64] = v64;
                        v76[v64] = 7;
                        v77[v64] = v25;
                        v33 = 1;
                    }
                    else {
                        if ((v22 == 14) || (v22 == 15)) {
                            v32 = 1;
                            v33 = 1;
                        }
                        else {
                            v40[v43] = 1;
                            v12 = v53[v24];
                            if (v22 == 4) {
                                v60 = v74;
                                v74 += 1;
                                v79[v60] = v60;
                                v78[v60] = v23;
                                v37[v43] = v60;
                                v29[v28] = v54[v24];
                                v31[v28] = v60;
                                v28 += 1;
                            }
                        }
                    }
                }
            }
        }
        else {
            if (v61 == 1) {
                v46 = v56[v53[v24]];
                if (v22 == 4) {
                    v64 = v74;
                    v74 += 1;
                    v79[v64] = v64;
                    v76[v64] = 4;
                    v77[v64] = v37[v43];
                    v80[v64] = v46;
                    v28 = v41[v43];
                    v33 = 1;
                }
                else {
                    if ((v22 == 13) || (v22 == 14)) {
                        if (v22 == 14) {
                            v0 = 0;
                        }
                        v29[v28] = v54[v24];
                        v31[v28] = v46;
                        v28 += 1;
                        v40[v43] = 2;
                        v12 = v55[v24];
                    }
                    else {
                        if (v22 == 15) {
                            v32 = 1;
                        }
                        else {
                            if ((v22 == 7) || (v22 == 8)) {
                                v34 = v74;
                                v74 += 1;
                                v79[v34] = v34;
                                v78[v34] = v23;
                                v69 = v74;
                                v74 += 1;
                                v79[v69] = v69;
                                v78[v69] = v23;
                                v59 = v74;
                                v74 += 1;
                                v79[v59] = v59;
                                v76[v59] = 5;
                                v77[v59] = v34;
                                v80[v59] = v69;
                                v84[0] = v46;
                                v85[0] = v59;
                                v83 = 1;
                                v64 = v34;
                                if (v22 == 8) {
                                    v64 = v69;
                                }
                                v33 = 1;
                            }
                            else {
                                if (v22 == 10) {
                                    v64 = v74;
                                    v74 += 1;
                                    v79[v64] = v64;
                                    v76[v64] = 6;
                                    v77[v64] = v46;
                                    v33 = 1;
                                }
                                else {
                                    if ((v22 == 11) || (v22 == 20)) {
                                        v64 = v74;
                                        v74 += 1;
                                        v79[v64] = v64;
                                        v78[v64] = v23;
                                        v14 = v74;
                                        v74 += 1;
                                        v79[v14] = v14;
                                        v76[v14] = 6;
                                        if (v22 == 20) {
                                            v76[v14] = 7;
                                        }
                                        v77[v14] = v64;
                                        v84[0] = v46;
                                        v85[0] = v14;
                                        v83 = 1;
                                        v33 = 1;
                                    }
                                    else {
                                        v37[v43] = v46;
                                        v40[v43] = 2;
                                        v12 = v55[v24];
                                        if (v22 == 9) {
                                            v84[0] = v46;
                                            v85[0] = 1;
                                            v83 = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            else {
                if (v61 == 2) {
                    v46 = v37[v43];
                    v65 = v56[v55[v24]];
                    if ((v22 == 13) || (v22 == 14)) {
                        v64 = v65;
                        v28 = v41[v43];
                        v33 = 1;
                    }
                    else {
                        if (v22 == 15) {
                            v32 = 1;
                        }
                        else {
                            if (v22 == 9) {
                                v42[v43] = v65;
                                v40[v43] = 3;
                                v12 = v50[v24];
                            }
                            else {
                                if (v22 == 5) {
                                    v64 = v74;
                                    v74 += 1;
                                    v79[v64] = v64;
                                    v78[v64] = v23;
                                    v44 = v74;
                                    v74 += 1;
                                    v79[v44] = v44;
                                    v76[v44] = 4;
                                    v77[v44] = v65;
                                    v80[v44] = v64;
                                    v84[0] = v46;
                                    v85[0] = v44;
                                    v83 = 1;
                                    v33 = 1;
                                }
                                else {
                                    if (v22 == 6) {
                                        v64 = v74;
                                        v74 += 1;
                                        v79[v64] = v64;
                                        v76[v64] = 5;
                                        v77[v64] = v46;
                                        v80[v64] = v65;
                                        v33 = 1;
                                    }
                                    else {
                                        if (v22 == 12) {
                                            v62 = v74;
                                            v74 += 1;
                                            v79[v62] = v62;
                                            v76[v62] = 6;
                                            v77[v62] = v65;
                                            v84[0] = v46;
                                            v85[0] = v62;
                                            v83 = 1;
                                            v64 = 2;
                                            v33 = 1;
                                        }
                                        else {
                                            if ((v22 == 16) || (v22 == 17)) {
                                                v84[0] = v46;
                                                v85[0] = 0;
                                                v84[1] = v65;
                                                v85[1] = 0;
                                                v83 = 2;
                                                v64 = 0;
                                                if (v22 == 17) {
                                                    v64 = 1;
                                                }
                                                v33 = 1;
                                            }
                                            else {
                                                if (v22 == 19) {
                                                    v47 = v74;
                                                    v74 += 1;
                                                    v79[v47] = v47;
                                                    v76[v47] = 7;
                                                    v77[v47] = v46;
                                                    v84[0] = v65;
                                                    v85[0] = v47;
                                                    v83 = 1;
                                                    v64 = v65;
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
                    if (v61 == 3) {
                        if (v22 == 15) {
                            v32 = 1;
                        }
                        else {
                            v64 = v56[v50[v24]];
                            v84[0] = v42[v43];
                            v85[0] = v64;
                            v83 = 1;
                            v33 = 1;
                        }
                    }
                    else {
                        if (v61 == 4) {
                            v64 = v56[v50[v24]];
                            v28 = v41[v43];
                            v33 = 1;
                        }
                    }
                }
            }
        }
        while ((v83 > 0) && (v32 == 0)) {
            v83 -= 1;
            v35 = v84[v83];
            v70 = v85[v83];
            while (v79[v35] != v35) {
                v35 = v79[v35];
            }
            while (v79[v70] != v70) {
                v70 = v79[v70];
            }
            if (v35 == v70) {
                continue;
            }
            if ((v76[v35] != 0) && (v76[v70] == 0)) {
                v72 = v35;
                v35 = v70;
                v70 = v72;
            }
            if (v76[v35] == 0) {
                v67 = 1;
                v68[0] = v70;
                v48 += 1;
                while ((v67 > 0) && (v32 == 0)) {
                    v67 -= 1;
                    v45 = v68[v67];
                    while (v79[v45] != v45) {
                        v45 = v79[v45];
                    }
                    if (v45 == v35) {
                        v32 = 1;
                    }
                    else {
                        if (v82[v45] != v48) {
                            v82[v45] = v48;
                            if (v76[v45] == 0) {
                                v78[v45] = number_min(v78[v45], v78[v35]);
                            }
                            else {
                                if (v76[v45] >= 4) {
                                    v68[v67] = v77[v45];
                                    v67 += 1;
                                    if ((v76[v45] == 4) || (v76[v45] == 5)) {
                                        v68[v67] = v80[v45];
                                        v67 += 1;
                                    }
                                }
                            }
                        }
                    }
                }
                if (v32 == 0) {
                    v79[v35] = v70;
                }
            }
            else {
                if (v76[v35] != v76[v70]) {
                    v32 = 1;
                }
                else {
                    if (v76[v35] >= 4) {
                        v84[v83] = v77[v35];
                        v85[v83] = v77[v70];
                        v83 += 1;
                        if ((v76[v35] == 4) || (v76[v35] == 5)) {
                            v84[v83] = v80[v35];
                            v85[v83] = v80[v70];
                            v83 += 1;
                        }
                    }
                }
            }
        }
        if (v33 == 1) {
            v56[v24] = v64;
            v36 -= 1;
        }
        else {
            if (v12 != (-1)) {
                v39[v36] = v12;
                v40[v36] = 0;
                v38[v36] = v11;
                v36 += 1;
            }
        }
    }
    if (v32 == 1) {
        v27("E");
    }
    else {
        v3 = 0;
        v81 = 0;
        v48 += 1;
        v17 = 1;
        v19[0] = v56[(v49 - 1)];
        v20[0] = 0;
        while (v17 > 0) {
            v21 = (v17 - 1);
            v15 = v19[v21];
            while (v79[v15] != v15) {
                v15 = v79[v15];
            }
            v19[v21] = v15;
            v16 = v76[v15];
            if (v82[v15] == v48) {
                v17 -= 1;
                continue;
            }
            if ((v16 >= 4) && (v20[v21] == 0)) {
                v20[v21] = 1;
                v19[v17] = v77[v15];
                v20[v17] = 0;
                v17 += 1;
            }
            else {
                if (((v16 == 4) || (v16 == 5)) && (v20[v21] == 1)) {
                    v20[v21] = 2;
                    v19[v17] = v80[v15];
                    v20[v17] = 0;
                    v17 += 1;
                }
                else {
                    v4 = (-1);
                    v10 = (-1);
                    if (v16 == 0) {
                        v4 = v81;
                        v81 += 1;
                    }
                    else {
                        if (v16 >= 4) {
                            v13 = v77[v15];
                            while (v79[v13] != v13) {
                                v13 = v79[v13];
                            }
                            v4 = v18[v13];
                            if ((v16 == 4) || (v16 == 5)) {
                                v13 = v80[v15];
                                while (v79[v13] != v13) {
                                    v13 = v79[v13];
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
                    v82[v15] = v48;
                    v17 -= 1;
                }
            }
        }
        v66 = v56[(v49 - 1)];
        while (v79[v66] != v66) {
            v66 = v79[v66];
        }
        v27("T");
        v26(v3);
        v26(v18[v66]);
        for (v5 = 0; v5 < v3; v5++) {
            v26(v6[v5]);
            v26(v7[v5]);
            v26(v9[v5]);
        }
    }
    return v58;
}
