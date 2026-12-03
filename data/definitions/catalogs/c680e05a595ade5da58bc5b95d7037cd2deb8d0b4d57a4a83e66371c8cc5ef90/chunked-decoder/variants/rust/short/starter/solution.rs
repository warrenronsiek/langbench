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
pub fn solve(line: &str) -> String {
    let mut v31: Vec<String> = Vec::new();
    let v43: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v1: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v12: i64 = 0;
    let mut v13: i64 = 0;
    let mut v14: i64 = 0;
    let mut v20: i64 = 0;
    let mut v21: i64 = 0;
    let mut v23: i64 = 0;
    let mut v25: i64 = 0;
    let mut v26: i64 = 0;
    let mut v28: i64 = 0;
    let mut v29: i64 = 0;
    let mut v30: i64 = 0;
    let mut v32: i64 = 0;
    let mut v33: i64 = 0;
    let mut v34: i64 = 0;
    let mut v41: i64 = 0;
    let mut v42: i64 = 0;
    let mut v44: i64 = 0;
    let mut v46: i64 = 0;
    let mut v47: i64 = 0;
    let mut v2: Vec<i64> = vec![0; 30000];
    let mut v45: Vec<i64> = vec![0; 38];
    let mut v24: Vec<i64> = vec![0; 128];
    v1 = 0;
    v2[(v1) as usize] = 0;
    v1 += 1;
    v29 = v43[(0) as usize];
    v13 = 1;
    v42 = 0;
    v23 = (-1);
    v44 = 0;
    v20 = 0;
    v46 = 0;
    v21 = 0;
    for v30 in 0..v29 {
        v28 = v43[(v13) as usize];
        v13 += 1;
        if (v28 == 0) {
            v11 = v43[(v13) as usize];
            v13 += 1;
            for v10 in 0..v11 {
                v7 = v43[(v13) as usize];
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
                                        v8 = v45[(0) as usize];
                                        v41 = v45[(1) as usize];
                                        v12 = v45[(2) as usize];
                                        v34 = v45[(3) as usize];
                                        if ((v8 >= 4) || (v41 >= 16) || (v12 >= 5) || (v34 > 32)) {
                                            v47 = 4;
                                        }
                                        else {
                                            if (v46 != (v34 + 5)) {
                                                v47 = 5;
                                            }
                                            else {
                                                v9 = (((v8 + (v41 * 3)) + (v12 * 5)) + v34);
                                                for v33 in 0..v34 {
                                                    v9 += ((v33 + 1) * v45[((4 + v33)) as usize]);
                                                }
                                                if ((v9 % 256) != v45[((v46 - 1)) as usize]) {
                                                    v47 = 6;
                                                }
                                                else {
                                                    v21 += 1;
                                                    v2[(v1) as usize] = 0;
                                                    v1 += 1;
                                                    v2[(v1) as usize] = v23;
                                                    v1 += 1;
                                                    v2[(v1) as usize] = v42;
                                                    v1 += 1;
                                                    v2[(v1) as usize] = v8;
                                                    v1 += 1;
                                                    v2[(v1) as usize] = v41;
                                                    v1 += 1;
                                                    v2[(v1) as usize] = v12;
                                                    v1 += 1;
                                                    v2[(v1) as usize] = v34;
                                                    v1 += 1;
                                                    for v33 in 0..v34 {
                                                        v2[(v1) as usize] = v45[((4 + v33)) as usize];
                                                        v1 += 1;
                                                    }
                                                    if (v12 == 0) {
                                                        v26 = v23;
                                                        v25 = v34;
                                                        for v33 in 0..v34 {
                                                            v24[(v33) as usize] = v45[((4 + v33)) as usize];
                                                        }
                                                        v21 += 1;
                                                        v2[(v1) as usize] = 2;
                                                        v1 += 1;
                                                        v2[(v1) as usize] = v8;
                                                        v1 += 1;
                                                        v2[(v1) as usize] = v26;
                                                        v1 += 1;
                                                        v2[(v1) as usize] = v42;
                                                        v1 += 1;
                                                        v2[(v1) as usize] = v25;
                                                        v1 += 1;
                                                        for v33 in 0..v25 {
                                                            v2[(v1) as usize] = v24[(v33) as usize];
                                                            v1 += 1;
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                                if (v47 != 0) {
                                    v21 += 1;
                                    v2[(v1) as usize] = 1;
                                    v1 += 1;
                                    v2[(v1) as usize] = v47;
                                    v1 += 1;
                                    v2[(v1) as usize] = v23;
                                    v1 += 1;
                                    v2[(v1) as usize] = v42;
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
                    v45[(v46) as usize] = v14;
                    v46 += 1;
                    if (v46 > 37) {
                        v47 = 2;
                    }
                }
                if (v47 != 0) {
                    v21 += 1;
                    v2[(v1) as usize] = 1;
                    v1 += 1;
                    v2[(v1) as usize] = v47;
                    v1 += 1;
                    v2[(v1) as usize] = v23;
                    v1 += 1;
                    v2[(v1) as usize] = v42;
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
                v2[(v1) as usize] = 1;
                v1 += 1;
                v2[(v1) as usize] = v47;
                v1 += 1;
                v2[(v1) as usize] = v23;
                v1 += 1;
                v2[(v1) as usize] = v42;
                v1 += 1;
            }
            v44 = 0;
            v20 = 0;
            v46 = 0;
            v23 = (-1);
        }
    }
    v2[(0) as usize] = v21;
    v2[(v1) as usize] = 9;
    v1 += 1;
    v2[(v1) as usize] = v42;
    v1 += 1;
    v2[(v1) as usize] = v44;
    v1 += 1;
    v2[(v1) as usize] = v23;
    v1 += 1;
    v2[(v1) as usize] = v20;
    v1 += 1;
    v2[(v1) as usize] = v46;
    v1 += 1;
    for v6 in 0..v46 {
        v2[(v1) as usize] = v45[(v6) as usize];
        v1 += 1;
    }
    for v32 in 0..v1 {
        v31.push((v2[(v32) as usize]).to_string());
    }
    v31.join(" ")
}
