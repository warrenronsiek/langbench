// Public legacy regex engine. One input line encodes independent match input.
// Legacy AST kinds are EMPTY0, LITERAL1, ANY2, CONCAT3, ALT4, GREEDY-REPEAT5,
// BEGIN9 and END10. Existing code compiles child-first AST nodes to relative
// bytecode and uses ordered backtracking. Search tries starts left to right;
// mode1 accepts only a full-string match. Existing match spans are observable.
// The new request adds capture kinds6/7/8 and repeat's lazy priority0; legacy
// unknown operators fail. No external regular-expression package is used.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v62[131072];
static void v21(const char *text) {
    if (v62[0] != 0) strcat(v62, " ");
    strcat(v62, text);
}
static void v20(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v21(number);
}
static long long number_min(long long v48, long long v65) { return v48 < v65 ? v48 : v65; }
static long long number_max(long long v48, long long v65) { return v48 > v65 ? v48 : v65; }

static char *solve(const char *line) {
    v62[0] = 0;
    long long v80[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v80[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v0 = 0;
    long long v2 = 0;
    long long v3 = 0;
    long long v4 = 0;
    long long v5 = 0;
    long long v6 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v13 = 0;
    long long v14 = 0;
    long long v15 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v18 = 0;
    long long v19 = 0;
    long long v22 = 0;
    long long v23 = 0;
    long long v24 = 0;
    long long v25 = 0;
    long long v33 = 0;
    long long v34 = 0;
    long long v35 = 0;
    long long v36 = 0;
    long long v38 = 0;
    long long v40 = 0;
    long long v41 = 0;
    long long v45 = 0;
    long long v46 = 0;
    long long v47 = 0;
    long long v48 = 0;
    long long v49 = 0;
    long long v50 = 0;
    long long v51 = 0;
    long long v52 = 0;
    long long v53 = 0;
    long long v56 = 0;
    long long v60 = 0;
    long long v61 = 0;
    long long v63 = 0;
    long long v64 = 0;
    long long v65 = 0;
    long long v70 = 0;
    long long v71 = 0;
    long long v72 = 0;
    long long v73 = 0;
    long long v74 = 0;
    long long v75 = 0;
    long long v76 = 0;
    long long v77 = 0;
    long long v78 = 0;
    long long v81 = 0;
    long long v79[16] = {0};
    long long v57[32] = {0};
    long long v58[32] = {0};
    long long v59[32] = {0};
    long long v55[32] = {0};
    long long v54[32] = {0};
    long long v9[16416] = {0};
    long long v11[16416] = {0};
    long long v12[16416] = {0};
    long long v10[32] = {0};
    long long v31[3] = {0};
    long long v28[3] = {0};
    long long v68[768] = {0};
    long long v42[140000] = {0};
    long long v39[140000] = {0};
    long long v44[140000] = {0};
    long long v37[140000] = {0};
    long long v43[8192] = {0};
    long long v29[3] = {0};
    long long v30[3] = {0};
    long long v27[3] = {0};
    long long v26[18] = {0};
    long long v32[3] = {0};
    long long v69[768] = {0};
    long long v67[768] = {0};
    long long v66[4608] = {0};
    long long v1[6] = {0};
    v52 = v80[0];
    v78 = v80[1];
    for (v77 = 0; v77 < v78; v77++) {
        v79[v77] = v80[(2 + v77)];
    }
    v53 = v80[(2 + v78)];
    for (v56 = 0; v56 < v53; v56++) {
        v45 = ((3 + v78) + (5 * v56));
        v57[v56] = v80[v45];
        v58[v56] = v80[(v45 + 1)];
        v59[v56] = v80[(v45 + 2)];
        v55[v56] = v80[(v45 + 3)];
        v54[v56] = v80[(v45 + 4)];
        v47 = v57[v56];
        v48 = v58[v56];
        v65 = v59[v56];
        v34 = v55[v56];
        v4 = (513 * v56);
        v81 = 0;
        v16 = (-1);
        v14 = 0;
        if (v47 == 3) {
            v14 = 2;
        }
        if (v47 == 4) {
            v9[v4] = 3;
            v11[v4] = 1;
            v12[v4] = (v10[v48] + 2);
            v81 = 1;
            v14 = 2;
        }
        if (v47 == 5) {
            v14 = v34;
        }
        if (v47 == 6) {
            v9[v4] = 5;
            v11[v4] = v65;
            v81 = 1;
            v14 = 1;
        }
        for (v15 = 0; v15 < v14; v15++) {
            v16 = v48;
            if ((v47 == 3) || (v47 == 4)) {
                if (v15 == 1) {
                    v16 = v65;
                }
            }
            if (v47 == 5) {
                if (v15 >= v65) {
                    v9[(v4 + v81)] = 3;
                    v11[(v4 + v81)] = (v81 + 1);
                    v12[(v4 + v81)] = (((v10[v48] * v34) + v34) - v65);
                    if (v54[v56] == 0) {
                        v75 = v11[(v4 + v81)];
                        v11[(v4 + v81)] = v12[(v4 + v81)];
                        v12[(v4 + v81)] = v75;
                    }
                    v81 += 1;
                }
            }
            v73 = (513 * v16);
            v17 = v81;
            for (v46 = 0; v46 < v10[v16]; v46++) {
                v72 = (v73 + v46);
                v19 = (v4 + v81);
                v9[v19] = v9[v72];
                v11[v19] = v11[v72];
                v12[v19] = v12[v72];
                if ((v9[v72] == 3) || (v9[v72] == 4)) {
                    v11[v19] += v17;
                }
                if (v9[v72] == 3) {
                    v12[v19] += v17;
                }
                v81 += 1;
            }
            if (v47 == 4) {
                if (v15 == 0) {
                    v9[(v4 + v81)] = 4;
                    v11[(v4 + v81)] = ((v10[v48] + v10[v65]) + 2);
                    v81 += 1;
                }
            }
        }
        if ((v47 == 1) || (v47 == 2) || (v47 == 9) || (v47 == 10)) {
            v9[v4] = v47;
            v11[v4] = v48;
            v81 = 1;
        }
        if (v47 == 6) {
            v9[(v4 + v81)] = 6;
            v11[(v4 + v81)] = v65;
            v81 += 1;
        }
        if ((v47 == 7) || (v47 == 8)) {
            v9[v4] = v47;
            v11[v4] = v48;
            v12[v4] = v65;
            v81 = 1;
        }
        v10[v56] = v81;
        v9[(v4 + v81)] = 0;
    }
    v35 = 0;
    v2 = 0;
    v24 = 0;
    v51 = (-1);
    v50 = (-1);
    for (v70 = 0; v70 < (v78 + 1); v70++) {
        if ((v52 == 1) && (v70 > 0)) {
            break;
        }
        v25 = 0;
        v29[0] = (v53 - 1);
        v30[0] = 0;
        v27[0] = v70;
        v32[0] = 0;
        v28[0] = 0;
        for (v7 = 0; v7 < 6; v7++) {
            v26[v7] = (-1);
        }
        v61 = 0;
        while (v61 == 0) {
            v0 = v29[v25];
            v63 = v30[v25];
            v18 = v27[v25];
            v49 = ((513 * v0) + v63);
            v60 = v9[v49];
            v3 = v11[v49];
            v5 = v12[v49];
            v23 = 0;
            v74 = 0;
            if (v60 == 0) {
                if ((v25 == 0) && (v52 == 1) && (v18 != v78)) {
                    v23 = 1;
                }
                else {
                    v74 = 1;
                }
            }
            else {
                if (v60 == 1) {
                    if (v18 >= v78) {
                        v23 = 1;
                    }
                    else {
                        if (v79[v18] != v3) {
                            v23 = 1;
                        }
                        else {
                            v27[v25] += 1;
                            v30[v25] += 1;
                        }
                    }
                }
                else {
                    if (v60 == 2) {
                        if (v18 >= v78) {
                            v23 = 1;
                        }
                        else {
                            v27[v25] += 1;
                            v30[v25] += 1;
                        }
                    }
                    else {
                        if (v60 == 3) {
                            v71 = ((256 * v25) + v32[v25]);
                            v68[v71] = v28[v25];
                            v69[v71] = v5;
                            v67[v71] = v18;
                            for (v7 = 0; v7 < 6; v7++) {
                                v66[((v71 * 6) + v7)] = v26[((v25 * 6) + v7)];
                            }
                            v32[v25] += 1;
                            v30[v25] = v3;
                        }
                        else {
                            if (v60 == 4) {
                                v30[v25] = v3;
                            }
                            else {
                                if (v60 == 5) {
                                    v26[((v25 * 6) + (2 * v3))] = v18;
                                    v26[(((v25 * 6) + (2 * v3)) + 1)] = (-1);
                                    v30[v25] += 1;
                                }
                                else {
                                    if (v60 == 6) {
                                        v26[(((v25 * 6) + (2 * v3)) + 1)] = v18;
                                        v35 += 1;
                                        v42[v35] = v28[v25];
                                        v39[v35] = v3;
                                        v44[v35] = v26[((v25 * 6) + (2 * v3))];
                                        v37[v35] = v18;
                                        v28[v25] = v35;
                                        v30[v25] += 1;
                                    }
                                    else {
                                        if (v60 == 7) {
                                            v8 = v26[((v25 * 6) + (2 * v3))];
                                            v6 = v26[(((v25 * 6) + (2 * v3)) + 1)];
                                            if ((v8 < 0) || (v6 < v8)) {
                                                v23 = 1;
                                            }
                                            else {
                                                if (((v18 + v6) - v8) > v78) {
                                                    v23 = 1;
                                                }
                                                else {
                                                    for (v13 = 0; v13 < (v6 - v8); v13++) {
                                                        if (v79[(v18 + v13)] != v79[(v8 + v13)]) {
                                                            v23 = 1;
                                                        }
                                                    }
                                                    if (v23 == 0) {
                                                        v27[v25] += (v6 - v8);
                                                        v30[v25] += 1;
                                                    }
                                                }
                                            }
                                        }
                                        else {
                                            if (v60 == 8) {
                                                v30[v25] += 1;
                                                v25 += 1;
                                                v29[v25] = v3;
                                                v30[v25] = 0;
                                                v27[v25] = v18;
                                                v32[v25] = 0;
                                                v31[v25] = v5;
                                                v28[v25] = v28[(v25 - 1)];
                                                for (v7 = 0; v7 < 6; v7++) {
                                                    v26[((v25 * 6) + v7)] = v26[(((v25 - 1) * 6) + v7)];
                                                }
                                                continue;
                                            }
                                            else {
                                                if (v60 == 9) {
                                                    if (v18 == 0) {
                                                        v30[v25] += 1;
                                                    }
                                                    else {
                                                        v23 = 1;
                                                    }
                                                }
                                                else {
                                                    if (v60 == 10) {
                                                        if (v18 == v78) {
                                                            v30[v25] += 1;
                                                        }
                                                        else {
                                                            v23 = 1;
                                                        }
                                                    }
                                                    else {
                                                        v23 = 1;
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
            v76 = 0;
            if (v74 == 1) {
                v76 = 1;
            }
            if (v23 == 1) {
                v76 = 2;
            }
            while (v76 != 0) {
                if ((v76 == 2) && (v32[v25] > 0)) {
                    v32[v25] -= 1;
                    v71 = ((256 * v25) + v32[v25]);
                    v30[v25] = v69[v71];
                    v27[v25] = v67[v71];
                    v28[v25] = v68[v71];
                    for (v7 = 0; v7 < 6; v7++) {
                        v26[((v25 * 6) + v7)] = v66[((v71 * 6) + v7)];
                    }
                    v76 = 0;
                }
                else {
                    if (v25 == 0) {
                        v61 = v76;
                        if (v76 == 1) {
                            v24 = 1;
                            v51 = v70;
                            v50 = v27[0];
                            v2 = v28[0];
                            for (v7 = 0; v7 < 6; v7++) {
                                v1[v7] = v26[v7];
                            }
                        }
                        v76 = 0;
                    }
                    else {
                        v64 = v31[v25];
                        if ((v76 == 1) && (v64 == 1)) {
                            v28[(v25 - 1)] = v28[v25];
                            for (v7 = 0; v7 < 6; v7++) {
                                v26[(((v25 - 1) * 6) + v7)] = v26[((v25 * 6) + v7)];
                            }
                        }
                        v25 -= 1;
                        if ((v76 == 1) && (v64 == 1)) {
                            v76 = 0;
                        }
                        else {
                            if ((v76 == 2) && (v64 == 0)) {
                                v76 = 0;
                            }
                            else {
                                v76 = 2;
                            }
                        }
                    }
                }
            }
        }
        if (v24 == 1) {
            break;
        }
    }
    if (v24 == 0) {
        v20(0);
    }
    else {
        v20(1);
        v20(v51);
        v20(v50);
        for (v7 = 0; v7 < 6; v7++) {
            v20(v1[v7]);
        }
        v41 = 0;
        v36 = v2;
        while (v36 != 0) {
            v43[v41] = v36;
            v41 += 1;
            v36 = v42[v36];
        }
        for (v38 = 0; v38 < 3; v38++) {
            v33 = 0;
            for (v40 = 0; v40 < v41; v40++) {
                v22 = v43[v40];
                if (v39[v22] == v38) {
                    v33 += 1;
                }
            }
            v20(v33);
            for (v40 = 0; v40 < v41; v40++) {
                v22 = v43[((v41 - v40) - 1)];
                if (v39[v22] == v38) {
                    v20(v44[v22]);
                    v20(v37[v22]);
                }
            }
        }
    }
    return v62;
}
