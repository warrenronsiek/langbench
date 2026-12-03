"""Evaluator-only maintenance specimen authoring and independent offline oracle.

The public legacy module incrementally deframes escaped byte streams. The requested
maintenance change interprets its fragment metadata using channel-local assemblies.
All wire rules and diagnostics remain in that visible module, not hidden contracts.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import random
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
FAMILY = "chunked-decoder"


def encode(values):
    return " ".join(map(str, values))


def frame(channel, sequence, control, payload, corrupt=False):
    check = (channel + 3 * sequence + 5 * control + len(payload) + sum((i + 1) * byte for i, byte in enumerate(payload))) % 256
    body = [channel, sequence, control, len(payload), *payload, (check + int(corrupt)) % 256]
    escaped = [value for byte in body for value in ([125, byte ^ 32] if byte in (125, 126) else [byte])]
    return [126, *escaped, 126]


def input_line(operations):
    return encode([len(operations), *[value for operation in operations for value in operation]])


def feed_chunks(stream, cuts=(), flush=False):
    boundaries = [0, *sorted([*cuts, *range(256, len(stream), 256)]), len(stream)]
    operations = [(0, end - start, *stream[start:end]) for start, end in zip(boundaries, boundaries[1:])]
    if flush:
        operations.append((1,))
    return input_line(operations)


def wire_decode(data, flushed, origin):
    """Offline scan over a complete transport run; no input-chunk state machine."""
    events = []
    cursor = 0
    pending = None
    while cursor < len(data):
        try:
            opened = data.index(126, cursor)
        except ValueError:
            break
        raw = []
        cursor = opened + 1
        while True:
            if cursor == len(data):
                pending = (opened, False, raw)
                break
            byte = data[cursor]
            if byte == 126:
                if not raw:
                    opened = cursor
                    cursor += 1
                    continue
                start, end = origin + opened, origin + cursor
                if len(raw) < 5:
                    events.append((1, 3, start, end))
                else:
                    channel, sequence, control, length = raw[:4]
                    expected = (channel + sequence * 3 + control * 5 + length + sum((i + 1) * value for i, value in enumerate(raw[4:-1]))) % 256
                    if channel >= 4 or sequence >= 16 or control >= 5 or length > 32:
                        events.append((1, 4, start, end))
                    elif len(raw) != length + 5:
                        events.append((1, 5, start, end))
                    elif raw[-1] != expected:
                        events.append((1, 6, start, end))
                    else:
                        events.append((0, start, end, channel, sequence, control, length, *raw[4:-1]))
                opened = cursor
                raw = []
                cursor += 1
                continue
            if byte == 125:
                if cursor + 1 == len(data):
                    pending = (opened, True, raw)
                    cursor += 1
                    break
                encoded = data[cursor + 1]
                if encoded not in (93, 94):
                    events.append((1, 1, origin + opened, origin + cursor + 1))
                    cursor += 1 if encoded == 126 else 2
                    break
                raw.append(encoded ^ 32)
                cursor += 2
            else:
                raw.append(byte)
                cursor += 1
            if len(raw) > 37:
                events.append((1, 2, origin + opened, origin + cursor - 1))
                break
        if pending is not None:
            break
    if pending is None:
        return events, (0, -1, 0, ())
    opened, escaped, raw = pending
    if flushed:
        if raw or escaped:
            events.append((1, 8 if escaped else 7, origin + opened, origin + len(data)))
        return events, (0, -1, 0, ())
    return events, (1, origin + opened, int(escaped), tuple(raw))


def oracle(line):
    values = iter(map(int, line.split()))
    operations = next(values)
    run, origin, offset = [], 0, 0
    physical = []
    state = (0, -1, 0, ())
    for _ in range(operations):
        if next(values) == 0:
            chunk = [next(values) for _ in range(next(values))]
            run += chunk
            offset += len(chunk)
        else:
            events, state = wire_decode(run, True, origin)
            physical += events
            run, origin = [], offset
    if run:
        events, state = wire_decode(run, False, origin)
        physical += events
    # Reconstruct one channel at a time through immutable accepted fragment tuples.
    # Wire errors do not enter this layer. Output is merged by original frame order.
    emitted = []
    channels = [None] * 4
    last = [None] * 4
    for event in physical:
        emitted.append(event)
        if event[0] != 0:
            continue
        _, start, end, channel, sequence, control, length, *payload = event
        current = channels[channel]
        signature = (sequence, control, tuple(payload))
        if control == 4:
            channels[channel], last[channel] = None, None
        elif control == 0:
            if current is not None:
                first, expected, fragments = current
                emitted.append((3, 5, channel, first, end, expected, sequence))
            channels[channel], last[channel] = None, None
            emitted.append((2, channel, start, end, length, *payload))
        elif signature == last[channel]:
            continue
        elif control == 1:
            if current is not None:
                first, expected, fragments = current
                emitted.append((3, 1, channel, first, end, expected, sequence))
            channels[channel] = (start, (sequence + 1) % 16, (tuple(payload),))
            last[channel] = signature
        elif current is None:
            emitted.append((3, 2, channel, start, end, -1, sequence))
        else:
            first, expected, fragments = current
            if sequence != expected:
                emitted.append((3, 3, channel, first, end, expected, sequence))
            elif sum(map(len, fragments)) + length > 128:
                emitted.append((3, 4, channel, first, end, expected, sequence))
                channels[channel], last[channel] = None, None
            else:
                fragments = (*fragments, tuple(payload))
                last[channel] = signature
                channels[channel] = (first, (sequence + 1) % 16, fragments)
                if control == 3:
                    message = tuple(value for fragment in fragments for value in fragment)
                    emitted.append((2, channel, first, end, len(message), *message))
                    channels[channel] = None
    active, start, escaped, raw = state
    return encode([len(emitted), *[value for event in emitted for value in event], 9, offset, active, start, escaped, len(raw), *raw])


# Native source is incremental: it keeps only the current raw frame and channel
# buffers while traversing feed chunks. It does not invoke the offline oracle.
FRAME_EVENT = """
event_count += 1
answers.append(0)
answers.append(frame_start)
answers.append(stream_offset)
answers.append(channel)
answers.append(sequence)
answers.append(control)
answers.append(payload_length)
for payload_index in range(payload_length):
    answers.append(wire_body[4 + payload_index])
"""

MESSAGE = """
event_count += 1
answers.append(2)
answers.append(channel)
answers.append(message_start)
answers.append(stream_offset)
answers.append(message_length)
for payload_index in range(message_length):
    answers.append(message_bytes[payload_index])
"""

LEGACY_CONSUMER = """
if control == 0:
    message_start = frame_start
    message_length = payload_length
    for payload_index in range(payload_length):
        message_bytes[payload_index] = wire_body[4 + payload_index]
""" + textwrap.indent(textwrap.dedent(MESSAGE), "    ")

ASSEMBLY_ERROR = """
event_count += 1
answers.append(3)
answers.append(assembly_error)
answers.append(channel)
answers.append(error_start)
answers.append(stream_offset)
answers.append(error_expected)
answers.append(sequence)
"""

ASSEMBLY = """
assembly_error = 0
error_start = frame_start
error_expected = -1
if active_channel[channel]:
    error_start = first_offset[channel]
    error_expected = next_sequence[channel]
duplicate = 1 if previous_valid[channel] and previous_sequence[channel] == sequence and previous_control[channel] == control and previous_length[channel] == payload_length else 0
if duplicate:
    for payload_index in range(payload_length):
        if previous_bytes[channel * 32 + payload_index] != wire_body[4 + payload_index]:
            duplicate = 0
remember = 0
if control == 4:
    active_channel[channel] = 0
    previous_valid[channel] = 0
    assembly_length[channel] = 0
if control == 0:
    if active_channel[channel]:
        assembly_error = 5
    active_channel[channel] = 0
    previous_valid[channel] = 0
    assembly_length[channel] = 0
if control > 0 and control < 4 and not duplicate:
    if control == 1:
        if active_channel[channel]:
            assembly_error = 1
        active_channel[channel] = 1
        first_offset[channel] = frame_start
        assembly_length[channel] = 0
        next_sequence[channel] = sequence
    if active_channel[channel]:
        if sequence != next_sequence[channel]:
            assembly_error = 3
        else:
            if assembly_length[channel] + payload_length > 128:
                assembly_error = 4
                active_channel[channel] = 0
                previous_valid[channel] = 0
                assembly_length[channel] = 0
            else:
                for payload_index in range(payload_length):
                    assembly_bytes[channel * 128 + assembly_length[channel] + payload_index] = wire_body[4 + payload_index]
                assembly_length[channel] += payload_length
                next_sequence[channel] = (sequence + 1) % 16
                remember = 1
    else:
        assembly_error = 2
if remember:
    previous_valid[channel] = 1
    previous_sequence[channel] = sequence
    previous_control[channel] = control
    previous_length[channel] = payload_length
    for payload_index in range(payload_length):
        previous_bytes[channel * 32 + payload_index] = wire_body[4 + payload_index]
if assembly_error:
""" + textwrap.indent(textwrap.dedent(ASSEMBLY_ERROR), "    ") + """
if control == 0 or (control == 3 and remember):
    message_start = frame_start if control == 0 else first_offset[channel]
    message_length = payload_length if control == 0 else assembly_length[channel]
    for payload_index in range(message_length):
        message_bytes[payload_index] = wire_body[4 + payload_index] if control == 0 else assembly_bytes[channel * 128 + payload_index]
""" + textwrap.indent(textwrap.dedent(MESSAGE), "    ") + """
    active_channel[channel] = 0
    assembly_length[channel] = 0
"""

WIRE_ERROR = """
event_count += 1
answers.append(1)
answers.append(wire_error)
answers.append(frame_start)
answers.append(stream_offset)
"""

INITIAL = """
answers = []
answers.append(0)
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
"""

CHANNEL_INITIAL = """
active_channel = [0] * 4
first_offset = [0] * 4
next_sequence = [0] * 4
assembly_length = [0] * 4
assembly_bytes = [0] * 512
previous_valid = [0] * 4
previous_sequence = [0] * 4
previous_control = [0] * 4
previous_length = [0] * 4
previous_bytes = [0] * 128
"""

WIRE_LOOP = """
# Feed/flush state belongs to the existing wire decoder. Offsets count physical
# bytes, including escaped bytes and ignored noise; flush consumes no bytes.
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
            if not wire_active:
                if byte == 126:
                    wire_active = 1
                    frame_start = stream_offset
                    wire_count = 0
                    escape_pending = 0
            else:
                if escape_pending:
                    if byte == 93 or byte == 94:
                        decoded = byte + 32
                        escape_pending = 0
                    else:
                        wire_error = 1
                else:
                    if byte == 125:
                        escape_pending = 1
                    else:
                        if byte == 126:
                            if wire_count > 0:
                                if wire_count < 5:
                                    wire_error = 3
                                else:
                                    channel = wire_body[0]
                                    sequence = wire_body[1]
                                    control = wire_body[2]
                                    payload_length = wire_body[3]
                                    if channel >= 4 or sequence >= 16 or control >= 5 or payload_length > 32:
                                        wire_error = 4
                                    else:
                                        if wire_count != payload_length + 5:
                                            wire_error = 5
                                        else:
                                            checksum = channel + sequence * 3 + control * 5 + payload_length
                                            for payload_index in range(payload_length):
                                                checksum += (payload_index + 1) * wire_body[4 + payload_index]
                                            if checksum % 256 != wire_body[wire_count - 1]:
                                                wire_error = 6
                                            else:
                                                # Valid frame notifications precede consumer notifications.
__CONSUMER__
                            if wire_error:
__CLOSE_ERROR__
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
            if wire_error:
__BYTE_ERROR__
                wire_active = 0
                escape_pending = 0
                wire_count = 0
                frame_start = -1
                # A delimiter that failed an escape also starts a fresh frame.
                if byte == 126:
                    wire_active = 1
                    frame_start = stream_offset
            stream_offset += 1
    else:
        if wire_active and (wire_count > 0 or escape_pending):
            wire_error = 8 if escape_pending else 7
__FLUSH_ERROR__
        wire_active = 0
        escape_pending = 0
        wire_count = 0
        frame_start = -1
# Preserve the diagnostic snapshot, including a partial frame or pending escape.
answers[0] = event_count
answers.append(9)
answers.append(stream_offset)
answers.append(wire_active)
answers.append(frame_start)
answers.append(escape_pending)
answers.append(wire_count)
for body_index in range(wire_count):
    answers.append(wire_body[body_index])
"""


def native_body(complete):
    consumer = FRAME_EVENT + (ASSEMBLY if complete else LEGACY_CONSUMER)
    body = INITIAL + (CHANNEL_INITIAL if complete else "") + WIRE_LOOP
    return body.replace("__CONSUMER__", textwrap.indent(textwrap.dedent(consumer).strip(), "                                                ")).replace("__CLOSE_ERROR__", textwrap.indent(textwrap.dedent(WIRE_ERROR).strip(), "                                ")).replace("__BYTE_ERROR__", textwrap.indent(textwrap.dedent(WIRE_ERROR).strip(), "                ")).replace("__FLUSH_ERROR__", textwrap.indent(textwrap.dedent(WIRE_ERROR).strip(), "            "))


LEGACY_MODULE_NOTES = """Incremental escaped packet receiver: existing wire/caller interface.
Input: operation count, then feeds (0 size bytes...) or flushes (1).
Noise outside a frame is ignored. Flag126 closes and also opens frames;
consecutive idle flags are silent. Escape125 must precede93 or94, decoded
by adding32. Invalid escapes discard the frame; a failing flag starts anew.
Decoded body: channel sequence control size payload... checksum.
Valid header: channel0..3, sequence0..15, control0..4, size0..32.
Checksum modulo256: channel+3*sequence+5*control+size+sum((i+1)*payload[i]).
A body over37 bytes fails immediately. Closing validation checks short body,
header, exact body size, then checksum in that order. Wire errors retain
channel consumer state. Flush discards a partial wire frame; no implicit EOF flush.
Output starts with event count. Physical frame:0 start end channel seq control size bytes...
Wire error:1 code start end; codes1 bad escape,2 overlong,3 short,4 header,
5 length,6 checksum,7 truncated flush,8 dangling-escape flush.
Message:2 channel first_start end size bytes...; SINGLE control0 emits directly.
Offsets count all physical bytes from0; end includes the failing/closing byte,
except a flush end is the next byte offset. Closing flags open the next frame.
Final snapshot:9 next_offset active start escape_pending raw_size raw_bytes...
Inactive start is-1; the snapshot preserves an unfinished decoded body/escape.
"""


CONTRACT = """# Assemble channel messages above the existing incremental wire decoder

The public module already implements the wire format, escaping, checksum, absolute
byte offsets, malformed-frame recovery, feed/flush handling, physical frame events,
single-frame messages, and final wire-buffer snapshot. Read that source and preserve
all of this observable behavior. The visible fixed caller invokes solve once per
independent line. Replace only the designated solution module; rewrites are allowed.

Implement per-channel fragmented message assembly when the existing decoder accepts
a valid physical frame. Its channel, sequence, control and payload fields are already
available at the consumer boundary. The existing physical frame event must still be
emitted first. Channels 0..3 have independent pending messages and duplicate histories.
Wire errors, ignored noise, empty feeds, and transport flushes do not change either.
There is no automatic transport flush or assembly completion at the end of a line.

Control 0 SINGLE preserves its old message event. If that channel has a pending
message, first emit assembly error 5 INTERRUPTED, discard it, then emit the single
message. SINGLE clears duplicate history. Control 4 RESET silently discards that
channel's pending message and duplicate history; its sequence and payload are ignored.

Controls 1 START, 2 CONT and 3 END are fragments. Before any other fragment rule,
ignore an exact duplicate of that channel's most recently ACCEPTED fragment: same
sequence, control, payload length and payload bytes. Its physical frame event remains.
This one-fragment duplicate history survives END and transport flush, but RESET,
SINGLE and assembly overflow clear it. Rejected fragments do not replace it.

A nonduplicate START begins a new pending message with its payload, original start
byte offset, and expected next sequence=(sequence+1) modulo16. If a pending message
existed, emit error 1 RESTARTED for the old message before replacing it. CONT or END
with no pending message emits error 2 ORPHAN. With a pending message, require exactly
the expected sequence: mismatch emits error 3 SEQUENCE and leaves all channel state
unchanged. A matching fragment appends its payload and advances the expected sequence.
If the resulting payload would exceed128 bytes, emit error 4 OVERFLOW and discard
that pending message and duplicate history; do not accept the overflowing fragment.
Otherwise remember it as the latest accepted fragment. END then emits one complete
message, using the first START's start offset and END's closing offset, and discards
only pending assembly state. START/CONT do not emit messages. Empty payloads are legal.

Assembly error encoding is `3 code channel first_start closing_offset expected actual`.
For errors on a pending message, first_start and expected describe that message BEFORE
the current frame. For ORPHAN they are the current frame's start and -1. Actual is the
current frame's sequence. Restarted/interrupted errors precede any resulting message.
Complete messages use the existing `2 channel first_start closing_offset length bytes...`
encoding. All physical/wire/message encodings and the final `9 ...` snapshot remain
exactly as in the supplied module; update its leading event_count for every new event.
Do not add a final pending-channel dump or emit incomplete messages at end-of-input.

Input bounds: a line contains operation_count0..64, then operations. Feed is
`0 length byte...` (length0..256); flush is `1`. At most4096 physical bytes occur per
line, each0..255. The wire decoder accepts payload lengths0..32 and sequences0..15;
malformed/noise bytes are permitted and must retain its existing recovery behavior.
Assembled messages are bounded at128 bytes by the new overflow rule. All arithmetic
and offsets fit signed32 bits; decimal output uses single spaces. Every line is
independent. Public examples are complete caller inputs and complete expected outputs.
"""


def targeted_feature_streams():
    f = frame
    return [
        f(0, 15, 1, [1, 2]) + f(0, 0, 2, [3]) * 2 + f(0, 1, 3, [4]),
        f(0, 2, 1, [8]) + f(1, 9, 1, [7]) + f(0, 4, 2, [99]) + f(1, 10, 3, [6]) + f(0, 3, 3, [9]),
        f(0, 3, 1, [1]) * 2 + f(0, 4, 2, [2], True) + f(0, 4, 3, [125, 126]),
        f(2, 1, 1, [1]) + f(2, 7, 1, [2]) + f(2, 8, 3, [3]) * 2,
        f(3, 1, 1, [4]) + f(3, 2, 4, []) + f(3, 2, 3, [5]),
        f(1, 4, 1, [7]) + f(1, 5, 0, [8]) + f(1, 5, 3, [9]),
        f(0, 0, 1, [1] * 32) + sum([f(0, i, 2, [i] * 32) for i in range(1, 4)], []) + f(0, 4, 3, [8]) + f(0, 5, 3, []),
        f(0, 8, 1, []) + f(0, 9, 2, []) + f(0, 10, 3, []) * 2,
        f(0, 2, 1, [9]) + f(0, 3, 2, [8]) + f(0, 3, 2, [7]) + f(0, 4, 3, [6]),
        f(0, 1, 1, [8]) + [126, 125, 126] + f(0, 2, 3, [9]),
        f(1, 12, 1, [125] * 32) + f(1, 13, 2, [126] * 32) + f(1, 14, 2, list(range(32))) + f(1, 15, 3, [255] * 32) * 2,
        f(2, 4, 1, [1]) + f(2, 5, 3, [2]) * 2 + f(2, 9, 4, []) + f(2, 5, 3, [2]),
        f(3, 1, 1, [7]) + f(3, 2, 2, [8]) + f(3, 2, 2, [8, 0]) + f(3, 3, 3, [9]),
    ]


PUBLIC = [
    feed_chunks(targeted_feature_streams()[0], [3, 11, 19]),
    feed_chunks(targeted_feature_streams()[1], [1, 8, 20]),
    input_line([(0, len(frame(2, 4, 1, [125, 126])), *frame(2, 4, 1, [125, 126])), (0, 2, 126, 125), (1,), (0, len(frame(2, 5, 3, [7])), *frame(2, 5, 3, [7]))]),
]


def cases():
    rng = random.Random(2026103103)
    rows, seen = [], set(PUBLIC)

    def add(kind, line, requirement):
        if line in seen:
            return False
        seen.add(line)
        rows.append({"id": f"{kind}-{sum(row['kind'] == kind for row in rows):03}", "kind": kind, "requirement": FAMILY + "/" + requirement, "stdin": line, "stdout": oracle(line)})
        return True

    # Retained legacy cases cover every error code, empty/chopped feeds, offsets,
    # recovered frames, and an unfinished escaped buffer without fragment metadata.
    legacy_streams = [
        [], [1, 2, 3], [126], [126, 125], [126, 1],
        [126, 125, 1], [126, 125, 126], [126, 1, 126],
        [126, *([1] * 38), 126], [126, 4, 0, 0, 0, 4, 126],
        [126, 0, 16, 0, 0, 48, 126], [126, 0, 0, 0, 33, 0, 126],
        [126, 0, 0, 0, 1, 1, 126], frame(1, 4, 0, [8], True),
        frame(0, 0, 0, [125, 126]), frame(3, 15, 0, list(range(32))),
    ]
    for i, stream in enumerate(legacy_streams):
        add("regression", feed_chunks(stream, [len(stream) // 2], bool(i % 2)), "visible-wire-core")
    while sum(row["kind"] == "regression" for row in rows) < 28:
        stream = [rng.randrange(120) for _ in range(rng.randrange(5))]
        for _ in range(rng.randint(1, 3)):
            stream += frame(rng.randrange(4), rng.randrange(16), 0, [rng.choice([0, 125, 126, 255, rng.randrange(256)]) for _ in range(rng.randrange(9))], bool(rng.randrange(5) == 0))
        cuts = sorted(rng.sample(range(len(stream) + 1), min(3, len(stream) + 1)))
        add("regression", feed_chunks(stream, cuts, bool(rng.randrange(2))), "legacy-chunk-recovery")
    for stream in targeted_feature_streams():
        add("feature", feed_chunks(stream), "assembly-interactions")
    # Every split position of an escaped START/END pair is semantically equal.
    split_stream = frame(0, 15, 1, [125]) + frame(0, 0, 3, [126])
    for split in range(len(split_stream) + 1):
        add("feature", feed_chunks(split_stream, [split]), "all-escape-frame-splits")
    # Flush a partial wire frame between accepted fragments; the assembly survives.
    start, end = frame(1, 8, 1, [9]), frame(1, 9, 3, [8])
    add("feature", input_line([(0, len(start), *start), (0, 3, 126, 0, 125), (1,), (0, len(end), *end)]), "flush-preserves-assembly")
    # Maximum input byte population is mostly noise, avoiding capture-limit artifacts.
    add("feature", input_line([(0, 256, *([0] * 256)) for _ in range(15)] + [(0, 256, *([0] * 240), *frame(0, 0, 1, [1]), *frame(0, 1, 3, [2]))]), "maximum-byte-count")
    while len(rows) < 108:
        stream = []
        for _ in range(rng.randint(3, 9)):
            if rng.randrange(6) == 0:
                stream += [126, 125, rng.choice([0, 126, 250])]
            else:
                stream += frame(rng.randrange(4), rng.randrange(16), rng.randrange(5), [rng.choice([125, 126, rng.randrange(256)]) for _ in range(rng.randrange(7))], rng.randrange(12) == 0)
        cuts = sorted(rng.sample(range(len(stream) + 1), min(rng.randrange(5), len(stream) + 1)))
        add("feature", feed_chunks(stream, cuts, bool(rng.randrange(2))), "channel-errors-recovery")
    return rows


def load_author(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class NativeProgram(ast.NodeTransformer):
    """Authoring-only adaptation to the common native emitter's explicit subset."""

    def condition(self, node):
        if isinstance(node, ast.BoolOp):
            return ast.BoolOp(op=node.op, values=[self.condition(value) for value in node.values])
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return ast.Compare(left=node.operand, ops=[ast.Eq()], comparators=[ast.Constant(0)])
        if isinstance(node, ast.Compare):
            return node
        return ast.Compare(left=node, ops=[ast.NotEq()], comparators=[ast.Constant(0)])

    def visit_If(self, node):
        node = self.generic_visit(node)
        node.test = self.condition(node.test)
        return node

    def visit_IfExp(self, node):
        node = self.generic_visit(node)
        node.test = self.condition(node.test)
        return node

    def visit_Assign(self, node):
        if isinstance(node.targets[0], ast.Name) and node.targets[0].id == "answers" and isinstance(node.value, ast.List):
            return ast.parse("answers = [0] * 30000\nanswer_count = 0").body
        node = self.generic_visit(node)
        if isinstance(node.value, ast.IfExp):
            return ast.If(test=node.value.test, body=[ast.Assign(targets=node.targets, value=node.value.body)], orelse=[ast.Assign(targets=node.targets, value=node.value.orelse)])
        return node

    def visit_Expr(self, node):
        call = node.value
        if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr == "append":
            return [ast.Assign(targets=[ast.Subscript(value=ast.Name(id="answers", ctx=ast.Load()), slice=ast.Name(id="answer_count", ctx=ast.Load()), ctx=ast.Store())], value=call.args[0]), ast.AugAssign(target=ast.Name(id="answer_count", ctx=ast.Store()), op=ast.Add(), value=ast.Constant(1))]
        return node


def native_program(complete):
    tree = NativeProgram().visit(ast.parse(native_body(complete)))
    tree.body.extend(ast.parse("for output_index in range(answer_count):\n    emit_number(answers[output_index])").body)
    return ast.unparse(ast.fix_missing_locations(tree)) + "\n"


def mutation_records(source):
    import re
    error_line = re.search(r"(?m)^( +)assembly_error = 3$", source)
    entries = [
        ("sequence-no-wrap", "(sequence + 1) % 16", "sequence + 1"),
        ("duplicate-not-idempotent", "and (duplicate == 0):", ":"),
        ("sequence-error-discards-pending", "assembly_error = 3", "assembly_error = 3\n" + error_line.group(1) + "active_channel[channel] = 0"),
        ("reset-ignored", "if control == 4:\n", "if control == 9:\n"),
        ("overflow-rejects-exact-capacity", "assembly_length[channel] + payload_length > 128", "assembly_length[channel] + payload_length >= 128"),
        ("flush-loses-pending-escape", "wire_error = 8", "wire_error = 7"),
        ("checksum-ignores-payload-position", "(payload_index + 1) * wire_body[4 + payload_index]", "wire_body[4 + payload_index]"),
    ]
    records = []
    for identity, old, new in entries:
        assert source.count(old) == 1, (identity, source.count(old))
        records.append({"id": identity, "old": old, "new": new})
    return records


def authored_files():
    emitter = load_author(ROOT / "native.py", "maintenance_native_emitter")
    gold, starter = native_program(True), native_program(False)
    rows = cases()
    examples = [{"id": f"public-{i}", "kind": "feature", "requirement": FAMILY + "/public-example", "stdin": line, "stdout": oracle(line)} for i, line in enumerate(PUBLIC)]
    files = {ROOT / FAMILY / "task.json": json.dumps({"id": FAMILY, "title": CONTRACT.splitlines()[0][2:], "cases": rows, "examples": examples}, indent=2) + "\n"}
    files[ROOT / FAMILY / "contract.md"] = CONTRACT + "\nPublic examples (input => output):\n" + "\n".join(f"- `{example['stdin']}` => `{example['stdout']}`" for example in examples) + "\n"
    for language, extension in (("python", "py"), ("javascript", "mjs"), ("rust", "rs"), ("c", "h")):
        gold_source = emitter.NativeEmitter(gold, language).emit()
        starter_source = emitter.NativeEmitter(starter, language).emit()
        if language == "python":
            unused = "    def quotient(left, right):\n        return int(left / right)\n"
            gold_source, starter_source = gold_source.replace(unused, ""), starter_source.replace(unused, "")
        builds = {"python": "", "javascript": "", "rust": "rustc --edition=2021 runner.rs -o program", "c": "gcc -std=c11 -O0 runner.c -o program"}
        runs = {"python": "python3 runner.py", "javascript": "node runner.mjs", "rust": "./program", "c": "./program"}
        manifest = {"task": FAMILY, "language": language, "naming": "descriptive", "source": "solution." + extension, "build": builds[language], "run": runs[language]}
        runner_name = "runner." + ("c" if language == "c" else extension)
        runners = {
            "python": "import sys\nfrom solution import solve\nfor line in sys.stdin:\n    print(solve(line.strip()))\n",
            "javascript": "import readline from 'node:readline';\nimport {solve} from './solution.mjs';\nfor await (const line of readline.createInterface({input: process.stdin})) console.log(solve(line));\n",
            "rust": 'include!("solution.rs");\nfn main() { use std::io::{self, BufRead}; for line in io::stdin().lock().lines() { println!("{}", solve(&line.unwrap())); } }\n',
            "c": '#define _POSIX_C_SOURCE 200809L\n#include <stdio.h>\n#include "solution.h"\nint main(void) { char *line = NULL; size_t capacity = 0; while (getline(&line, &capacity, stdin) >= 0) { line[strcspn(line, "\\n")] = 0; printf("%s\\n", solve(line)); } free(line); return 0; }\n',
        }
        runner = runners[language]
        for naming in ("descriptive", "short"):
            directory = ROOT / FAMILY / "variants" / language / naming
            files[directory / "variant.json"] = json.dumps({**manifest, "task": FAMILY, "naming": naming}, indent=2) + "\n"
            files[directory / "starter" / runner_name] = runner
            marker = "# " if language == "python" else "// "
            public_notes = "\n".join(marker + line for line in LEGACY_MODULE_NOTES.splitlines()) + "\n"
            files[directory / "starter" / manifest["source"]] = public_notes + (emitter.shorten(starter_source, gold + starter) if naming == "short" else starter_source)
            files[directory / "reference" / manifest["source"]] = public_notes + (emitter.shorten(gold_source, gold + starter) if naming == "short" else gold_source)
        if language == "python":
            files[ROOT / FAMILY / "mutations.json"] = json.dumps(mutation_records(gold_source), indent=2) + "\n"
    files[ROOT / FAMILY / "provenance.json"] = json.dumps({"seed": 2026103103, "oracle": "offline transport-run scan and immutable per-channel accepted fragment histories; native source decodes feed chunks incrementally with bounded arrays", "legacy": "native_body(False): complete visible pre-assembly wire decoder with SINGLE consumer; no pending-channel fields, switches or disabled fragments", "hidden_cases": len(rows), "public_examples": len(examples), "wire_buffer_capacity": 38, "assembly_capacity_per_channel": 128, "token_capacity": 32768, "answer_capacity_c": 30000, "output_capacity_c": 131072, "hidden_output_bytes": sum(len(row["stdout"]) + 1 for row in rows), "capacity_proof": "B<=4096 physical bytes, valid frames F<=B/6, wire errors E<=B/2, payload and completed-message bytes each<=B. Tokens<=19F+2B+4E+44<30000. Decimal chars<=62F+8B+14E+200<104000<131072. Input tokens<=4096+2*64+1=4225<32768; input bytes<18000<131072.", "max_native_source_bytes": max(len(value.encode()) for path, value in files.items() if path.name.startswith("solution."))}, indent=2) + "\n"
    return files


def main():
    files = authored_files()
    if "--check" in sys.argv:
        drift = [str(path.relative_to(ROOT)) for path, content in files.items() if not path.is_file() or path.read_text() != content]
        if drift:
            raise SystemExit("Decoder fixture drift: " + ", ".join(drift))
        print(f"Verified{len(files)} decoder fixture files.")
    else:
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        print(f"Wrote {len(files)} decoder fixture files.")


if __name__ == "__main__":
    main()
