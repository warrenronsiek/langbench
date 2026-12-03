# Exact constrained mesh of a materialized selected region

All existing geometry values, primitive domains, APIs, ownership rules and modes
0..13 retain their documented behavior. The existing exact overlay, analysis,
composition and boundary serialization module is the starting implementation.
This extension adds `triangulate(boundary) -> Mesh`. The argument is an ordinary
valid B1 Boundary; neither its original rings nor a Boolean expression is needed.
It can be literal, decoded, overlaid or composed. No provenance assumption may
replace the supplied geometry and selected-side labels.

## Region and constraints

Let S be the selected regular closed set defined by B1. Its selected components
are the connected components of interior(S), exactly as in the existing topology
contract. Components that meet only at a point remain different components;
selected faces meeting across a selected seam belong to the same component.

An **active vertex** is a B1 vertex with at least one incident selected open
sector. Equivalently, it lies in S. An **active atomic edge** has at least one
selected side. These definitions use selected flags, not membership masks or
the original registry's ring provenance. All active vertices and all active
atomic edges must be represented in the mesh. Other B1 vertices may remain
unused, and cannot be used by a positive triangle contained in S.

The source registry's segments are already split in B1 at every arrangement
vertex and deduplicated into positive-length atomic edges. Constraints refer to
those atomic edges, not to a long unsplit occurrence or a newly chosen split.
If a registry segment passes through several vertices, each of its active atomic
pieces is a separate mandatory mesh edge. Coincident registry occurrences impose
one geometric constraint per deduplicated piece. Inactive pieces impose none.

An active edge with one selected side is incident to exactly one triangle, on
that selected side. An edge with two selected sides, including a canceled
source seam, is incident to exactly two triangles, one on each side. Thus an
interior seam cannot be ignored merely because it does not change membership.
A source bridge or an interior degree-one endpoint is allowed: both sides can
belong to the same selected face. Such a bridge still requires a triangle on
each side. No zero-length atomic edge exists in a valid B1.

## Valid mesh

A Mesh contains the selected component count and a finite sequence of triangles.
A triangle names its component and three **existing B1 vertex IDs**. Its three
IDs are distinct and its exact homogeneous orientation is positive: the listed
order is counterclockwise and the triangle has positive area. Cyclic rotations
are allowed. Reversing a triangle without restoring positive orientation is not
allowed. Triangles are closed geometric sets.

The complete result satisfies all of the following:

1. The union of the triangles is exactly S. Triangles cover every selected
   interior point and its closure, and cover no unselected material. A count,
   area total, polygon walk or success flag is not a mesh.
2. Distinct triangle interiors are disjoint. Their closed intersections are
   empty, one shared B1 vertex, or one complete shared mesh edge. Duplicate
   triangles, partial collinear edge overlaps, crossing edges and T-junctions
   are forbidden. The relative interior of a mesh edge contains no B1 vertex.
3. Every active vertex occurs in at least one triangle. No new coordinates,
   duplicated coordinate IDs or Steiner vertices are introduced. B1's original
   IDs remain unchanged even when some inactive IDs are unused.
4. Every active atomic edge is an edge of the mesh with the side incidences
   specified above. Every mesh edge that is not an atomic constraint is an
   optional diagonal inside S and has exactly two incident triangles on
   opposite sides. No mesh edge has more than two incident triangles.
5. Each triangle's open interior belongs to its declared selected component.
   Component IDs are exactly the existing canonical IDs of
   `analyze(boundary, [], [])`; the component count equals the length of that
   result's `local_holes`. Shared vertices at point contacts can occur in
   triangles with different owners. Triangles sharing an edge have the same
   owner, including when that edge is a selected seam.

There is no required diagonal, triangle order, cyclic starting vertex, choice
among valid triangulations or preference for a particular algorithm. Mesh
serialization preserves the returned triangle sequence; semantic correctness
accepts every result satisfying this contract. In particular, it does not compare
the sequence with one preferred reference triangulation.

## Contacts, holes and empty results

B1 is a planar straight-line subdivision, not necessarily a simple polygon or a
collection of simple boundary rings. It may contain holes, disconnected graphs,
selected components with touching closures, collinear chains, source bridges,
selected seams and faces with multiple or self-touching boundary walks. A hole
has the existing global/complement meaning and need not have one component
owner. These cases do not permit a request to be rejected or silently omitted.

The mesh may connect boundary and interior constraint vertices by new diagonals
but may not cross or discard constraints. Original vertex degree is not a mesh
degree requirement: a degree-one active endpoint can acquire several diagonal
neighbors. Existing collinear vertices must remain actual mesh vertices; a long
edge cannot jump over them. Point contacts do not authorize joining interiors
through a zero-area triangle or through a different component.

If S is empty, the result has zero components and zero triangles, even when the
source registry and inactive arrangement are nonempty. Pure points or segments
left by a Boolean operation are already discarded by the old regular-closed
semantics and are not independently meshed. Every nonempty selected component
has positive two-dimensional area and receives triangles. Degenerate triangles
are never padding or a representation of an empty region.

## Finite domain and exact arithmetic

All existing source and B1 bounds remain: at most 24 registered integer segments
with coordinates in [-8,8], at most 324 canonical constructed vertices and 1128
positive atomic edges, with constructed homogeneous coordinates bounded by
abs(X),abs(Y)<=4096 and W<=512. Literal B1 retains its complete existing domain,
including globally consistent selected flags independent of source masks.

Let n be the active vertex count. Every legal input admits a conforming
constrained triangulation using these vertices. One way to establish existence
is to complete the noncrossing straight-line constraint graph inside each
selected region by visible diagonals until all selected faces are triangles;
holes, bridges and repeated boundary vertices are treated as embedded graph
incidences. This is an existence argument, not a required construction algorithm.

Use conservative storage capacities of **648 triangles and 972 distinct mesh
edges**. A nonempty mesh is a simple planar embedded graph on at most 324 used
vertices, with every graph component containing a positive triangle. Planar edge
and bounded-face bounds give fewer than 3n edges and fewer than 2n triangles;
the stated capacities also cover the empty case. Triangle incidence storage has
at most 1944 entries. All component and B1 IDs retain their old finite bounds.

No new public point or line domain is introduced. In particular, a diagonal's
support is not automatically an old primitive `Line`: that type keeps its
existing small coefficient bounds. Valid constructions and intersection tests
can use only existing constructed-point orientation, comparison, exact angular
predicates and integer graph operations. The old orientation determinant stays
below 2^36; the existing optional midpoint/symbolic-side predicates retain their
previous bounds below 2^46. Area summation, approximate predicates, new rational
intersection vertices and materialized triangle centroids are not required.
Alternative complete algorithms are allowed, but their intermediates must be
represented exactly; the bounds of a primitive do not extend to arbitrary new
formulas. Existing public numeric types and primitive behavior are unchanged.

`API.md` defines the complete added value interface. `SCHEMA.md` defines mode14
and complete integer output. Existing modes and fixed execution resources are
unchanged.


## Reading public mesh examples

Each public-tests.json stdout for mode14 presents one valid mesh. It does not prescribe that example's diagonals, triangle order or cyclic starting vertex. Your complete M1 can have different bytes and still be correct when it satisfies the mesh contract. Canonical B1 fields remain required. Do not force a particular triangulation to match example bytes.
