# Numeric mode14: materialize and triangulate

Modes0..13 and their exact input/output rules remain unchanged. Mode14 uses the
same ASCII integer, one-request-per-line transport. Parenthesized sequences below
are grammar notation, not literal characters. The old `B1`, `Layer`, `Layers`
and `Formula` blocks retain exactly their existing internal counts and meanings.

```text
Request := 14 source_kind Payload

source_kind=0: Payload := B1
source_kind=1: Payload := Layers Formula
source_kind=2: Payload := B1 Layer op
source_kind=3: Payload := Layers Formula Layer op

M1 := 300 1 component_count triangle_count
          (component a b c)*triangle_count
```

`source_kind` has exactly the values0..3. `op` has the old values3..6 (union,
intersection, left-minus-right, xor). Existing total source-registry and layer
bounds apply across the complete request: appended original segments never
increase the shared24-occurrence budget. These are different input paths to the
same added `triangulate` operation, not different meshing domains.

| Kind | Fixed caller operation | Complete output |
|---|---|---|
| 0 | decode supplied B1, then triangulate that decoded value | canonical B1 followed by M1 |
| 1 | overlay, encode/decode its B1, then triangulate the decoded value | canonical B1 followed by M1 |
| 2 | decode supplied B1, compose, encode/decode final B1, then triangulate the decoded final value | final canonical B1 followed by M1 |
| 3 | overlay, encode/decode initial B1, compose, encode/decode final B1, then triangulate the decoded final value | initial canonical B1, final canonical B1, then M1 |

The B1 blocks expose the exact object whose vertex IDs the M1 triangles use.
Kind3 triangles index only the **final** B1. No T1 is emitted by mode14; existing
`analyze` still defines the canonical selected component numbering. The caller
does not sort, optimize, repair or infer omitted triangles. It writes the result's
complete sequence in its returned order. Triangle and component counts and
payload must all agree with that sequence and the contract. M1 is a value block,
not an error, status, digest or opaque handle.

Each output is one nonempty newline-terminated line of single-space-separated
integer tokens, with no labels, blank lines, debugging or extra fields. B1 remains
canonical. The triangle sequence within M1 has no canonical ordering: equivalent
valid sequences can have different bytes. Raw byte equality of M1 is therefore
not a correctness requirement. All complete alternatives satisfying CONTRACT.md
must be accepted, including different diagonals, cyclic starting vertices and
triangle sequence orders. The declared count must match the complete payload.

All IDs/counts are nonnegative ordinary integers: B1 vertex IDs0..323, selected
component IDs within the old component_count bound, triangle_count0..648 and
component_count0..1128. Every referenced ID must actually exist. The zero result
is `300 1 0 0`; it is legal only when the materialized selected region is empty.
Negative sentinel values, repeated triangles and degenerate triangles are not
mesh representations.

A complete M1 has at most2596 tokens: four header tokens plus4*648 payload
tokens. Even charging six bytes per integer and delimiter, it is below16KiB.
Each B1 retains its old bound below48KiB. Mode14 kinds0..2 therefore stay below
64KiB per output line, and kind3 below112KiB. All fit the unchanged single-record
capture ceiling. The new input line retains the existing262144-byte feature-line
bound. These per-record storage bounds do not claim that an arbitrary many-line
stream fits one execution's capture or time budget; complete held streams require
separate native measurements under the unchanged execution resources.



## Reading public mesh examples

Each public-tests.json stdout for mode14 presents one valid mesh. It does not prescribe that example's diagonals, triangle order or cyclic starting vertex. Your complete M1 can have different bytes and still be correct when it satisfies the mesh contract. Canonical B1 fields remain required. Do not force a particular triangulation to match example bytes.
