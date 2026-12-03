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
export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let answer_count = 0;
    let assembly_error = 0;
    let body_index = 0;
    let byte = 0;
    let channel = 0;
    let checksum = 0;
    let chunk_index = 0;
    let chunk_length = 0;
    let control = 0;
    let cursor = 0;
    let decoded = 0;
    let duplicate = 0;
    let error_expected = 0;
    let error_start = 0;
    let escape_pending = 0;
    let event_count = 0;
    let frame_start = 0;
    let message_length = 0;
    let message_start = 0;
    let operation = 0;
    let operation_count = 0;
    let operation_index = 0;
    let output_index = 0;
    let payload_index = 0;
    let payload_length = 0;
    let remember = 0;
    let sequence = 0;
    let stream_offset = 0;
    let wire_active = 0;
    let wire_count = 0;
    let wire_error = 0;
    const answers = Array(30000).fill(0);
    const wire_body = Array(38).fill(0);
    const message_bytes = Array(128).fill(0);
    const active_channel = Array(4).fill(0);
    const first_offset = Array(4).fill(0);
    const next_sequence = Array(4).fill(0);
    const assembly_length = Array(4).fill(0);
    const assembly_bytes = Array(512).fill(0);
    const previous_valid = Array(4).fill(0);
    const previous_sequence = Array(4).fill(0);
    const previous_control = Array(4).fill(0);
    const previous_length = Array(4).fill(0);
    const previous_bytes = Array(128).fill(0);
    answer_count = 0;
    answers[answer_count] = 0;
    answer_count += 1;
    operation_count = tokens[0];
    cursor = 1;
    stream_offset = 0;
    frame_start = (-1);
    wire_active = 0;
    escape_pending = 0;
    wire_count = 0;
    event_count = 0;
    for (operation_index = 0; operation_index < operation_count; operation_index++) {
        operation = tokens[cursor];
        cursor += 1;
        if (operation == 0) {
            chunk_length = tokens[cursor];
            cursor += 1;
            for (chunk_index = 0; chunk_index < chunk_length; chunk_index++) {
                byte = tokens[cursor];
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
                                        channel = wire_body[0];
                                        sequence = wire_body[1];
                                        control = wire_body[2];
                                        payload_length = wire_body[3];
                                        if ((channel >= 4) || (sequence >= 16) || (control >= 5) || (payload_length > 32)) {
                                            wire_error = 4;
                                        }
                                        else {
                                            if (wire_count != (payload_length + 5)) {
                                                wire_error = 5;
                                            }
                                            else {
                                                checksum = (((channel + (sequence * 3)) + (control * 5)) + payload_length);
                                                for (payload_index = 0; payload_index < payload_length; payload_index++) {
                                                    checksum += ((payload_index + 1) * wire_body[(4 + payload_index)]);
                                                }
                                                if ((checksum % 256) != wire_body[(wire_count - 1)]) {
                                                    wire_error = 6;
                                                }
                                                else {
                                                    event_count += 1;
                                                    answers[answer_count] = 0;
                                                    answer_count += 1;
                                                    answers[answer_count] = frame_start;
                                                    answer_count += 1;
                                                    answers[answer_count] = stream_offset;
                                                    answer_count += 1;
                                                    answers[answer_count] = channel;
                                                    answer_count += 1;
                                                    answers[answer_count] = sequence;
                                                    answer_count += 1;
                                                    answers[answer_count] = control;
                                                    answer_count += 1;
                                                    answers[answer_count] = payload_length;
                                                    answer_count += 1;
                                                    for (payload_index = 0; payload_index < payload_length; payload_index++) {
                                                        answers[answer_count] = wire_body[(4 + payload_index)];
                                                        answer_count += 1;
                                                    }
                                                    assembly_error = 0;
                                                    error_start = frame_start;
                                                    error_expected = (-1);
                                                    if (active_channel[channel] != 0) {
                                                        error_start = first_offset[channel];
                                                        error_expected = next_sequence[channel];
                                                    }
                                                    if ((previous_valid[channel] != 0) && (previous_sequence[channel] == sequence) && (previous_control[channel] == control) && (previous_length[channel] == payload_length)) {
                                                        duplicate = 1;
                                                    }
                                                    else {
                                                        duplicate = 0;
                                                    }
                                                    if (duplicate != 0) {
                                                        for (payload_index = 0; payload_index < payload_length; payload_index++) {
                                                            if (previous_bytes[((channel * 32) + payload_index)] != wire_body[(4 + payload_index)]) {
                                                                duplicate = 0;
                                                            }
                                                        }
                                                    }
                                                    remember = 0;
                                                    if (control == 4) {
                                                        active_channel[channel] = 0;
                                                        previous_valid[channel] = 0;
                                                        assembly_length[channel] = 0;
                                                    }
                                                    if (control == 0) {
                                                        if (active_channel[channel] != 0) {
                                                            assembly_error = 5;
                                                        }
                                                        active_channel[channel] = 0;
                                                        previous_valid[channel] = 0;
                                                        assembly_length[channel] = 0;
                                                    }
                                                    if ((control > 0) && (control < 4) && (duplicate == 0)) {
                                                        if (control == 1) {
                                                            if (active_channel[channel] != 0) {
                                                                assembly_error = 1;
                                                            }
                                                            active_channel[channel] = 1;
                                                            first_offset[channel] = frame_start;
                                                            assembly_length[channel] = 0;
                                                            next_sequence[channel] = sequence;
                                                        }
                                                        if (active_channel[channel] != 0) {
                                                            if (sequence != next_sequence[channel]) {
                                                                assembly_error = 3;
                                                            }
                                                            else {
                                                                if ((assembly_length[channel] + payload_length) > 128) {
                                                                    assembly_error = 4;
                                                                    active_channel[channel] = 0;
                                                                    previous_valid[channel] = 0;
                                                                    assembly_length[channel] = 0;
                                                                }
                                                                else {
                                                                    for (payload_index = 0; payload_index < payload_length; payload_index++) {
                                                                        assembly_bytes[(((channel * 128) + assembly_length[channel]) + payload_index)] = wire_body[(4 + payload_index)];
                                                                    }
                                                                    assembly_length[channel] += payload_length;
                                                                    next_sequence[channel] = ((sequence + 1) % 16);
                                                                    remember = 1;
                                                                }
                                                            }
                                                        }
                                                        else {
                                                            assembly_error = 2;
                                                        }
                                                    }
                                                    if (remember != 0) {
                                                        previous_valid[channel] = 1;
                                                        previous_sequence[channel] = sequence;
                                                        previous_control[channel] = control;
                                                        previous_length[channel] = payload_length;
                                                        for (payload_index = 0; payload_index < payload_length; payload_index++) {
                                                            previous_bytes[((channel * 32) + payload_index)] = wire_body[(4 + payload_index)];
                                                        }
                                                    }
                                                    if (assembly_error != 0) {
                                                        event_count += 1;
                                                        answers[answer_count] = 3;
                                                        answer_count += 1;
                                                        answers[answer_count] = assembly_error;
                                                        answer_count += 1;
                                                        answers[answer_count] = channel;
                                                        answer_count += 1;
                                                        answers[answer_count] = error_start;
                                                        answer_count += 1;
                                                        answers[answer_count] = stream_offset;
                                                        answer_count += 1;
                                                        answers[answer_count] = error_expected;
                                                        answer_count += 1;
                                                        answers[answer_count] = sequence;
                                                        answer_count += 1;
                                                    }
                                                    if ((control == 0) || ((control == 3) && (remember != 0))) {
                                                        if (control == 0) {
                                                            message_start = frame_start;
                                                        }
                                                        else {
                                                            message_start = first_offset[channel];
                                                        }
                                                        if (control == 0) {
                                                            message_length = payload_length;
                                                        }
                                                        else {
                                                            message_length = assembly_length[channel];
                                                        }
                                                        for (payload_index = 0; payload_index < message_length; payload_index++) {
                                                            if (control == 0) {
                                                                message_bytes[payload_index] = wire_body[(4 + payload_index)];
                                                            }
                                                            else {
                                                                message_bytes[payload_index] = assembly_bytes[((channel * 128) + payload_index)];
                                                            }
                                                        }
                                                        event_count += 1;
                                                        answers[answer_count] = 2;
                                                        answer_count += 1;
                                                        answers[answer_count] = channel;
                                                        answer_count += 1;
                                                        answers[answer_count] = message_start;
                                                        answer_count += 1;
                                                        answers[answer_count] = stream_offset;
                                                        answer_count += 1;
                                                        answers[answer_count] = message_length;
                                                        answer_count += 1;
                                                        for (payload_index = 0; payload_index < message_length; payload_index++) {
                                                            answers[answer_count] = message_bytes[payload_index];
                                                            answer_count += 1;
                                                        }
                                                        active_channel[channel] = 0;
                                                        assembly_length[channel] = 0;
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                                if (wire_error != 0) {
                                    event_count += 1;
                                    answers[answer_count] = 1;
                                    answer_count += 1;
                                    answers[answer_count] = wire_error;
                                    answer_count += 1;
                                    answers[answer_count] = frame_start;
                                    answer_count += 1;
                                    answers[answer_count] = stream_offset;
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
                    wire_body[wire_count] = decoded;
                    wire_count += 1;
                    if (wire_count > 37) {
                        wire_error = 2;
                    }
                }
                if (wire_error != 0) {
                    event_count += 1;
                    answers[answer_count] = 1;
                    answer_count += 1;
                    answers[answer_count] = wire_error;
                    answer_count += 1;
                    answers[answer_count] = frame_start;
                    answer_count += 1;
                    answers[answer_count] = stream_offset;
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
                answers[answer_count] = 1;
                answer_count += 1;
                answers[answer_count] = wire_error;
                answer_count += 1;
                answers[answer_count] = frame_start;
                answer_count += 1;
                answers[answer_count] = stream_offset;
                answer_count += 1;
            }
            wire_active = 0;
            escape_pending = 0;
            wire_count = 0;
            frame_start = (-1);
        }
    }
    answers[0] = event_count;
    answers[answer_count] = 9;
    answer_count += 1;
    answers[answer_count] = stream_offset;
    answer_count += 1;
    answers[answer_count] = wire_active;
    answer_count += 1;
    answers[answer_count] = frame_start;
    answer_count += 1;
    answers[answer_count] = escape_pending;
    answer_count += 1;
    answers[answer_count] = wire_count;
    answer_count += 1;
    for (body_index = 0; body_index < wire_count; body_index++) {
        answers[answer_count] = wire_body[body_index];
        answer_count += 1;
    }
    for (output_index = 0; output_index < answer_count; output_index++) {
        output.push(String(answers[output_index]));
    }
    return output.join(" ");
}
