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
static char output[131072];
static void emit_text(const char *text) {
    if (output[0] != 0) strcat(output, " ");
    strcat(output, text);
}
static void emit_number(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    emit_text(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    output[0] = 0;
    long long tokens[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        tokens[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long answer_count = 0;
    long long assembly_error = 0;
    long long body_index = 0;
    long long byte = 0;
    long long channel = 0;
    long long checksum = 0;
    long long chunk_index = 0;
    long long chunk_length = 0;
    long long control = 0;
    long long cursor = 0;
    long long decoded = 0;
    long long duplicate = 0;
    long long error_expected = 0;
    long long error_start = 0;
    long long escape_pending = 0;
    long long event_count = 0;
    long long frame_start = 0;
    long long message_length = 0;
    long long message_start = 0;
    long long operation = 0;
    long long operation_count = 0;
    long long operation_index = 0;
    long long output_index = 0;
    long long payload_index = 0;
    long long payload_length = 0;
    long long remember = 0;
    long long sequence = 0;
    long long stream_offset = 0;
    long long wire_active = 0;
    long long wire_count = 0;
    long long wire_error = 0;
    long long answers[30000] = {0};
    long long wire_body[38] = {0};
    long long message_bytes[128] = {0};
    long long active_channel[4] = {0};
    long long first_offset[4] = {0};
    long long next_sequence[4] = {0};
    long long assembly_length[4] = {0};
    long long assembly_bytes[512] = {0};
    long long previous_valid[4] = {0};
    long long previous_sequence[4] = {0};
    long long previous_control[4] = {0};
    long long previous_length[4] = {0};
    long long previous_bytes[128] = {0};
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
        emit_number(answers[output_index]);
    }
    return output;
}
