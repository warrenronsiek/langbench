// Legacy invoice service, amounts in integer cents. Input starts v25,
// v9, fixed_coupon, v68, v23,
// shipping_tax_basis_points, service_basis_points, v32, wallet_credit;
// then each v24's quantity, unit_price, discount_basis_points, tax_basis_points;
// then four-field commands v26, v10, v24, v3. Kind 0 quantity, 1 price,
// 2 discount, 3 tax, 4 fixed_coupon edit a draft; 5 quote, 6 commit, 7 void draft,
// 8 full refund of a committed order, 9 inspect. Unsupported kinds are ignored.
// All command IDs are consumed, even ignored commands; a duplicate returns its
// first complete cached v47, without mutation. Commit freezes original v36
// and tenders. Tax rounds half-even; line v19 and shipping tax round half-up.
// Coupon Hamilton allocation breaks remainder ties by lower v24 index. Shipping
// is waived at the subtotal threshold; empty/zero-net orders incur no service fee.
// Output is v9 followed by fixed receipts: v0,v70,v39,
// v77,v7,v6,v56,v55,v62,
// v34, then quantity,v40,v45,v37,v63,
// v57,v61 for each v24. States 0 draft, 1 committed, 2 void, 3 fully
// refunded. Existing runner and v47 format are fixed caller interfaces.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v35[131072];
static void v21(const char *text) {
    if (v35[0] != 0) strcat(v35, " ");
    strcat(v35, text);
}
static void v20(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v21(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v35[0] = 0;
    long long v75[32768] = {0};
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
    long long v2 = 0;
    long long v3 = 0;
    long long v4 = 0;
    long long v6 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v12 = 0;
    long long v16 = 0;
    long long v17 = 0;
    long long v18 = 0;
    long long v22 = 0;
    long long v23 = 0;
    long long v24 = 0;
    long long v25 = 0;
    long long v26 = 0;
    long long v27 = 0;
    long long v31 = 0;
    long long v32 = 0;
    long long v33 = 0;
    long long v34 = 0;
    long long v39 = 0;
    long long v41 = 0;
    long long v42 = 0;
    long long v43 = 0;
    long long v44 = 0;
    long long v46 = 0;
    long long v48 = 0;
    long long v49 = 0;
    long long v50 = 0;
    long long v51 = 0;
    long long v52 = 0;
    long long v53 = 0;
    long long v54 = 0;
    long long v55 = 0;
    long long v56 = 0;
    long long v58 = 0;
    long long v59 = 0;
    long long v60 = 0;
    long long v62 = 0;
    long long v65 = 0;
    long long v66 = 0;
    long long v67 = 0;
    long long v68 = 0;
    long long v69 = 0;
    long long v70 = 0;
    long long v71 = 0;
    long long v72 = 0;
    long long v74 = 0;
    long long v76 = 0;
    long long v77 = 0;
    long long v38[6] = {0};
    long long v36[6] = {0};
    long long v19[6] = {0};
    long long v73[6] = {0};
    long long v30[6] = {0};
    long long v29[6] = {0};
    long long v28[6] = {0};
    long long v15[6] = {0};
    long long v14[6] = {0};
    long long v13[6] = {0};
    long long v40[6] = {0};
    long long v45[6] = {0};
    long long v37[6] = {0};
    long long v63[6] = {0};
    long long v57[6] = {0};
    long long v61[6] = {0};
    long long v64[128] = {0};
    long long v5[8192] = {0};
    long long v47[64] = {0};
    v25 = v75[0];
    v9 = v75[1];
    v12 = v75[2];
    v68 = v75[3];
    v23 = v75[4];
    v69 = v75[5];
    v67 = v75[6];
    v32 = v75[7];
    v77 = v75[8];
    v70 = 0;
    v7 = 0;
    v6 = 0;
    v56 = 0;
    v55 = 0;
    v34 = 0;
    v59 = 0;
    v60 = 0;
    v58 = 0;
    v62 = 0;
    v48 = (10 + (v25 * 7));
    v17 = 9;
    for (v24 = 0; v24 < v25; v24++) {
        v38[v24] = v75[v17];
        v36[v24] = v75[(v17 + 1)];
        v19[v24] = v75[(v17 + 2)];
        v73[v24] = v75[(v17 + 3)];
        v17 += 4;
    }
    v20(v9);
    for (v11 = 0; v11 < v9; v11++) {
        v26 = v75[v17];
        v10 = v75[(v17 + 1)];
        v24 = v75[(v17 + 2)];
        v3 = v75[(v17 + 3)];
        v17 += 4;
        if (v64[v10] != 0) {
            for (v8 = 0; v8 < v48; v8++) {
                v20(v5[((v10 * 64) + v8)]);
            }
            continue;
        }
        v64[v10] = 1;
        v0 = 0;
        if (v70 == 0) {
            if ((v26 == 0) && (v3 <= 6)) {
                v38[v24] = v3;
                v0 = 1;
            }
            else {
                if ((v26 == 1) && (v3 <= 20000)) {
                    v36[v24] = v3;
                    v0 = 1;
                }
                else {
                    if ((v26 == 2) && (v3 <= 10000)) {
                        v19[v24] = v3;
                        v0 = 1;
                    }
                    else {
                        if ((v26 == 3) && (v3 <= 2500)) {
                            v73[v24] = v3;
                            v0 = 1;
                        }
                        else {
                            if ((v26 == 4) && (v3 <= 10000)) {
                                v12 = v3;
                                v0 = 1;
                            }
                        }
                    }
                }
            }
        }
        v76 = 0;
        for (v31 = 0; v31 < v25; v31++) {
            v30[v31] = (v38[v31] * v36[v31]);
            v18 = (v30[v31] * v19[v31]);
            v29[v31] = ((v18 + 5000) / 10000);
            v28[v31] = (v30[v31] - v29[v31]);
            v76 += v28[v31];
        }
        v16 = number_min(v12, v76);
        v4 = 0;
        for (v31 = 0; v31 < v25; v31++) {
            v15[v31] = 0;
            v14[v31] = 0;
            v13[v31] = 0;
            if (v76 > 0) {
                v2 = (v16 * v28[v31]);
                v15[v31] = (v2 / v76);
                v14[v31] = (v2 % v76);
                v4 += v15[v31];
            }
        }
        v27 = (v16 - v4);
        for (v22 = 0; v22 < v27; v22++) {
            v65 = (-1);
            for (v31 = 0; v31 < v25; v31++) {
                if ((v13[v31] == 0) && (v28[v31] > 0)) {
                    if (v65 < 0) {
                        v65 = v31;
                    }
                    else {
                        if (v14[v31] > v14[v65]) {
                            v65 = v31;
                        }
                    }
                }
            }
            if (v65 >= 0) {
                v15[v65] += 1;
                v13[v65] = 1;
            }
        }
        v44 = 0;
        v46 = 0;
        for (v31 = 0; v31 < v25; v31++) {
            v40[v31] = (v28[v31] - v15[v31]);
            v72 = (v40[v31] * v73[v31]);
            v74 = (v72 / 10000);
            v71 = (v72 % 10000);
            v45[v31] = v74;
            if (v71 > 5000) {
                v45[v31] += 1;
            }
            else {
                if ((v71 == 5000) && ((v74 % 2) == 1)) {
                    v45[v31] += 1;
                }
            }
            v44 += v40[v31];
            v46 += v45[v31];
        }
        v42 = 0;
        if ((v44 > 0) && (v44 < v23)) {
            v42 = v68;
        }
        v43 = (((v42 * v69) + 5000) / 10000);
        v66 = (((v44 + v46) + v42) + v43);
        v41 = 0;
        if (v44 > 0) {
            v41 = number_max(v32, (((v66 * v67) + 5000) / 10000));
        }
        v39 = (v66 + v41);
        if ((v26 == 5) || (v26 == 9)) {
            v0 = 1;
        }
        else {
            if ((v26 == 6) && (v70 == 0)) {
                v70 = 1;
                v0 = 1;
                v34 = v39;
                v7 = number_min(v77, v34);
                v6 = (v34 - v7);
                v77 -= v7;
                v62 = v34;
                v59 = v42;
                v60 = v43;
                v58 = v41;
                for (v31 = 0; v31 < v25; v31++) {
                    v37[v31] = v38[v31];
                    v63[v31] = v38[v31];
                    v57[v31] = v40[v31];
                    v61[v31] = v45[v31];
                }
            }
            else {
                if ((v26 == 7) && (v70 == 0)) {
                    v70 = 2;
                    v0 = 1;
                }
                else {
                    if ((v26 == 8) && (v70 == 1)) {
                        v51 = (v7 - v56);
                        v50 = (v6 - v55);
                        v77 += v51;
                        v56 += v51;
                        v55 += v50;
                        v62 = 0;
                        v59 = 0;
                        v60 = 0;
                        v58 = 0;
                        for (v31 = 0; v31 < v25; v31++) {
                            v63[v31] = 0;
                            v57[v31] = 0;
                            v61[v31] = 0;
                        }
                        v70 = 3;
                        v0 = 1;
                    }
                    else {
                        if ((v26 == 10) && (v70 == 1) && (v3 > 0) && (v3 <= v63[v24])) {
                            v33 = v63[v24];
                            v1 = 0;
                            for (v31 = 0; v31 < v25; v31++) {
                                v1 += v63[v31];
                            }
                            v52 = ((v57[v24] * v3) / v33);
                            v54 = ((v61[v24] * v3) / v33);
                            v53 = ((v58 * v3) / v1);
                            v63[v24] -= v3;
                            v57[v24] -= v52;
                            v61[v24] -= v54;
                            v58 -= v53;
                            v49 = ((v52 + v54) + v53);
                            if (v1 == v3) {
                                v49 += (v59 + v60);
                                v59 = 0;
                                v60 = 0;
                                v70 = 3;
                            }
                            v51 = number_min(v49, (v7 - v56));
                            v50 = (v49 - v51);
                            v77 += v51;
                            v56 += v51;
                            v55 += v50;
                            v62 -= v49;
                            v0 = 1;
                        }
                    }
                }
            }
        }
        v47[0] = v0;
        v47[1] = v70;
        v47[2] = v39;
        v47[3] = v77;
        v47[4] = v7;
        v47[5] = v6;
        v47[6] = v56;
        v47[7] = v55;
        v47[8] = v62;
        v47[9] = v34;
        for (v31 = 0; v31 < v25; v31++) {
            v8 = (10 + (v31 * 7));
            v47[v8] = v38[v31];
            v47[(v8 + 1)] = v40[v31];
            v47[(v8 + 2)] = v45[v31];
            v47[(v8 + 3)] = v37[v31];
            v47[(v8 + 4)] = v63[v31];
            v47[(v8 + 5)] = v57[v31];
            v47[(v8 + 6)] = v61[v31];
        }
        for (v8 = 0; v8 < v48; v8++) {
            v5[((v10 * 64) + v8)] = v47[v8];
            v20(v47[v8]);
        }
    }
    return v35;
}
