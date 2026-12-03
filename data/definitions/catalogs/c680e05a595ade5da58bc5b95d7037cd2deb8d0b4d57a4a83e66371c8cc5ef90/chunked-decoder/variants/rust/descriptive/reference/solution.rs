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
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut answer_count: i64 = 0;
    let mut assembly_error: i64 = 0;
    let mut body_index: i64 = 0;
    let mut byte: i64 = 0;
    let mut channel: i64 = 0;
    let mut checksum: i64 = 0;
    let mut chunk_index: i64 = 0;
    let mut chunk_length: i64 = 0;
    let mut control: i64 = 0;
    let mut cursor: i64 = 0;
    let mut decoded: i64 = 0;
    let mut duplicate: i64 = 0;
    let mut error_expected: i64 = 0;
    let mut error_start: i64 = 0;
    let mut escape_pending: i64 = 0;
    let mut event_count: i64 = 0;
    let mut frame_start: i64 = 0;
    let mut message_length: i64 = 0;
    let mut message_start: i64 = 0;
    let mut operation: i64 = 0;
    let mut operation_count: i64 = 0;
    let mut operation_index: i64 = 0;
    let mut output_index: i64 = 0;
    let mut payload_index: i64 = 0;
    let mut payload_length: i64 = 0;
    let mut remember: i64 = 0;
    let mut sequence: i64 = 0;
    let mut stream_offset: i64 = 0;
    let mut wire_active: i64 = 0;
    let mut wire_count: i64 = 0;
    let mut wire_error: i64 = 0;
    let mut answers: Vec<i64> = vec![0; 30000];
    let mut wire_body: Vec<i64> = vec![0; 38];
    let mut message_bytes: Vec<i64> = vec![0; 128];
    let mut active_channel: Vec<i64> = vec![0; 4];
    let mut first_offset: Vec<i64> = vec![0; 4];
    let mut next_sequence: Vec<i64> = vec![0; 4];
    let mut assembly_length: Vec<i64> = vec![0; 4];
    let mut assembly_bytes: Vec<i64> = vec![0; 512];
    let mut previous_valid: Vec<i64> = vec![0; 4];
    let mut previous_sequence: Vec<i64> = vec![0; 4];
    let mut previous_control: Vec<i64> = vec![0; 4];
    let mut previous_length: Vec<i64> = vec![0; 4];
    let mut previous_bytes: Vec<i64> = vec![0; 128];
    answer_count = 0;
    answers[(answer_count) as usize] = 0;
    answer_count += 1;
    operation_count = tokens[(0) as usize];
    cursor = 1;
    stream_offset = 0;
    frame_start = (-1);
    wire_active = 0;
    escape_pending = 0;
    wire_count = 0;
    event_count = 0;
    for operation_index in 0..operation_count {
        operation = tokens[(cursor) as usize];
        cursor += 1;
        if (operation == 0) {
            chunk_length = tokens[(cursor) as usize];
            cursor += 1;
            for chunk_index in 0..chunk_length {
                byte = tokens[(cursor) as usize];
                cursor += 1;
                decoded = (-1);
                wire_error = 0;
                if (wire_active == 0) {
                    if (byte == 126) {
                        wire_active = 1;
                        frame_start = stream_offset;
                        wire_count = 0;
                        escape_pending = 0;
                    }
                }
                else {
                    if (escape_pending != 0) {
                        if ((byte == 93) || (byte == 94)) {
                            decoded = (byte + 32);
                            escape_pending = 0;
                        }
                        else {
                            wire_error = 1;
                        }
                    }
                    else {
                        if (byte == 125) {
                            escape_pending = 1;
                        }
                        else {
                            if (byte == 126) {
                                if (wire_count > 0) {
                                    if (wire_count < 5) {
                                        wire_error = 3;
                                    }
                                    else {
                                        channel = wire_body[(0) as usize];
                                        sequence = wire_body[(1) as usize];
                                        control = wire_body[(2) as usize];
                                        payload_length = wire_body[(3) as usize];
                                        if ((channel >= 4) || (sequence >= 16) || (control >= 5) || (payload_length > 32)) {
                                            wire_error = 4;
                                        }
                                        else {
                                            if (wire_count != (payload_length + 5)) {
                                                wire_error = 5;
                                            }
                                            else {
                                                checksum = (((channel + (sequence * 3)) + (control * 5)) + payload_length);
                                                for payload_index in 0..payload_length {
                                                    checksum += ((payload_index + 1) * wire_body[((4 + payload_index)) as usize]);
                                                }
                                                if ((checksum % 256) != wire_body[((wire_count - 1)) as usize]) {
                                                    wire_error = 6;
                                                }
                                                else {
                                                    event_count += 1;
                                                    answers[(answer_count) as usize] = 0;
                                                    answer_count += 1;
                                                    answers[(answer_count) as usize] = frame_start;
                                                    answer_count += 1;
                                                    answers[(answer_count) as usize] = stream_offset;
                                                    answer_count += 1;
                                                    answers[(answer_count) as usize] = channel;
                                                    answer_count += 1;
                                                    answers[(answer_count) as usize] = sequence;
                                                    answer_count += 1;
                                                    answers[(answer_count) as usize] = control;
                                                    answer_count += 1;
                                                    answers[(answer_count) as usize] = payload_length;
                                                    answer_count += 1;
                                                    for payload_index in 0..payload_length {
                                                        answers[(answer_count) as usize] = wire_body[((4 + payload_index)) as usize];
                                                        answer_count += 1;
                                                    }
                                                    assembly_error = 0;
                                                    error_start = frame_start;
                                                    error_expected = (-1);
                                                    if (active_channel[(channel) as usize] != 0) {
                                                        error_start = first_offset[(channel) as usize];
                                                        error_expected = next_sequence[(channel) as usize];
                                                    }
                                                    if ((previous_valid[(channel) as usize] != 0) && (previous_sequence[(channel) as usize] == sequence) && (previous_control[(channel) as usize] == control) && (previous_length[(channel) as usize] == payload_length)) {
                                                        duplicate = 1;
                                                    }
                                                    else {
                                                        duplicate = 0;
                                                    }
                                                    if (duplicate != 0) {
                                                        for payload_index in 0..payload_length {
                                                            if (previous_bytes[(((channel * 32) + payload_index)) as usize] != wire_body[((4 + payload_index)) as usize]) {
                                                                duplicate = 0;
                                                            }
                                                        }
                                                    }
                                                    remember = 0;
                                                    if (control == 4) {
                                                        active_channel[(channel) as usize] = 0;
                                                        previous_valid[(channel) as usize] = 0;
                                                        assembly_length[(channel) as usize] = 0;
                                                    }
                                                    if (control == 0) {
                                                        if (active_channel[(channel) as usize] != 0) {
                                                            assembly_error = 5;
                                                        }
                                                        active_channel[(channel) as usize] = 0;
                                                        previous_valid[(channel) as usize] = 0;
                                                        assembly_length[(channel) as usize] = 0;
                                                    }
                                                    if ((control > 0) && (control < 4) && (duplicate == 0)) {
                                                        if (control == 1) {
                                                            if (active_channel[(channel) as usize] != 0) {
                                                                assembly_error = 1;
                                                            }
                                                            active_channel[(channel) as usize] = 1;
                                                            first_offset[(channel) as usize] = frame_start;
                                                            assembly_length[(channel) as usize] = 0;
                                                            next_sequence[(channel) as usize] = sequence;
                                                        }
                                                        if (active_channel[(channel) as usize] != 0) {
                                                            if (sequence != next_sequence[(channel) as usize]) {
                                                                assembly_error = 3;
                                                            }
                                                            else {
                                                                if ((assembly_length[(channel) as usize] + payload_length) > 128) {
                                                                    assembly_error = 4;
                                                                    active_channel[(channel) as usize] = 0;
                                                                    previous_valid[(channel) as usize] = 0;
                                                                    assembly_length[(channel) as usize] = 0;
                                                                }
                                                                else {
                                                                    for payload_index in 0..payload_length {
                                                                        assembly_bytes[((((channel * 128) + assembly_length[(channel) as usize]) + payload_index)) as usize] = wire_body[((4 + payload_index)) as usize];
                                                                    }
                                                                    assembly_length[(channel) as usize] += payload_length;
                                                                    next_sequence[(channel) as usize] = ((sequence + 1) % 16);
                                                                    remember = 1;
                                                                }
                                                            }
                                                        }
                                                        else {
                                                            assembly_error = 2;
                                                        }
                                                    }
                                                    if (remember != 0) {
                                                        previous_valid[(channel) as usize] = 1;
                                                        previous_sequence[(channel) as usize] = sequence;
                                                        previous_control[(channel) as usize] = control;
                                                        previous_length[(channel) as usize] = payload_length;
                                                        for payload_index in 0..payload_length {
                                                            previous_bytes[(((channel * 32) + payload_index)) as usize] = wire_body[((4 + payload_index)) as usize];
                                                        }
                                                    }
                                                    if (assembly_error != 0) {
                                                        event_count += 1;
                                                        answers[(answer_count) as usize] = 3;
                                                        answer_count += 1;
                                                        answers[(answer_count) as usize] = assembly_error;
                                                        answer_count += 1;
                                                        answers[(answer_count) as usize] = channel;
                                                        answer_count += 1;
                                                        answers[(answer_count) as usize] = error_start;
                                                        answer_count += 1;
                                                        answers[(answer_count) as usize] = stream_offset;
                                                        answer_count += 1;
                                                        answers[(answer_count) as usize] = error_expected;
                                                        answer_count += 1;
                                                        answers[(answer_count) as usize] = sequence;
                                                        answer_count += 1;
                                                    }
                                                    if ((control == 0) || ((control == 3) && (remember != 0))) {
                                                        if (control == 0) {
                                                            message_start = frame_start;
                                                        }
                                                        else {
                                                            message_start = first_offset[(channel) as usize];
                                                        }
                                                        if (control == 0) {
                                                            message_length = payload_length;
                                                        }
                                                        else {
                                                            message_length = assembly_length[(channel) as usize];
                                                        }
                                                        for payload_index in 0..message_length {
                                                            if (control == 0) {
                                                                message_bytes[(payload_index) as usize] = wire_body[((4 + payload_index)) as usize];
                                                            }
                                                            else {
                                                                message_bytes[(payload_index) as usize] = assembly_bytes[(((channel * 128) + payload_index)) as usize];
                                                            }
                                                        }
                                                        event_count += 1;
                                                        answers[(answer_count) as usize] = 2;
                                                        answer_count += 1;
                                                        answers[(answer_count) as usize] = channel;
                                                        answer_count += 1;
                                                        answers[(answer_count) as usize] = message_start;
                                                        answer_count += 1;
                                                        answers[(answer_count) as usize] = stream_offset;
                                                        answer_count += 1;
                                                        answers[(answer_count) as usize] = message_length;
                                                        answer_count += 1;
                                                        for payload_index in 0..message_length {
                                                            answers[(answer_count) as usize] = message_bytes[(payload_index) as usize];
                                                            answer_count += 1;
                                                        }
                                                        active_channel[(channel) as usize] = 0;
                                                        assembly_length[(channel) as usize] = 0;
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                                if (wire_error != 0) {
                                    event_count += 1;
                                    answers[(answer_count) as usize] = 1;
                                    answer_count += 1;
                                    answers[(answer_count) as usize] = wire_error;
                                    answer_count += 1;
                                    answers[(answer_count) as usize] = frame_start;
                                    answer_count += 1;
                                    answers[(answer_count) as usize] = stream_offset;
                                    answer_count += 1;
                                }
                                wire_error = 0;
                                wire_count = 0;
                                escape_pending = 0;
                                frame_start = stream_offset;
                            }
                            else {
                                decoded = byte;
                            }
                        }
                    }
                }
                if (decoded >= 0) {
                    wire_body[(wire_count) as usize] = decoded;
                    wire_count += 1;
                    if (wire_count > 37) {
                        wire_error = 2;
                    }
                }
                if (wire_error != 0) {
                    event_count += 1;
                    answers[(answer_count) as usize] = 1;
                    answer_count += 1;
                    answers[(answer_count) as usize] = wire_error;
                    answer_count += 1;
                    answers[(answer_count) as usize] = frame_start;
                    answer_count += 1;
                    answers[(answer_count) as usize] = stream_offset;
                    answer_count += 1;
                    wire_active = 0;
                    escape_pending = 0;
                    wire_count = 0;
                    frame_start = (-1);
                    if (byte == 126) {
                        wire_active = 1;
                        frame_start = stream_offset;
                    }
                }
                stream_offset += 1;
            }
        }
        else {
            if ((wire_active != 0) && ((wire_count > 0) || (escape_pending != 0))) {
                if (escape_pending != 0) {
                    wire_error = 8;
                }
                else {
                    wire_error = 7;
                }
                event_count += 1;
                answers[(answer_count) as usize] = 1;
                answer_count += 1;
                answers[(answer_count) as usize] = wire_error;
                answer_count += 1;
                answers[(answer_count) as usize] = frame_start;
                answer_count += 1;
                answers[(answer_count) as usize] = stream_offset;
                answer_count += 1;
            }
            wire_active = 0;
            escape_pending = 0;
            wire_count = 0;
            frame_start = (-1);
        }
    }
    answers[(0) as usize] = event_count;
    answers[(answer_count) as usize] = 9;
    answer_count += 1;
    answers[(answer_count) as usize] = stream_offset;
    answer_count += 1;
    answers[(answer_count) as usize] = wire_active;
    answer_count += 1;
    answers[(answer_count) as usize] = frame_start;
    answer_count += 1;
    answers[(answer_count) as usize] = escape_pending;
    answer_count += 1;
    answers[(answer_count) as usize] = wire_count;
    answer_count += 1;
    for body_index in 0..wire_count {
        answers[(answer_count) as usize] = wire_body[(body_index) as usize];
        answer_count += 1;
    }
    for output_index in 0..answer_count {
        output.push((answers[(output_index) as usize]).to_string());
    }
    output.join(" ")
}
