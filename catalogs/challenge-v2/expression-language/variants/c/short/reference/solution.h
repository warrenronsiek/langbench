#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v22[131072];
static void v1(const char *text) {
    if (v22[0] != 0) strcat(v22, " ");
    strcat(v22, text);
}
static void v0(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v1(number);
}
static long long number_min(long long v7, long long v28) { return v7 < v28 ? v7 : v28; }
static long long number_max(long long v7, long long v28) { return v7 > v28 ? v7 : v28; }

static char *solve(const char *line) {
    v22[0] = 0;
    long long v32[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        long long code = 999;
        if (token_count < 3) code = strtoll(part, NULL, 10);
        else if (strspn(part, "0123456789") == strlen(part)) code = 10000 + strtoll(part, NULL, 10);
        else if (strcmp(part, "+") == 0) code = 1;
        else if (strcmp(part, "-") == 0) code = 2;
        else if (strcmp(part, "*") == 0) code = 3;
        else if (strcmp(part, "/") == 0) code = 4;
        else if (strcmp(part, "%") == 0) code = 5;
        else if (strcmp(part, "<") == 0) code = 6;
        else if (strcmp(part, "<=") == 0) code = 7;
        else if (strcmp(part, ">") == 0) code = 8;
        else if (strcmp(part, ">=") == 0) code = 9;
        else if (strcmp(part, "==") == 0) code = 10;
        else if (strcmp(part, "!=") == 0) code = 11;
        else if (strcmp(part, "&&") == 0) code = 12;
        else if (strcmp(part, "||") == 0) code = 13;
        else if (strcmp(part, "!") == 0) code = 14;
        else if (strcmp(part, "(") == 0) code = 15;
        else if (strcmp(part, ")") == 0) code = 16;
        else if (strcmp(part, "x") == 0) code = 1001;
        else if (strcmp(part, "y") == 0) code = 1002;
        else if (strcmp(part, "z") == 0) code = 1003;
        v32[token_count++] = code;
        part = strtok(NULL, " \t\r\n");
    }
    long long v3 = 0;
    long long v6 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v12 = 0;
    long long v17 = 0;
    long long v19 = 0;
    long long v20 = 0;
    long long v23 = 0;
    long long v24 = 0;
    long long v25 = 0;
    long long v27 = 0;
    long long v28 = 0;
    long long v29 = 0;
    long long v30 = 0;
    long long v31 = 0;
    long long v26[40] = {0};
    long long v21[512] = {0};
    long long v18[512] = {0};
    long long v13[512] = {0};
    long long v14[512] = {0};
    long long v15[512] = {0};
    long long v16[512] = {0};
    long long v4[512] = {0};
    long long v5[512] = {0};
    long long v2[512] = {0};
    v26[13] = 1;
    v26[12] = 2;
    v26[10] = 3;
    v26[11] = 3;
    for (v19 = 6; v19 < 10; v19++) {
        v26[v19] = 4;
    }
    v26[1] = 5;
    v26[2] = 5;
    for (v19 = 3; v19 < 6; v19++) {
        v26[v19] = 6;
    }
    v26[21] = 7;
    v26[22] = 7;
    v26[34] = 7;
    v20 = 0;
    v17 = 0;
    v12 = 0;
    v6 = 1;
    v23 = 0;
    for (v31 = 3; v31 < (token_count + 1); v31++) {
        v30 = 0;
        if (v31 < token_count) {
            v30 = v32[v31];
        }
        if ((v30 >= 10000) || ((v30 >= 1001) && (v30 <= 1003))) {
            if (v6 == 0) {
                v23 = 1;
                break;
            }
            v13[v12] = 0;
            if (v30 >= 10000) {
                v16[v12] = (v30 - 10000);
            }
            else {
                v16[v12] = v32[(v30 - 1001)];
            }
            v18[v17] = v12;
            v17 += 1;
            v12 += 1;
            v6 = 0;
            continue;
        }
        if (v30 == 15) {
            if (v6 == 0) {
                v23 = 1;
                break;
            }
            v21[v20] = 15;
            v20 += 1;
            continue;
        }
        if ((v30 >= 1) && (v30 <= 14) && (v6 == 1)) {
            if ((v30 == 1) || (v30 == 2) || (v30 == 14)) {
                v21[v20] = (v30 + 20);
                v20 += 1;
                continue;
            }
            v23 = 1;
            break;
        }
        v9 = 0;
        if (v30 == 0) {
            v9 = 3;
        }
        else {
            if (v30 == 16) {
                v9 = 2;
            }
            else {
                if ((v30 >= 1) && (v30 <= 13)) {
                    v9 = 1;
                }
                else {
                    v23 = 1;
                    break;
                }
            }
        }
        if (v6 == 1) {
            v23 = 1;
            break;
        }
        v8 = 0;
        while (v20 > 0) {
            v19 = v21[(v20 - 1)];
            if (v19 == 15) {
                if (v9 == 2) {
                    v20 -= 1;
                    v8 = 1;
                }
                else {
                    if (v9 == 3) {
                        v23 = 1;
                    }
                }
                break;
            }
            if ((v9 == 1) && (v26[v19] < v26[v30])) {
                break;
            }
            v20 -= 1;
            v10 = 2;
            if (v19 >= 20) {
                v10 = 1;
            }
            if (v17 < v10) {
                v23 = 1;
                break;
            }
            v13[v12] = v19;
            if (v10 == 1) {
                v17 -= 1;
                v14[v12] = v18[v17];
            }
            else {
                v17 -= 1;
                v15[v12] = v18[v17];
                v17 -= 1;
                v14[v12] = v18[v17];
            }
            v18[v17] = v12;
            v17 += 1;
            v12 += 1;
        }
        if (v23 == 1) {
            break;
        }
        if ((v9 == 2) && (v8 == 0)) {
            v23 = 1;
            break;
        }
        if (v9 == 1) {
            v21[v20] = v30;
            v20 += 1;
            v6 = 1;
        }
        else {
            if (v9 == 2) {
                v6 = 0;
            }
        }
    }
    if ((v23 == 1) || (v17 != 1) || (v20 != 0)) {
        v1("PARSE");
        return v22;
    }
    v4[0] = v18[0];
    v3 = 1;
    v29 = 0;
    while ((v3 > 0) && (v29 == 0)) {
        v25 = (v3 - 1);
        v11 = v4[v25];
        v19 = v13[v11];
        v24 = v5[v25];
        if (v19 == 0) {
            v2[v11] = v16[v11];
            v3 -= 1;
            continue;
        }
        if (v24 == 0) {
            v5[v25] = 1;
            v4[v3] = v14[v11];
            v5[v3] = 0;
            v3 += 1;
            continue;
        }
        v7 = v2[v14[v11]];
        if (v19 >= 20) {
            if (v19 == 21) {
                v2[v11] = v7;
            }
            else {
                if (v19 == 22) {
                    v2[v11] = (-v7);
                }
                else {
                    if (v7 == 0) {
                        v2[v11] = 1;
                    }
                    else {
                        v2[v11] = 0;
                    }
                }
            }
            v3 -= 1;
            continue;
        }
        if (v24 == 1) {
            if ((v19 == 12) && (v7 == 0)) {
                v2[v11] = 0;
                v3 -= 1;
                continue;
            }
            if ((v19 == 13) && (v7 != 0)) {
                v2[v11] = 1;
                v3 -= 1;
                continue;
            }
            v5[v25] = 2;
            v4[v3] = v15[v11];
            v5[v3] = 0;
            v3 += 1;
            continue;
        }
        v28 = v2[v15[v11]];
        v27 = 0;
        if (v19 == 1) {
            v27 = (v7 + v28);
        }
        else {
            if (v19 == 2) {
                v27 = (v7 - v28);
            }
            else {
                if (v19 == 3) {
                    v27 = (v7 * v28);
                }
                else {
                    if ((v19 == 4) || (v19 == 5)) {
                        if (v28 == 0) {
                            v29 = 1;
                        }
                        else {
                            if (v19 == 4) {
                                v27 = (v7 / v28);
                            }
                            else {
                                v27 = (v7 - ((v7 / v28) * v28));
                            }
                        }
                    }
                    else {
                        if (v19 == 6) {
                            if (v7 < v28) {
                                v27 = 1;
                            }
                        }
                        else {
                            if (v19 == 7) {
                                if (v7 <= v28) {
                                    v27 = 1;
                                }
                            }
                            else {
                                if (v19 == 8) {
                                    if (v7 > v28) {
                                        v27 = 1;
                                    }
                                }
                                else {
                                    if (v19 == 9) {
                                        if (v7 >= v28) {
                                            v27 = 1;
                                        }
                                    }
                                    else {
                                        if (v19 == 10) {
                                            if (v7 == v28) {
                                                v27 = 1;
                                            }
                                        }
                                        else {
                                            if (v19 == 11) {
                                                if (v7 != v28) {
                                                    v27 = 1;
                                                }
                                            }
                                            else {
                                                if ((v19 == 12) || (v19 == 13)) {
                                                    if (v28 != 0) {
                                                        v27 = 1;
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
        v2[v11] = v27;
        v3 -= 1;
    }
    if (v29 == 1) {
        v1("DIV0");
    }
    else {
        v0(v2[v18[0]]);
    }
    return v22;
}
