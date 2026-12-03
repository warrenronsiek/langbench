#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v32[131072];
static void v14(const char *text) {
    if (v32[0] != 0) strcat(v32, " ");
    strcat(v32, text);
}
static void v13(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v14(number);
}
static long long number_min(long long v23, long long v42) { return v23 < v42 ? v23 : v42; }
static long long number_max(long long v23, long long v42) { return v23 > v42 ? v23 : v42; }

static char *solve(const char *line) {
    v32[0] = 0;
    long long v53[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v53[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v0 = 0;
    long long v1 = 0;
    long long v2 = 0;
    long long v3 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v17 = 0;
    long long v18 = 0;
    long long v22 = 0;
    long long v23 = 0;
    long long v24 = 0;
    long long v26 = 0;
    long long v27 = 0;
    long long v28 = 0;
    long long v29 = 0;
    long long v30 = 0;
    long long v31 = 0;
    long long v33 = 0;
    long long v34 = 0;
    long long v35 = 0;
    long long v36 = 0;
    long long v37 = 0;
    long long v38 = 0;
    long long v39 = 0;
    long long v40 = 0;
    long long v41 = 0;
    long long v42 = 0;
    long long v47 = 0;
    long long v48 = 0;
    long long v51 = 0;
    long long v52 = 0;
    long long v54 = 0;
    long long v55 = 0;
    long long v56 = 0;
    long long v57 = 0;
    long long v58 = 0;
    long long v9[6] = {0};
    long long v25[6] = {0};
    long long v19[6] = {0};
    long long v20[96] = {0};
    long long v21[6] = {0};
    long long v5[6] = {0};
    long long v6[6] = {0};
    long long v4[6] = {0};
    long long v12[6] = {0};
    long long v16[6] = {0};
    long long v15[6] = {0};
    long long v50[32] = {0};
    long long v49[32] = {0};
    long long v45[6] = {0};
    long long v46[6] = {0};
    long long v44[6] = {0};
    long long v43[96] = {0};
    v8 = v53[0];
    v30 = v53[1];
    for (v7 = 0; v7 < v8; v7++) {
        v25[v7] = v53[(2 + v7)];
    }
    v11 = (2 + v8);
    for (v31 = 0; v31 < v30; v31++) {
        v41 = v53[v11];
        v36 = v53[(v11 + 1)];
        v37 = (v11 + 2);
        v11 = (v37 + v36);
        v10 = 0;
        if (v41 == 0) {
            v7 = v53[v37];
            v9[v7] = 0;
            v25[v7] = v53[(v37 + 1)];
            v19[v7] = 0;
            v21[v7] += 1;
            v10 = (1 << v7);
            v14("W");
            v13(v7);
            v13(v21[v7]);
        }
        else {
            if (v41 == 1) {
                v7 = v53[v37];
                v9[v7] = 1;
                v19[v7] = v53[(v37 + 1)];
                for (v52 = 0; v52 < v19[v7]; v52++) {
                    v20[((v7 * 16) + v52)] = v53[((v37 + 2) + v52)];
                }
                v21[v7] += 1;
                v10 = (1 << v7);
                v14("W");
                v13(v7);
                v13(v21[v7]);
            }
            else {
                if (v41 == 2) {
                    v39 = v53[v37];
                }
                else {
                    if ((v41 == 3) || (v41 == 5)) {
                        v10 = 0;
                    }
                    else {
                        if (v41 == 4) {
                            v7 = v53[v37];
                            v14("C");
                            if (v21[v7] == v53[(v37 + 1)]) {
                                v9[v7] = 0;
                                v25[v7] = v53[(v37 + 2)];
                                v19[v7] = 0;
                                v21[v7] += 1;
                                v10 = (1 << v7);
                                v13(1);
                            }
                            else {
                                v13(0);
                            }
                            v13(v21[v7]);
                        }
                        else {
                            if (v41 == 8) {
                                v35 = 0;
                                v22 = (-1);
                                for (v7 = 0; v7 < v8; v7++) {
                                    v45[v7] = v9[v7];
                                    v46[v7] = v25[v7];
                                    v44[v7] = v19[v7];
                                }
                                for (v47 = 0; v47 < 96; v47++) {
                                    v43[v47] = v20[v47];
                                }
                                v33 = v53[v37];
                                v34 = (v37 + 1);
                                for (v54 = 0; v54 < v33; v54++) {
                                    v55 = v53[v34];
                                    v7 = v53[(v34 + 1)];
                                    v18 = v53[(v34 + 2)];
                                    v56 = v53[(v34 + 3)];
                                    if ((v18 != (-1)) && (v18 != v21[v7])) {
                                        if (v22 == (-1)) {
                                            v22 = v54;
                                        }
                                    }
                                    v9[v7] = v55;
                                    if (v55 == 0) {
                                        v25[v7] = v53[(v34 + 4)];
                                        v19[v7] = 0;
                                    }
                                    else {
                                        v19[v7] = v56;
                                        for (v52 = 0; v52 < v56; v52++) {
                                            v20[((v7 * 16) + v52)] = v53[((v34 + 4) + v52)];
                                        }
                                    }
                                    v10 |= (1 << v7);
                                    v34 += (4 + v56);
                                }
                            }
                            else {
                                v14("U");
                                v13(v41);
                            }
                        }
                    }
                }
            }
        }
        for (v7 = 0; v7 < v8; v7++) {
            v12[v7] = (1 << v7);
            if (v9[v7] == 1) {
                for (v52 = 0; v52 < v19[v7]; v52++) {
                    v51 = v20[((v7 * 16) + v52)];
                    if ((v51 >= 100) && (v51 < (100 + v8))) {
                        v12[v7] |= (1 << (v51 - 100));
                    }
                }
            }
        }
        for (v38 = 0; v38 < v8; v38++) {
            for (v7 = 0; v7 < v8; v7++) {
                if ((v12[v7] & (1 << v38)) != 0) {
                    v12[v7] |= v12[v38];
                }
            }
        }
        if ((v41 == 2) || (v41 == 8)) {
            for (v7 = 0; v7 < v8; v7++) {
                v15[v7] = 0;
                v16[v7] = 0;
                if (v9[v7] == 0) {
                    v15[v7] = 1;
                    v16[v7] = v25[v7];
                }
            }
            for (v17 = 0; v17 < v8; v17++) {
                for (v7 = 0; v7 < v8; v7++) {
                    if (v15[v7] != 0) {
                        continue;
                    }
                    v40 = 1;
                    for (v52 = 0; v52 < v19[v7]; v52++) {
                        v51 = v20[((v7 * 16) + v52)];
                        if ((v51 >= 100) && (v51 < (100 + v8))) {
                            if (v15[(v51 - 100)] == 0) {
                                v40 = 0;
                            }
                        }
                    }
                    if (v40 == 0) {
                        continue;
                    }
                    v48 = 0;
                    v27 = 0;
                    for (v52 = 0; v52 < v19[v7]; v52++) {
                        v51 = v20[((v7 * 16) + v52)];
                        if (v27 != 0) {
                            continue;
                        }
                        if (v51 < 100) {
                            v50[v48] = v51;
                            v49[v48] = 1;
                            v48 += 1;
                        }
                        else {
                            if (v51 < 200) {
                                v50[v48] = v16[(v51 - 100)];
                                v49[v48] = v15[(v51 - 100)];
                                v48 += 1;
                            }
                            else {
                                v2 = 2;
                                if ((v51 == 206) || (v51 == 210)) {
                                    v2 = 3;
                                }
                                if (v51 == 209) {
                                    v2 = 1;
                                }
                                if (v48 < v2) {
                                    v27 = 1;
                                    continue;
                                }
                                v24 = (v48 - v2);
                                v23 = v50[v24];
                                v42 = v50[((v24 + v2) - 1)];
                                v0 = 1;
                                for (v29 = 0; v29 < v2; v29++) {
                                    if ((v0 == 1) && (v49[(v24 + v29)] != 1)) {
                                        v0 = v49[(v24 + v29)];
                                    }
                                }
                                v1 = 0;
                                if (v0 == 1) {
                                    if (v51 == 200) {
                                        v1 = (v23 + v42);
                                    }
                                    else {
                                        if (v51 == 201) {
                                            v1 = (v23 - v42);
                                        }
                                        else {
                                            if (v51 == 202) {
                                                v1 = (v23 * v42);
                                            }
                                            else {
                                                if (v51 == 203) {
                                                    if (v42 == 0) {
                                                        v0 = 2;
                                                    }
                                                    else {
                                                        v1 = (v23 / v42);
                                                    }
                                                }
                                                else {
                                                    if (v51 == 204) {
                                                        v1 = number_min(v23, v42);
                                                    }
                                                    else {
                                                        if (v51 == 205) {
                                                            v1 = number_max(v23, v42);
                                                        }
                                                        else {
                                                            if (v51 == 206) {
                                                                if (v23 != 0) {
                                                                    v1 = v50[(v24 + 1)];
                                                                }
                                                                else {
                                                                    v1 = v42;
                                                                }
                                                            }
                                                            else {
                                                                if (v51 == 207) {
                                                                    if (v23 == v42) {
                                                                        v1 = 1;
                                                                    }
                                                                }
                                                                else {
                                                                    if (v51 == 208) {
                                                                        if (v23 < v42) {
                                                                            v1 = 1;
                                                                        }
                                                                    }
                                                                    else {
                                                                        if (v51 == 209) {
                                                                            v1 = v23;
                                                                            if (v23 < 0) {
                                                                                v1 = (-v23);
                                                                            }
                                                                        }
                                                                        else {
                                                                            if (v51 == 210) {
                                                                                v26 = number_min(v50[(v24 + 1)], v42);
                                                                                v57 = number_max(v50[(v24 + 1)], v42);
                                                                                v1 = number_max(v26, number_min(v57, v23));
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
                                    v1 = number_max((-1000), number_min(1000, v1));
                                }
                                v48 = (v24 + 1);
                                v50[v24] = v1;
                                v49[v24] = v0;
                            }
                        }
                    }
                    if ((v27 != 0) || (v48 != 1)) {
                        v15[v7] = 3;
                    }
                    else {
                        v15[v7] = v49[0];
                        v16[v7] = v50[0];
                    }
                }
            }
            for (v7 = 0; v7 < v8; v7++) {
                if (v15[v7] == 0) {
                    v15[v7] = 4;
                }
            }
        }
        if (v41 == 8) {
            v3 = (-1);
            for (v7 = 0; v7 < v8; v7++) {
                if (((v10 & (1 << v7)) != 0) && (v15[v7] != 1)) {
                    if (v3 == (-1)) {
                        v3 = v7;
                    }
                }
            }
            v14("P");
            if (v22 != (-1)) {
                v35 = 1;
                v13(0);
                v13(1);
                v13(v22);
                v13(0);
            }
            else {
                if (v3 != (-1)) {
                    v35 = 1;
                    v13(0);
                    v13(2);
                    v13(v3);
                    v13(v15[v3]);
                }
                else {
                    v13(1);
                    v13(0);
                    v13(v10);
                    v13(0);
                    for (v7 = 0; v7 < v8; v7++) {
                        if ((v10 & (1 << v7)) != 0) {
                            v21[v7] += 1;
                        }
                    }
                }
            }
            if (v35 == 1) {
                for (v7 = 0; v7 < v8; v7++) {
                    v9[v7] = v45[v7];
                    v25[v7] = v46[v7];
                    v19[v7] = v44[v7];
                }
                for (v47 = 0; v47 < 96; v47++) {
                    v20[v47] = v43[v47];
                }
                v10 = 0;
            }
        }
        for (v7 = 0; v7 < v8; v7++) {
            v12[v7] = (1 << v7);
            if (v9[v7] == 1) {
                for (v52 = 0; v52 < v19[v7]; v52++) {
                    v51 = v20[((v7 * 16) + v52)];
                    if ((v51 >= 100) && (v51 < (100 + v8))) {
                        v12[v7] |= (1 << (v51 - 100));
                    }
                }
            }
        }
        for (v38 = 0; v38 < v8; v38++) {
            for (v7 = 0; v7 < v8; v7++) {
                if ((v12[v7] & (1 << v38)) != 0) {
                    v12[v7] |= v12[v38];
                }
            }
        }
        for (v7 = 0; v7 < v8; v7++) {
            if ((v12[v7] & v10) != 0) {
                v5[v7] = 0;
            }
        }
        if (v41 == 2) {
            v58 = v5[v39];
            v28 = 0;
            if (v58 == 0) {
                for (v7 = 0; v7 < v8; v7++) {
                    if ((v12[v39] & (1 << v7)) != 0) {
                        if (v5[v7] == 0) {
                            v28 += 1;
                            v5[v7] = 1;
                            v4[v7] = v15[v7];
                            v6[v7] = v16[v7];
                        }
                    }
                }
            }
            v14("E");
            v13(v39);
            v13(v4[v39]);
            v13(v6[v39]);
            v13(v58);
            v13(v28);
        }
        else {
            if (v41 == 3) {
                v14("S");
                v13(v8);
                for (v7 = 0; v7 < v8; v7++) {
                    v13(v21[v7]);
                    v13(v5[v7]);
                    if (v5[v7] != 0) {
                        v13(v4[v7]);
                        v13(v6[v7]);
                    }
                    else {
                        v13(0);
                        v13(0);
                    }
                }
            }
            else {
                if (v41 == 5) {
                    v14("A");
                    v13(v8);
                    for (v7 = 0; v7 < v8; v7++) {
                        v13(v12[v7]);
                    }
                }
            }
        }
    }
    v14("F");
    v13(v8);
    for (v7 = 0; v7 < v8; v7++) {
        v13(v9[v7]);
        v13(v19[v7]);
        v13(v21[v7]);
        v13(v5[v7]);
        if (v5[v7] != 0) {
            v13(v4[v7]);
            v13(v6[v7]);
        }
        else {
            v13(0);
            v13(0);
        }
        if (v9[v7] == 0) {
            v13(v25[v7]);
        }
        else {
            for (v52 = 0; v52 < v19[v7]; v52++) {
                v13(v20[((v7 * 16) + v52)]);
            }
        }
    }
    return v32;
}
