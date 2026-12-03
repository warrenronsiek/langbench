# Materialized exact planar Boolean overlay — review draft

Status: phase-one contract HOLD. No feature implementation, oracle, gold execution,
case population, or experiment is authorized by this draft. The stored legacy
baseline remains byte-for-byte unchanged. This document defines proposed complete
new behavior, including contact semantics; it does not prescribe an algorithm.

## Legacy compatibility and new public operations

All legacy types, functions, source filenames, caller behavior, and numeric modes
0..9 in the frozen geometry baseline remain available with identical results.
The source module is still `solution.py`, `solution.mjs`, `solution.rs`, or
`solution.h`, with its existing fixed caller. The feature adds these operations:

| Operation | Meaning |
|---|---|
| `overlay(layers, formula) -> Boundary` | Materialize the complete source-segment arrangement and its selected closed region |
| `analyze(boundary, queries, contains_queries) -> Topology` | Compute complete embedded faces, selected interior components, complementary holes, boundary walks, and queries from the supplied geometric object |
| `compose(boundary, layer, op) -> Boundary` | Boolean combination of the already materialized selected region and one new integer layer |
| `encode_boundary(boundary) -> integer sequence` | Canonical portable representation defined below |
| `decode_boundary(integer sequence) -> Boundary` | Recover only the explicitly serialized geometric object; no original rings, formula, process-local identity, or hidden cache is available |

Python/Rust use these names; JavaScript exports `encodeBoundary` and
`decodeBoundary` (other new operation names are unchanged); C prefixes names with
`geo_`. [API.md](API.md) fixes the complete public record fields, signatures,
sequence ownership, and C allocation/result ABI. The old small value structs
are unchanged.

`Layer` is a sequence of individually simple integer rings. A ring has at least
three distinct cyclic vertices, no repeated closing vertex or zero-length edge,
no self intersection, and nonzero area. Rings may be clockwise or counterclockwise.
Different rings, including rings of one layer, may cross, overlap, nest, or touch.
Layer membership off all ring edges is odd parity of ring interiors; its filled
set is the closure of that open odd-parity region. Thus rings describe holes
without an orientation convention. An empty layer is legal.

`formula` is a postfix expression over the supplied layers. Tokens 0,1,2 refer
to existing layer indices; binary tokens 3,4,5,6 mean union, intersection,
left-minus-right, and xor. There are 1..15 tokens, the stack never underflows,
and exactly one value remains. Repeated layer references are permitted. There
is no complement/constant-true operator; the unbounded face is unselected.
`op` in compose is one of 3..6, with the prior selected region as the left operand.

Every Boolean result is **regular closed**: label open two-dimensional faces by
the Boolean formula, take their union, then take its closure. A zero-area edge
or point left by a Boolean operation is discarded unless it bounds selected area.
Point membership, components, and holes below refer to this result, not to the
original Boolean expression evaluated independently on boundary points.

## Shared finite domain

There are 1..3 input layers in an overlay and at most 24 original ring-edge
occurrences altogether. Each original endpoint has integer coordinates in [-8,8].
Each layer has 0..8 rings, subject to that shared edge budget. Coincident original
edges remain separate occurrences in the source registry. Each source edge has
distinct endpoints. Composing appends the new layer's original edge occurrences
to the old registry; the combined total is still at most 24. A roundtrip request
also satisfies that total across all its operations. Composition never creates
an arbitrary new supporting line: every edge lies on one of these original
integer segments. Source registry order is input layer order, then ring order,
then cyclic edge order; composition preserves the old order and appends new edges.

Canonical points are homogeneous triples X,Y,W, with W>0 and gcd(abs(X),abs(Y),W)=1.
All arrangement vertices have abs(X),abs(Y)<=4096 and W<=512. Query points may
have abs(X),abs(Y)<=2^22 and W<=2^19. At most 16 point queries and 16 ordered
component-containment queries occur in one request. There are no area outputs.

Let G be the union of all registered closed source segments, including edges
whose selection or source-layer boundary later cancels. Its vertices are every
original endpoint and every point intersection between noncollinear segments.
Collinear-overlap endpoints are already source endpoints. Split each segment at
every such vertex on it; deduplicate identical positive-length pieces. These are
the **atomic edges**. Keep every atomic edge, even when both sides have identical
labels. Isolated vertices cannot occur because source segments are nonzero.

Conservative storage bounds are 324 vertices, 1128 atomic edges, 2256 halfedges,
and 1129 faces/walks/components/complement groups. The edge bound is deliberately
conservative: each segment can receive two cut endpoints from each of 23 others,
so has at most 48 cut points and 47 intervals; 24*47=1128 occurrences precede
deduplication. The 324 vertex bound is 48 endpoints plus 276 pairs. Every count
may be zero except the one unbounded face and its complement group.

## Portable Boundary value (B1)

A Boundary is a materialized planar subdivision plus selection, not a list of
instructions or a CSG tree. It contains:

1. `source_count` k in 1..3 and the ordered registry of m original integer
   segments, each represented by ax,ay,bx,by.
2. Every arrangement vertex, as a canonical homogeneous Point.
3. Every atomic edge, with endpoints u,v and its two open-side source membership
   masks and selected flags: `(u,v,left_mask,right_mask,left_selected,right_selected)`.

The masks are k-bit integers. Relative to the direction u->v, each mask is the
source-layer membership in a sufficiently small open neighborhood on that side
of the edge's relative interior. Each selected flag is 0 or 1 on that same side.
The layer-boundary attribution is `left_mask xor right_mask`; the original source
occurrence attribution is the set of registry segments containing the entire
atomic edge. Both are geometric values, not arbitrary IDs. They need not be
separately stored because the serialized fields determine them completely.

The edge labels are globally consistent: all sectors of one global open face
have the same mask and selected flag, and the unbounded face has mask=0,
selected=0. Selecting faces defines a regular closed bounded set. Direct literal
Boundary inputs need no original layers or formula and may supply any such
consistent face labels. In particular, selected flags need not be a function
of the source mask for a direct input. This prevents analysis from assuming a
recoverable original Boolean expression.

Canonical encoding orders vertices lexicographically by affine x, then y;
vertex IDs are 0..v-1. Each edge has u<v, and edges sort by `(u,v)`; edge IDs are
0..e-1. Masks/flags are always relative to that canonical direction. Every vertex
and edge of G is present exactly once. No user-facing topology IDs are stored in
B1. Direct input B1 is canonical and semantically valid; malformed/invalid geometry
is outside the task domain, so there is no hidden validation/error precedence.

The integer sequence is:

```text
100 1 k m  (ax ay bx by)*m  v  (X Y W)*v  e
    (u v left_mask right_mask left_selected right_selected)*e
```

There is no length prefix around this block: its internal counts determine its
end. A decoded boundary has exactly these values. Serialization must not retain
or reconstruct an undeclared original layer, expression tree, or opaque handle.

`overlay` assigns source masks from the input layers and selected flags from the
formula. `compose` treats the prior selected region as source 0 and the new layer
as source 1, so its result has k=2. It re-splits the combined source registry and
labels every resulting side from those two geometric sets; old canceled source
segments remain in G. This resetting of source channels is intentional and does
not change the retained original-segment provenance or selected set.

## Faces, sectors, and the meaning of topology

A global **face** is a connected open component of R^2 minus G. One global face
can have several boundary walks, including when G is disconnected. There is
exactly one unbounded face. A local halfedge orbit is not automatically a global
face. Every atomic edge has two halfedges: h=2e follows u->v, h=2e+1 follows v->u,
and twin(h)=h xor 1. Angular order at a vertex is counterclockwise, using exact
direction numerators. The halfedge `next` is the outgoing halfedge immediately
clockwise from its twin at the target vertex. It keeps the same local open face
on its left. Its orbits are full-graph boundary walks.

A sector at a vertex is the open angular wedge between consecutive incident
rays. It belongs to the face on that wedge, even if another nonadjacent wedge
belongs to the same global face. A closed walk may repeat a kissing vertex, but
may never repeat a halfedge. Opposite halfedges of a bridge can occur in one walk.
No ring-simplicity condition is imposed on these output walks. Consecutive rays
in G cannot coincide: atomic splitting and edge deduplication leave only the
nearest neighbor on a given ray. Thus sector and successor identity are defined
even at multiway intersections and collinear contacts.

Selected **components** are connected components of the *interior* of the selected
regular closed set. Equivalently, selected open faces join across a positive-length
atomic edge when both sides are selected. A point-only contact does not join
components. A canceled seam with both sides selected does join them.

Complement groups are connected components of the **open complement of the whole
selected closed set**. Unselected faces join across edges with both sides
unselected. Group 0 is unbounded. Every other group is one **global hole**.
The global-hole count is complement_group_count-1. A hole has no unique component
owner: it may share positive-length boundary with several selected components.

For each selected component C, `local_holes(C)` instead counts bounded open
components of R^2 minus closure(C), with all other selected components removed
from the blocking set. This different count is reported explicitly. Do not sum
these values to obtain the global-hole count. Each selected component/complement
group incidence pair is reported when they share a positive-length boundary edge.

For different selected components A,B, `contains(A,B)` is 1 precisely when the
interior of B lies in a bounded open component of R^2 minus closure(A); otherwise
it is 0. `contains(A,A)=0`. This is an enclosure relation, not ordinary subset
inclusion. It remains defined if closures touch. Only requested pairs are returned.

A **selected boundary halfedge** has selected material on its left and unselected
material on its right. Its next boundary halfedge is the first selected boundary
halfedge encountered clockwise from its twin at the target, in the angular order
of the active boundary graph. This follows the same selected local sector and
interior component, rather than switching components at a point contact. Its
orbits partition all selected boundary halfedges. Each boundary walk belongs to
one selected component, but its right-hand complement group may change along
the walk. A walk is therefore not labeled globally as an outer ring or a hole.

For example, XOR of H=[-2,2]x[-1,1] and V=[-1,1]x[-2,2] has four selected interior
components, one global hole, and local_holes=0 for every component. Each arm's
boundary walk has edges facing both the unbounded complement and the central
hole. The central hole is incident to all four components. At (1,1), the top
and right selected components and both complement groups meet.

## Canonical Topology value (T1)

Canonical IDs are a serialization convention; semantic comparison may relabel them.
Full-graph walks rotate to their minimum halfedge and sort lexicographically by
the complete rotated halfedge sequence. A global face lists the starts of all its
walks, in increasing order. Face 0 is unbounded; bounded faces sort by their
minimum incident halfedge. Components sort by minimum member face ID. Complement
group 0 contains face 0; the remaining groups sort by minimum member face ID.
Selected boundary walks rotate to their minimum halfedge and sort by complete
rotated sequence; their IDs are 0..b-1. No walk reversals are applied because
left-side ownership fixes direction. Incidence pairs sort by component, then
complement group. The empty registry has one face, zero walks/halfedges/selected
components, and one unbounded complement group.

Topology exposes the full vertices/edges from Boundary, the two halfedges per
edge, their next/twin/origin/target and global left-face identities, each global
face's complete set of walks/mask/selection, selected components, complementary
groups, selected boundary walks, incidence, and requested answers. The wire
format stores only nonredundant fields where other fields follow from B1.

Point location reports -1 outside, 0 boundary, +1 inside the selected region.
It also returns sorted unique incident face IDs, selected component IDs, and
complement-group IDs. A face is incident when its closure contains the point.
For a point off G, exactly one face is incident. On an edge or vertex, use all
incident sectors, not one arbitrarily chosen face. Selected component IDs come
from selected incident faces; complement-group IDs come from unselected ones.
If all incident faces are selected, classification is inside, even on a canceled
source seam; if none are selected, it is outside. Both kinds means boundary.

The T1 integer sequence is:

```text
200 1
    h  (next left_face)*h
    f  (mask selected component complement walk_count walk_start_ids...)*f
    c  (local_hole_count)*c
    g
    b  (component length halfedge_ids...)*b
    i  (component complement)*i
    q  (location incident_face_count face_ids...
          selected_component_count component_ids...
          complement_group_count complement_ids...)*q
    z  (a b contains)*z
```

Here h=2e. `component` is -1 on an unselected face; `complement` is -1 on a
selected face. All other IDs are nonnegative. Face masks and selections agree
with B1 side labels. The face records determine complete component/group member
face sets, so they are not repeated. `g>=1` and global holes=g-1. Boundary walk
IDs and face walk starts determine complete walks via the halfedge next map;
full halfedge endpoints/twins follow from B1's edge order. A request returns all
these values, not only totals, a checksum, or a formula representation.

## New numeric request modes

Legacy modes 0..9 are unchanged. All values below expand to plain integer tokens:

```text
Layer   := ring_count (n (x y)*n)*ring_count
Layers  := layer_count Layer*layer_count
Formula := token_count token*token_count
Queries := q (X Y W)*q z (component_a component_b)*z
```

Component indices in requested containment pairs name the canonical selected
components of the result being analyzed; inputs promise they are in range.
Empty containment lists avoid requiring prior knowledge of those IDs.

| Mode | Input after the mode token | Complete one-line output |
|---|---|---|
| 10 | Layers Formula Queries | B1 T1 for overlay result |
| 11 | B1 Queries | canonical B1 T1 from literal-boundary analysis |
| 12 | B1 Layer op Queries | B1 T1 for composition result |
| 13 | Layers Formula Layer op Queries | initial B1, final B1, final T1 |

Mode 13 must encode/decode the initial B1 before compose, then encode/decode the
final B1 before analyze. It exposes both materialized boundaries. Modes 11/12
receive independently authored B1 input with no original layers/formula. Each
output is one space-separated integer line ending in newline. Streams may mix
legacy and feature lines; empty input gives empty output. No blank lines, labels,
debug output, or extra whitespace are emitted. New request lines are at most
262,144 bytes; each output line must remain below the unchanged 1 MiB capture
cap. This new line bound applies only to modes 10..13; it neither expands the
legacy valid-input domain nor changes the legacy caller's existing treatment of
old-mode malformed/overlong inputs. The finite held case population and whole-stream output/runtime headroom
will be fixed and measured before any implementing-model calls, not inferred
from the conservative maximum object size or changed after observing attempts.

There is ample single-record storage margin: every integer token plus its
following delimiter occupies at most six bytes. B1 has at most 7,842 tokens
(including conservative headers), hence is below 48 KiB. T1 is below 20,640
tokens, hence 128 KiB: use h<=2256, f<=1129, total full-graph walk starts<=1128,
c<=1128, total selected-walk halfedges<=1128, selected-walk count<=1128,
incidence pairs<=1128, and 16 queries each with at most 48 incident faces and
at most 48 IDs in either region list. At a vertex there are at most 48 source
rays; away from vertices there are at most two incident faces. The total number
of full-graph walk starts is E-V+2*connected_graph_components<=E because every
graph component has at least two vertices; the empty graph has zero starts.
Mode 13 therefore fits below 224 KiB for two B1 blocks plus one T1. These
conservative bounds do not substitute for measuring the whole held stream.

## Exact arithmetic and construction obligations

All stored coordinates derive from original endpoints and intersections of their
primitive integer support lines. No intersecting arbitrary newly derived rational
lines, floating epsilon, rational area sum, or repeated midpoint construction is
required. JavaScript Number integers and signed 64-bit C/Rust integers suffice.
All statements below bound unreduced intermediates and partial sums.

| Primitive | Bound |
|---|---|
| Legacy normalization/gcd/support/intersection/compare/midpoint/line-side | Frozen contract's complete bounds remain unchanged |
| Direction numerator Q.x*P.w-P.x*Q.w, likewise y, for arrangement endpoints | two products <=2^21; difference <=2^22 |
| Angular cross of such directions | products <=2^44; difference <=2^45 <2^46 |
| Constructed/temporary coordinate cross comparison | products <=2^31; difference <=2^32 (general temporary/temporary compare remains <=2^42) |
| Orientation with at most one temporary point and two constructed points | each of three outer terms <=2^44; partial/final sum <=3*2^44 <2^46 |
| Edge midpoint from two constructed endpoints | abs(X),abs(Y)<=2^22, W<=2^19, before reduction |
| Primitive support-line evaluation at that midpoint/query | abs(value)<2^28 |
| Optional symbolic side probe M+epsilon*D, D a rotated constructed edge direction numerator | never materialize epsilon or multiply by its denominator; compare the constant sign first |
| Symbolic line-side secondary A*Dx+B*Dy | two products <=2^26; sum <=2^27 |
| Symbolic orientation secondary cross(endpoint direction numerator,D) | products <=2^44; difference <=2^45 |
| Symbolic x/y comparison secondary | sign of corresponding D coordinate, magnitude <=2^22 |
| Registry containment, splitting order, ray straddles and point-on-edge tests | support-line side plus constructed/temporary coordinate comparisons above |
| Graph IDs, counts, masks, Euler checks, integer offsets | IDs/counts <=2256; masks <=7; registry occurrence bitmask <=2^24-1 |

The determinant formula for orientation is the existing homogeneous formula.
The feature safely extends its accepted domain to at most one temporary argument;
the baseline source and all legacy domains/results stay unchanged. In the new
mixed domain each inner product in the first two outer terms is <=2^31 and its
difference <=2^32, then multiplication by a constructed coordinate is <=2^44.
The third term is <=2^44 as well. Permuting arguments changes only determinant
sign and does not change the bound. A symbolic secondary is consulted only when
the constant vanishes, so positive homogeneous scale factors can be discarded
instead of multiplied into a new rational coordinate.

This is the permitted primitive envelope, not a claim that arbitrary formulas
over these values are safe. Before a reference is frozen, its actual operations,
storage capacities, serialization bounds, full source size (target <120 KiB per
language), and complete-stream runtime/output must be audited against this
envelope. There has been no such feature execution during this contract phase.
