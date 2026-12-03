# Incremental escaped packet receiver: existing wire/caller interface.
# Input: operation count, then feeds (0 size bytes...) or flushes (1).
# Noise outside a frame is ignored. Flag126 closes and also opens frames;
# consecutive idle flags are silent. Escape125 must precede93 or94, decoded
# by adding32. Invalid escapes discard the frame; a failing flag starts anew.
# Decoded body: channel sequence control size payload... checksum.
# Valid header: channel0..3, sequence0..15, control0..4, size0..32.
# Checksum modulo256: channel+3*sequence+5*control+size+sum((i+1)*payload[i]).
# A body over37 bytes fails immediately. Closing validation checks short body,
# header, exact body size, then checksum in that order. Wire errors retain
# channel consumer state. Flush discards a partial wire frame; no implicit EOF flush.
# Output starts with event count. Physical frame:0 start end channel seq control size bytes...
# Wire error:1 code start end; codes1 bad escape,2 overlong,3 short,4 header,
# 5 length,6 checksum,7 truncated flush,8 dangling-escape flush.
# Message:2 channel first_start end size bytes...; SINGLE control0 emits directly.
# Offsets count all physical bytes from0; end includes the failing/closing byte,
# except a flush end is the next byte offset. Closing flags open the next frame.
# Final snapshot:9 next_offset active start escape_pending raw_size raw_bytes...
# Inactive start is-1; the snapshot preserves an unfinished decoded body/escape.
def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    answers = [0] * 30000
    answer_count = 0
    answers[answer_count] = 0
    answer_count += 1
    operation_count = tokens[0]
    cursor = 1
    stream_offset = 0
    frame_start = -1
    wire_active = 0
    escape_pending = 0
    wire_count = 0
    wire_body = [0] * 38
    message_bytes = [0] * 128
    event_count = 0
    for operation_index in range(operation_count):
        operation = tokens[cursor]
        cursor += 1
        if operation == 0:
            chunk_length = tokens[cursor]
            cursor += 1
            for chunk_index in range(chunk_length):
                byte = tokens[cursor]
                cursor += 1
                decoded = -1
                wire_error = 0
                if wire_active == 0:
                    if byte == 126:
                        wire_active = 1
                        frame_start = stream_offset
                        wire_count = 0
                        escape_pending = 0
                elif escape_pending != 0:
                    if byte == 93 or byte == 94:
                        decoded = byte + 32
                        escape_pending = 0
                    else:
                        wire_error = 1
                elif byte == 125:
                    escape_pending = 1
                elif byte == 126:
                    if wire_count > 0:
                        if wire_count < 5:
                            wire_error = 3
                        else:
                            channel = wire_body[0]
                            sequence = wire_body[1]
                            control = wire_body[2]
                            payload_length = wire_body[3]
                            if channel >= 4 or sequence >= 16 or control >= 5 or (payload_length > 32):
                                wire_error = 4
                            elif wire_count != payload_length + 5:
                                wire_error = 5
                            else:
                                checksum = channel + sequence * 3 + control * 5 + payload_length
                                for payload_index in range(payload_length):
                                    checksum += (payload_index + 1) * wire_body[4 + payload_index]
                                if checksum % 256 != wire_body[wire_count - 1]:
                                    wire_error = 6
                                else:
                                    event_count += 1
                                    answers[answer_count] = 0
                                    answer_count += 1
                                    answers[answer_count] = frame_start
                                    answer_count += 1
                                    answers[answer_count] = stream_offset
                                    answer_count += 1
                                    answers[answer_count] = channel
                                    answer_count += 1
                                    answers[answer_count] = sequence
                                    answer_count += 1
                                    answers[answer_count] = control
                                    answer_count += 1
                                    answers[answer_count] = payload_length
                                    answer_count += 1
                                    for payload_index in range(payload_length):
                                        answers[answer_count] = wire_body[4 + payload_index]
                                        answer_count += 1
                                    if control == 0:
                                        message_start = frame_start
                                        message_length = payload_length
                                        for payload_index in range(payload_length):
                                            message_bytes[payload_index] = wire_body[4 + payload_index]
                                        event_count += 1
                                        answers[answer_count] = 2
                                        answer_count += 1
                                        answers[answer_count] = channel
                                        answer_count += 1
                                        answers[answer_count] = message_start
                                        answer_count += 1
                                        answers[answer_count] = stream_offset
                                        answer_count += 1
                                        answers[answer_count] = message_length
                                        answer_count += 1
                                        for payload_index in range(message_length):
                                            answers[answer_count] = message_bytes[payload_index]
                                            answer_count += 1
                    if wire_error != 0:
                        event_count += 1
                        answers[answer_count] = 1
                        answer_count += 1
                        answers[answer_count] = wire_error
                        answer_count += 1
                        answers[answer_count] = frame_start
                        answer_count += 1
                        answers[answer_count] = stream_offset
                        answer_count += 1
                    wire_error = 0
                    wire_count = 0
                    escape_pending = 0
                    frame_start = stream_offset
                else:
                    decoded = byte
                if decoded >= 0:
                    wire_body[wire_count] = decoded
                    wire_count += 1
                    if wire_count > 37:
                        wire_error = 2
                if wire_error != 0:
                    event_count += 1
                    answers[answer_count] = 1
                    answer_count += 1
                    answers[answer_count] = wire_error
                    answer_count += 1
                    answers[answer_count] = frame_start
                    answer_count += 1
                    answers[answer_count] = stream_offset
                    answer_count += 1
                    wire_active = 0
                    escape_pending = 0
                    wire_count = 0
                    frame_start = -1
                    if byte == 126:
                        wire_active = 1
                        frame_start = stream_offset
                stream_offset += 1
        else:
            if wire_active != 0 and (wire_count > 0 or escape_pending != 0):
                if escape_pending != 0:
                    wire_error = 8
                else:
                    wire_error = 7
                event_count += 1
                answers[answer_count] = 1
                answer_count += 1
                answers[answer_count] = wire_error
                answer_count += 1
                answers[answer_count] = frame_start
                answer_count += 1
                answers[answer_count] = stream_offset
                answer_count += 1
            wire_active = 0
            escape_pending = 0
            wire_count = 0
            frame_start = -1
    answers[0] = event_count
    answers[answer_count] = 9
    answer_count += 1
    answers[answer_count] = stream_offset
    answer_count += 1
    answers[answer_count] = wire_active
    answer_count += 1
    answers[answer_count] = frame_start
    answer_count += 1
    answers[answer_count] = escape_pending
    answer_count += 1
    answers[answer_count] = wire_count
    answer_count += 1
    for body_index in range(wire_count):
        answers[answer_count] = wire_body[body_index]
        answer_count += 1
    for output_index in range(answer_count):
        emit(answers[output_index])
    return " ".join(output)
