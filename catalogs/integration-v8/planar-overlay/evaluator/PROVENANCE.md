# Independent geometry oracle and observation hold

The new feature answers were authored from the public geometry contract, API and
pre-implementation SEMANTICS, the input-only proposed packets, and the root's six
held manual geometric expectations. No feature native implementation, feature
gold module, computed native answer, or native numerical/topology primitive was
read or executed. Only Python standard-library Fraction, integer arithmetic and
containers are reused. The 16 legacy answers are exact lookups from the frozen
legacy-cases.json; no independence claim is made for those legacy values.

manual-hold.json predates the independent feature computation. All six held
manual expectations, including the XOR cross with four interior components,
one global hole and zero component-local holes, pass. The first 88 full feature
answers were saved in feature-answers-initial.json and pinned before parent
comparison. The full104 answer hold adds only the16 frozen legacy lookups; its88
feature answers are byte-identical to that initial hold. The root separately
reported88/88 exact agreement with its saved native Python answers. That report
was received after the independent answer hold; its computed answer data was
not read or used here.

## Independent global-face algorithm

oracle.py first splits source segments by exact pairwise intersection, using
Fraction parameters and endpoint inclusion for collinear overlaps. Unique
positive-length pieces define G. The global-face algorithm is vertical cells,
not grouping native halfedge orbits or testing a few query points:

1. Every vertex x coordinate is an event. Between two consecutive event columns,
   no endpoint or segment crossing occurs. The order of nonvertical graph edges
   is therefore constant. The open bands between consecutive edges are connected
   trapezoidal cells, each wholly within one component of the open complement of G.
2. At an event x, collect every segment intersection with that column, not just
   vertices. Remove vertical graph-edge intervals. Every remaining open interval
   joins exactly the incident left/right bands whose limiting open intervals
   contain it. Joins through a vertex of G are never made. Coincident heights are
   deduplicated; zero-width wedges do not create joins.
3. These joins are necessary and sufficient. Any open path crossing an event
   column must cross at a point outside the closed graph G and hence in one of
   those free open intervals. Conversely each recorded join has an open local
   passage disjoint from G. Thus the resulting disjoint-set roots are exactly
   the global open faces. Artificial outer/bottom/top bands lie beyond all graph
   coordinates and identify the unique unbounded face without clipping a region.

This handles disconnected graphs (one face with several local walks), vertical
edges, multiple crossings at one coordinate, collinear overlaps, canceled seams,
and pinched/point contacts. In particular, a positive-width passage joins cells;
a passage only through a forbidden vertex does not. Angular order and the local
halfedge successor are reconstructed afterward solely to emit the mandated wire.
Every local orbit is checked against the independently obtained global face.

Source parity and formula labels are evaluated once on every complete vertical
cell. These are exhaustive representatives of a proven finite partition, not a
chosen finite list of probes. Labels cannot change within a cell because every
source boundary is in G. Ray parity uses the half-open y crossing convention to
avoid counting vertices twice. Compose locates every new cell in the prior
materialized geometry, with no access to original rings or an expression cache.

Selected and complementary groups join adjacent global faces across exactly
those positive-length edges whose two sides have the same selected status.
For local holes of C, the same face adjacency is recomputed while only C blocks
passages; other selected components are traversable. Enclosure uses that same
complement-of-closure(C) grouping. A connected other component has one such
complement identity, so one of its full open faces is a sufficient representative.

## Arithmetic and finite envelopes

All evaluator arithmetic is exact unbounded Python integer/Fraction arithmetic;
there are no floating-point tolerances, epsilon offsets or native integer widths.
For original endpoints in[-8,8], supporting-line coefficients satisfy
abs(A),abs(B)<=16 and abs(C)<=128. Cramer's rule gives abs(X),abs(Y)<=4096 and
abs(W)<=512 before gcd normalization. Midpoints and event-column intersections
remain exact Fractions; no rounding is introduced in cell/side classification.
The source budget is24 and all pair intersections/endpoints are explicitly kept.
The B1 header contains six tokens (100,1,k,m,v,e), consistent with the recorded
arithmetic-only contract erratum.

behavior.py checks the224KiB complete-line envelope and integer magnitudes before
geometry work. B1 registry/vertex/edge limits are24/324/1128; T1 halfedge and
face/group limits are2256/1129. Registry coordinates and normalized homogeneous
vertices are bounded by the public domain. Redundant/subdivided representations
are accepted when their supplied records remain within those public finite
bounds. An out-of-envelope stream is not a strict semantic witness. No normative
canonical input/output domain was narrowed.

## Behavioral observation

observe(stdin,expected,actual) parses complete B1/T1 values. It recovers literal
coordinates and oriented pieces before using reported IDs, deduplicates consistent
physical copies, splits supplied edges exactly, and verifies that edges cover the
complete supplied source registry. Expanded halfedge successors must follow the
physical embedded graph. Invalid indices, incoherent labels/geometry, broken walks,
unsupported sentinels and incomplete streams cannot produce strict_semantic_failure.

It independently recovers true global faces, then matches reported face IDs by
all incident physical halfedges, component/group IDs by full geometric membership,
walks up to cyclic rotation and physical duplication, and all incidence, local
holes, point-sector and enclosure values. A coherent answer that falsely treats
annular local orbits as distinct global faces or merges kissing components is a
complete topology error. A correct object with an incorrect global-hole count is
also a complete topology error.

Expected and actual graph pieces are split into a common exact refinement.
Every open common-arrangement face and every relative edge interior is compared;
source labels and selected labels are separate. This covers full area membership,
active sides/sectors, face/component/complement partitions and positive-length
incidence, rather than relying on totals, hashes or requested queries. Source-mask
or occurrence-provenance errors alone are nonstrict source_label_difference.
IDs, walk rotations/order, consistent duplication and degree-two collinear cuts
alone are behaviorally equivalent. Selected-set, global face/region topology or
returned mathematical query differences are strict only after complete parse and
coherent local geometry.

The return value does not establish process success, changed-source provenance,
endpoint support in other packets, or attempt completeness. The caller must still
require a normal exit, changed completed submission and all required packets
complete before adopting any whole-attempt strict witness. Legacy0..9 are parsed
as their fixed mathematical values; rational points, line scaling and unordered
intersection endpoints are normalized independently of exact spelling.

normalizer-probes.json preserves24 full input/expected/actual observations.
The additional annulus-plus-island input and manual enclosure/location answers
were held in extended-probe-manual-HOLD.json before those probes ran. The probes
include combined ID/direction/rotation/subdivision changes with nonempty enclosure
queries, real hole/face/point-contact/query errors, source-label-only errors, and
malformed/incomplete/unsupported/broken-index/oversized streams. All24 pass.

The root found a nullable-output integration defect before final hold: the first
version stripped actual before checking for None. revisions/v1-missing-output/
preserves that source, its22-probe evidence and a meaningful new failing test log.
The fix returns all four flags false for missing/nontextual output. Its green log
passes24 probes. A narrowly scoped saved-legacy-expected-ERROR compatibility case
also preserves exact=>behavior=>complete; the current contract/104 population do
not use that sentinel. Feature ERROR remains malformed/incomplete and nonstrict.
No geometry algorithm or held correct answer changed in this correction.
