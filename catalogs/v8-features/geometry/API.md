# Public value API supplement

Contract-review HOLD; type/interface definitions only. This is part of the public
feature contract, not an implementation or a selected topology algorithm.
All input values satisfy CONTRACT.md. Existing Point/Line records and legacy
functions retain their exact names and field spelling.

Python uses record objects with the fields below, JavaScript uses exported classes
with the same snake_case data fields, and Rust uses public structs with those
fields. JavaScript function names follow CONTRACT.md. Python/JavaScript sequences
are lists/arrays; Rust sequences are Vec unless a function borrows a slice.
All integer values are ordinary Python integers, JavaScript Number integers, or
Rust i64 for signed fields and usize for IDs/counts. No strings or opaque IDs
occur in the feature value model.

`Ring` is a sequence of Point values with w=1; `Layer` is a sequence of Rings.
`Formula` is a sequence of signed integer postfix tokens. `Wire` is a sequence
of signed integers. The record definitions are:

| Record | Fields |
|---|---|
| SourceSegment | a: Point; b: Point (both integer vertices) |
| BoundaryEdge | u, v: vertex IDs; left_mask, right_mask, left_selected, right_selected: signed integers |
| Boundary | source_count: count; segments: sequence of SourceSegment; vertices: sequence of Point; edges: sequence of BoundaryEdge |
| Halfedge | next, left_face: IDs; origin/target/twin derive from its array index and Boundary as specified in CONTRACT.md |
| Face | mask, selected, component, complement: signed integers; walk_starts: sequence of halfedge IDs |
| BoundaryWalk | component: ID; halfedges: sequence of halfedge IDs |
| Incidence | component, complement: IDs |
| Location | classification: signed integer; faces, components, complements: three sequences of IDs |
| ContainsQuery | a, b: component IDs |
| ContainsAnswer | a, b: component IDs; contained: signed integer 0/1 |
| Topology | halfedges: sequence of Halfedge; faces: sequence of Face; local_holes: sequence of counts; complement_count: count; walks: sequence of BoundaryWalk; incidences: sequence of Incidence; locations: sequence of Location; contains: sequence of ContainsAnswer |

Topology's local_holes index is the selected component ID, so its length is the
component count. Faces determine each component/complement group's complete
membership. Locations and contains answers retain the supplied query order.
Halfedge/walk/face/region IDs and all arrays follow canonical CONTRACT.md order.
Inputs are borrowed and are never mutated by an operation; returned records and
their sequences are independent owned values. Decode receives exactly one B1
block, not a whole request or a suffix after that block. Encode returns precisely
that block. No procedure requires hidden call order or retained object identity.

Python signatures (JavaScript takes the same positional arguments):

```python
overlay(layers: list[Layer], formula: list[int]) -> Boundary
analyze(boundary: Boundary, queries: list[Point],
        contains_queries: list[ContainsQuery]) -> Topology
compose(boundary: Boundary, layer: Layer, op: int) -> Boundary
encode_boundary(boundary: Boundary) -> list[int]
decode_boundary(values: list[int]) -> Boundary
```

Rust signatures:

```rust
pub type Ring = Vec<Point>;
pub type Layer = Vec<Ring>;
pub fn overlay(layers: &[Layer], formula: &[i64]) -> Boundary;
pub fn analyze(boundary: &Boundary, queries: &[Point],
               contains_queries: &[ContainsQuery]) -> Topology;
pub fn compose(boundary: &Boundary, layer: &Layer, op: i64) -> Boundary;
pub fn encode_boundary(boundary: &Boundary) -> Vec<i64>;
pub fn decode_boundary(values: &[i64]) -> Boundary;
```

C uses the same record names. `Point` and `Line` are the legacy typedefs. Every
ID/count field is size_t; signed mask/flag/classification/component/complement
fields are int64_t, including Face's -1 sentinels. Sequences become these exact
pointer/count pairs, with the pointed-to element types from the table:

```c
typedef struct { size_t vertex_count; Point *vertices; } Ring;
typedef struct { size_t ring_count; Ring *rings; } Layer;
typedef struct { size_t length; int64_t *values; } Wire;
/* SourceSegment and BoundaryEdge have exactly the scalar fields above. */
/* Boundary: source_count;
   segment_count, SourceSegment *segments;
   vertex_count, Point *vertices;
   edge_count, BoundaryEdge *edges. */
/* Face: mask, selected, component, complement;
   walk_count, size_t *walk_starts. */
/* BoundaryWalk: component; length, size_t *halfedges. */
/* Location: classification;
   face_count, size_t *faces;
   component_count, size_t *components;
   complement_count, size_t *complements. */
/* Topology:
   halfedge_count, Halfedge *halfedges;
   face_count, Face *faces;
   component_count, size_t *local_holes;
   complement_count;
   walk_count, BoundaryWalk *walks;
   incidence_count, Incidence *incidences;
   location_count, Location *locations;
   contains_count, ContainsAnswer *contains. */

Boundary geo_overlay(const Layer *layers, size_t layer_count,
                     const int64_t *formula, size_t token_count);
Topology geo_analyze(const Boundary *boundary, const Point *queries,
                     size_t query_count, const ContainsQuery *contains_queries,
                     size_t contains_count);
Boundary geo_compose(const Boundary *boundary, const Layer *layer, int64_t op);
Wire geo_encode_boundary(const Boundary *boundary);
Boundary geo_decode_boundary(const int64_t *values, size_t length);
void geo_free_boundary(Boundary *boundary);
void geo_free_topology(Topology *topology);
void geo_free_wire(Wire *wire);
```

C results own all returned buffers; the three free operations release nested
buffers and reset their pointed-to result to its zero-initialized state. They
accept zero-initialized results as well. Input ring/layer buffers belong to the
caller. No result aliases them. Allocation exhaustion is a resource failure,
not a defined geometric answer or a semantic invalidity test. The caller supplies
adequate resources under the fixed experiment limits. Rust drop and managed
language ownership provide the corresponding release without extra functions.
