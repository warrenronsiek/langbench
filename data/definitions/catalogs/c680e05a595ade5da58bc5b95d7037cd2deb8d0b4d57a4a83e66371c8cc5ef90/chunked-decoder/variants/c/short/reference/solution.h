// Incremental escaped packet receiver: existing wire/caller interface.
// Input: operation count, then feeds (0 size bytes...) or flushes (1).
// Noise outside a frame is ignored. Flag126 closes and also opens frames;
// consecutive idle flags are silent. Escape125 must precede93 or94, decoded
// by adding32. Invalid escapes discard the frame; a failing flag starts anew.
// Decoded body: channel sequence control size payload... checksum.
// Valid header: channel0..3, sequence0..15, control0..4, size0..32.
// Checksum modulo256: channel+3*sequence+5*control+size+sum((i+1)*payload[i]).
// A body over37 bytes fails immediately. Closing validation checks short body,
// header, exact body size, then checksum in that order. Wire errors retain
// channel consumer state. Flush discards a partial wire frame; no implicit EOF flush.
// Output starts with event count. Physical frame:0 start end channel seq control size bytes...
// Wire error:1 code start end; codes1 bad escape,2 overlong,3 short,4 header,
// 5 length,6 checksum,7 truncated flush,8 dangling-escape flush.
// Message:2 channel first_start end size bytes...; SINGLE control0 emits directly.
// Offsets count all physical bytes from0; end includes the failing/closing byte,
// except a flush end is the next byte offset. Closing flags open the next frame.
// Final snapshot:9 next_offset active start escape_pending raw_size raw_bytes...
// Inactive start is-1; the snapshot preserves an unfinished decoded body/escape.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char v31[131072];
static void v17(const char *text) {
    if (v31[0] != 0) strcat(v31, " ");
    strcat(v31, text);
}
static void v16(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    v17(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    v31[0] = 0;
    long long v43[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        v43[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long v1 = 0;
    long long v4 = 0;
    long long v6 = 0;
    long long v7 = 0;
    long long v8 = 0;
    long long v9 = 0;
    long long v10 = 0;
    long long v11 = 0;
    long long v12 = 0;
    long long v13 = 0;
    long long v14 = 0;
    long long v15 = 0;
    long long v18 = 0;
    long long v19 = 0;
    long long v20 = 0;
    long long v21 = 0;
    long long v23 = 0;
    long long v25 = 0;
    long long v26 = 0;
    long long v28 = 0;
    long long v29 = 0;
    long long v30 = 0;
    long long v32 = 0;
    long long v33 = 0;
    long long v34 = 0;
    long long v40 = 0;
    long long v41 = 0;
    long long v42 = 0;
    long long v44 = 0;
    long long v46 = 0;
    long long v47 = 0;
    long long v2[30000] = {0};
    long long v45[38] = {0};
    long long v24[128] = {0};
    long long v0[4] = {0};
    long long v22[4] = {0};
    long long v27[4] = {0};
    long long v5[4] = {0};
    long long v3[512] = {0};
    long long v39[4] = {0};
    long long v38[4] = {0};
    long long v36[4] = {0};
    long long v37[4] = {0};
    long long v35[128] = {0};
    v1 = 0;
    v2[v1] = 0;
    v1 += 1;
    v29 = v43[0];
    v13 = 1;
    v42 = 0;
    v23 = (-1);
    v44 = 0;
    v20 = 0;
    v46 = 0;
    v21 = 0;
    for (v30 = 0; v30 < v29; v30++) {
        v28 = v43[v13];
        v13 += 1;
        if (v28 == 0) {
            v11 = v43[v13];
            v13 += 1;
            for (v10 = 0; v10 < v11; v10++) {
                v7 = v43[v13];
                v13 += 1;
                v14 = (-1);
                v47 = 0;
                if (v44 == 0) {
                    if (v7 == 126) {
                        v44 = 1;
                        v23 = v42;
                        v46 = 0;
                        v20 = 0;
                    }
                }
                else {
                    if (v20 != 0) {
                        if ((v7 == 93) || (v7 == 94)) {
                            v14 = (v7 + 32);
                            v20 = 0;
                        }
                        else {
                            v47 = 1;
                        }
                    }
                    else {
                        if (v7 == 125) {
                            v20 = 1;
                        }
                        else {
                            if (v7 == 126) {
                                if (v46 > 0) {
                                    if (v46 < 5) {
                                        v47 = 3;
                                    }
                                    else {
                                        v8 = v45[0];
                                        v41 = v45[1];
                                        v12 = v45[2];
                                        v34 = v45[3];
                                        if ((v8 >= 4) || (v41 >= 16) || (v12 >= 5) || (v34 > 32)) {
                                            v47 = 4;
                                        }
                                        else {
                                            if (v46 != (v34 + 5)) {
                                                v47 = 5;
                                            }
                                            else {
                                                v9 = (((v8 + (v41 * 3)) + (v12 * 5)) + v34);
                                                for (v33 = 0; v33 < v34; v33++) {
                                                    v9 += ((v33 + 1) * v45[(4 + v33)]);
                                                }
                                                if ((v9 % 256) != v45[(v46 - 1)]) {
                                                    v47 = 6;
                                                }
                                                else {
                                                    v21 += 1;
                                                    v2[v1] = 0;
                                                    v1 += 1;
                                                    v2[v1] = v23;
                                                    v1 += 1;
                                                    v2[v1] = v42;
                                                    v1 += 1;
                                                    v2[v1] = v8;
                                                    v1 += 1;
                                                    v2[v1] = v41;
                                                    v1 += 1;
                                                    v2[v1] = v12;
                                                    v1 += 1;
                                                    v2[v1] = v34;
                                                    v1 += 1;
                                                    for (v33 = 0; v33 < v34; v33++) {
                                                        v2[v1] = v45[(4 + v33)];
                                                        v1 += 1;
                                                    }
                                                    v4 = 0;
                                                    v19 = v23;
                                                    v18 = (-1);
                                                    if (v0[v8] != 0) {
                                                        v19 = v22[v8];
                                                        v18 = v27[v8];
                                                    }
                                                    if ((v39[v8] != 0) && (v38[v8] == v41) && (v36[v8] == v12) && (v37[v8] == v34)) {
                                                        v15 = 1;
                                                    }
                                                    else {
                                                        v15 = 0;
                                                    }
                                                    if (v15 != 0) {
                                                        for (v33 = 0; v33 < v34; v33++) {
                                                            if (v35[((v8 * 32) + v33)] != v45[(4 + v33)]) {
                                                                v15 = 0;
                                                            }
                                                        }
                                                    }
                                                    v40 = 0;
                                                    if (v12 == 4) {
                                                        v0[v8] = 0;
                                                        v39[v8] = 0;
                                                        v5[v8] = 0;
                                                    }
                                                    if (v12 == 0) {
                                                        if (v0[v8] != 0) {
                                                            v4 = 5;
                                                        }
                                                        v0[v8] = 0;
                                                        v39[v8] = 0;
                                                        v5[v8] = 0;
                                                    }
                                                    if ((v12 > 0) && (v12 < 4) && (v15 == 0)) {
                                                        if (v12 == 1) {
                                                            if (v0[v8] != 0) {
                                                                v4 = 1;
                                                            }
                                                            v0[v8] = 1;
                                                            v22[v8] = v23;
                                                            v5[v8] = 0;
                                                            v27[v8] = v41;
                                                        }
                                                        if (v0[v8] != 0) {
                                                            if (v41 != v27[v8]) {
                                                                v4 = 3;
                                                            }
                                                            else {
                                                                if ((v5[v8] + v34) > 128) {
                                                                    v4 = 4;
                                                                    v0[v8] = 0;
                                                                    v39[v8] = 0;
                                                                    v5[v8] = 0;
                                                                }
                                                                else {
                                                                    for (v33 = 0; v33 < v34; v33++) {
                                                                        v3[(((v8 * 128) + v5[v8]) + v33)] = v45[(4 + v33)];
                                                                    }
                                                                    v5[v8] += v34;
                                                                    v27[v8] = ((v41 + 1) % 16);
                                                                    v40 = 1;
                                                                }
                                                            }
                                                        }
                                                        else {
                                                            v4 = 2;
                                                        }
                                                    }
                                                    if (v40 != 0) {
                                                        v39[v8] = 1;
                                                        v38[v8] = v41;
                                                        v36[v8] = v12;
                                                        v37[v8] = v34;
                                                        for (v33 = 0; v33 < v34; v33++) {
                                                            v35[((v8 * 32) + v33)] = v45[(4 + v33)];
                                                        }
                                                    }
                                                    if (v4 != 0) {
                                                        v21 += 1;
                                                        v2[v1] = 3;
                                                        v1 += 1;
                                                        v2[v1] = v4;
                                                        v1 += 1;
                                                        v2[v1] = v8;
                                                        v1 += 1;
                                                        v2[v1] = v19;
                                                        v1 += 1;
                                                        v2[v1] = v42;
                                                        v1 += 1;
                                                        v2[v1] = v18;
                                                        v1 += 1;
                                                        v2[v1] = v41;
                                                        v1 += 1;
                                                    }
                                                    if ((v12 == 0) || ((v12 == 3) && (v40 != 0))) {
                                                        if (v12 == 0) {
                                                            v26 = v23;
                                                        }
                                                        else {
                                                            v26 = v22[v8];
                                                        }
                                                        if (v12 == 0) {
                                                            v25 = v34;
                                                        }
                                                        else {
                                                            v25 = v5[v8];
                                                        }
                                                        for (v33 = 0; v33 < v25; v33++) {
                                                            if (v12 == 0) {
                                                                v24[v33] = v45[(4 + v33)];
                                                            }
                                                            else {
                                                                v24[v33] = v3[((v8 * 128) + v33)];
                                                            }
                                                        }
                                                        v21 += 1;
                                                        v2[v1] = 2;
                                                        v1 += 1;
                                                        v2[v1] = v8;
                                                        v1 += 1;
                                                        v2[v1] = v26;
                                                        v1 += 1;
                                                        v2[v1] = v42;
                                                        v1 += 1;
                                                        v2[v1] = v25;
                                                        v1 += 1;
                                                        for (v33 = 0; v33 < v25; v33++) {
                                                            v2[v1] = v24[v33];
                                                            v1 += 1;
                                                        }
                                                        v0[v8] = 0;
                                                        v5[v8] = 0;
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                                if (v47 != 0) {
                                    v21 += 1;
                                    v2[v1] = 1;
                                    v1 += 1;
                                    v2[v1] = v47;
                                    v1 += 1;
                                    v2[v1] = v23;
                                    v1 += 1;
                                    v2[v1] = v42;
                                    v1 += 1;
                                }
                                v47 = 0;
                                v46 = 0;
                                v20 = 0;
                                v23 = v42;
                            }
                            else {
                                v14 = v7;
                            }
                        }
                    }
                }
                if (v14 >= 0) {
                    v45[v46] = v14;
                    v46 += 1;
                    if (v46 > 37) {
                        v47 = 2;
                    }
                }
                if (v47 != 0) {
                    v21 += 1;
                    v2[v1] = 1;
                    v1 += 1;
                    v2[v1] = v47;
                    v1 += 1;
                    v2[v1] = v23;
                    v1 += 1;
                    v2[v1] = v42;
                    v1 += 1;
                    v44 = 0;
                    v20 = 0;
                    v46 = 0;
                    v23 = (-1);
                    if (v7 == 126) {
                        v44 = 1;
                        v23 = v42;
                    }
                }
                v42 += 1;
            }
        }
        else {
            if ((v44 != 0) && ((v46 > 0) || (v20 != 0))) {
                if (v20 != 0) {
                    v47 = 8;
                }
                else {
                    v47 = 7;
                }
                v21 += 1;
                v2[v1] = 1;
                v1 += 1;
                v2[v1] = v47;
                v1 += 1;
                v2[v1] = v23;
                v1 += 1;
                v2[v1] = v42;
                v1 += 1;
            }
            v44 = 0;
            v20 = 0;
            v46 = 0;
            v23 = (-1);
        }
    }
    v2[0] = v21;
    v2[v1] = 9;
    v1 += 1;
    v2[v1] = v42;
    v1 += 1;
    v2[v1] = v44;
    v1 += 1;
    v2[v1] = v23;
    v1 += 1;
    v2[v1] = v20;
    v1 += 1;
    v2[v1] = v46;
    v1 += 1;
    for (v6 = 0; v6 < v46; v6++) {
        v2[v1] = v45[v6];
        v1 += 1;
    }
    for (v32 = 0; v32 < v1; v32++) {
        v16(v2[v32]);
    }
    return v31;
}
