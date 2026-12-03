# Assemble channel messages above the existing incremental wire decoder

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

Public examples (input => output):
- `4 0 3 126 0 15 0 8 1 2 1 2 57 126 126 0 0 8 0 2 1 3 14 126 126 0 0 14 0 2 1 3 14 126 126 0 1 3 1 4 23 126` => `5 0 0 8 0 15 1 2 1 2 0 9 16 0 0 2 1 3 0 17 24 0 0 2 1 3 0 25 32 0 1 3 1 4 2 0 0 32 4 1 2 3 4 9 33 1 32 0 0`
- `4 0 1 126 0 7 0 2 1 1 8 20 126 0 12 126 1 9 1 1 7 41 126 126 0 4 2 0 20 1 99 122 126 126 1 10 3 1 6 53 126 126 0 3 3 1 9 34 126` => `8 0 0 7 0 2 1 1 8 0 8 15 1 9 1 1 7 0 16 23 0 4 2 1 99 3 3 0 0 23 3 4 0 24 31 1 10 3 1 6 2 1 8 31 2 7 6 0 32 39 0 3 3 1 9 2 0 0 39 2 8 9 9 40 1 39 0 0`
- `4 0 11 126 2 4 1 2 125 93 125 94 142 126 0 2 126 125 1 0 8 126 2 5 3 1 7 40 126` => `4 0 0 10 2 4 1 2 125 126 1 8 11 13 0 13 20 2 5 3 1 7 2 2 0 20 3 125 126 7 9 21 1 20 0 0`
