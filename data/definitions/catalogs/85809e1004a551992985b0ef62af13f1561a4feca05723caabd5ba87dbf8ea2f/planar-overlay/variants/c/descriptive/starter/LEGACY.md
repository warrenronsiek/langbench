# Legacy exact geometry kernel

This complete module supplies bounded, exact planar primitives and point location
in one simple integer ring. It has no dependencies beyond each language's standard
library. The fixed runner is an adapter; the module functions and value types are
public for ordinary callers. Inputs satisfy this contract; malformed input handling
is not part of the API. There is no floating-point approximation or tolerance.

## Values and domains

An integer vertex has x,y in [-8,8] and homogeneous w=1. A caller may own at most
24 original segments. Each segment is closed and may have equal endpoints.
A ring has 3..24 distinct integer vertices in cyclic order, no self intersection,
no zero-length edges, and nonzero area. Clockwise and counterclockwise rings are
both accepted; adjacent collinear edges are accepted. No repeated closing vertex
is supplied.

A `Point` stores signed integer fields x,y,w, representing (x/w,y/w).
Canonical points have w>0 and gcd(abs(x),abs(y),w)=1. There are two accepted numeric
domains: **constructed** points have abs(x),abs(y)<=4096 and 1<=w<=512;
**temporary** points have abs(x),abs(y)<=2^22 and 1<=w<=2^19. Integer vertices are
constructed points. Segment intersections are constructed points. Midpoints of
two constructed points are temporary points. These are numeric domains; no
provenance check is required for a point satisfying the stated bounds.

A `Line` has signed integer fields a,b,c, representing a*x+b*y+c=0 in affine
coordinates. Primitive lines have gcd(abs(a),abs(b),abs(c))=1, a>0 or (a=0 and b>0),
abs(a),abs(b)<=16, abs(c)<=128, and (a,b)!=(0,0). Support lines are unoriented: reversing
the two input vertices does not change the canonical line. A line-side sign is
relative to those canonical coefficients, not to endpoint order.

Directions are nonzero integer vectors with each component in [-2^22,2^22].
Their angular order is counterclockwise in [0,2*pi), starting at positive x.
Positive parallel vectors compare equal regardless of magnitude; opposite
vectors differ. The implementation uses integer half planes and cross products.

## Public API

Python and Rust use the names below. JavaScript exports the corresponding
camelCase function names (`normalizePoint`, `normalizeLine`, `supportLine`,
`comparePoints`, `equalPoints`, `lineSide`, `onSegment`, `segmentIntersection`,
`compareDirections`, `locateInRing`); `gcd`, `orientation`, and `midpoint` retain
their names. C uses the same snake_case names prefixed `geo_`.

`Point(x,y,w)` and `Line(a,b,c)` are value records, not automatic normalizers.
Rust/C use public struct fields. Python records are frozen. All query functions
leave their inputs unchanged. Signs and comparison results are exactly -1,0,+1.

| Operation | Inputs and result |
|---|---|
| gcd(a,b) | abs(a),abs(b)<=2^44; nonnegative gcd; gcd(0,0)=0 |
| normalize_point(x,y,w) | abs(x),abs(y)<=2^22, 0<abs(w)<=2^19; canonical equivalent Point |
| normalize_line(a,b,c) | abs(a),abs(b)<=16, abs(c)<=128, (a,b)!=(0,0); canonical Line |
| support_line(ax,ay,bx,by) | Two distinct integer vertices; primitive Line |
| compare_points(p,q) | Two canonical temporary points; lexicographic affine x, then y |
| equal_points(p,q) | Two canonical temporary points; true exactly for the same affine point |
| orientation(p,q,r) | Three constructed points; sign of (q-p) cross (r-p); positive means counterclockwise |
| line_side(line,p) | Primitive Line and temporary Point; sign(a*x+b*y+c*w) |
| on_segment(a,b,p) | Three integer vertices; p lies on closed segment [a,b], including a=b |
| segment_intersection(a,b,c,d) | Four integer vertices; distinct common points for closed segments [a,b] and [c,d] |
| compare_directions(dx,dy,ex,ey) | Two nonzero bounded directions; angular comparison |
| midpoint(p,q) | Two constructed points; canonical temporary arithmetic midpoint |
| locate_in_ring(ring,p) | Simple integer ring and temporary point; -1 outside, 0 boundary, +1 inside |

An intersection returns an ordered sequence: empty for disjoint segments, one
canonical point for a unique contact, or the two lexicographically ordered
extremes of a nonzero collinear overlap. Python/JavaScript return lists/arrays;
Rust returns `Vec<Point>`; C returns `Intersection { size_t count; Point points[2]; }`
with only its first count elements meaningful. C point location additionally
takes `size_t count` after the ring pointer; other languages use a sequence/slice.

Orientation and midpoint do **not** accept temporary points outside the constructed
domain. `on_segment` and `segment_intersection` accept integer vertices only.
The domain restrictions are essential to the arithmetic bounds, including when
functions are called directly rather than through the legacy runner.

## Exact arithmetic bounds

Every bound is on actual unreduced intermediates, not just final values. Negative
values have the same magnitude bounds. Dividing by a gcd only reduces magnitudes.

| Calculation | Magnitude bound |
|---|---|
| gcd operands, remainder and absolute value | <=2^44; no multiplication |
| point/line normalization | input bounds; nonzero divisor; exact integer division |
| integer support A=ay-by, B=bx-ax | <=16 |
| support C=ax*by-ay*bx | products <=64, difference <=128 |
| intersection of two support lines: X=B1*C2-C1*B2 and Y=C1*A2-A1*C2 | products <=2048; differences <=4096 |
| intersection W=A1*B2-B1*A2 | products <=256; difference <=512 |
| temporary point comparison: X1*W2-X2*W1 (and Y) | products <=2^41; difference <=2^42 |
| constructed orientation: Xp*(Yq*Wr-Wq*Yr), and Yp analogue | inner products <=2^21; difference <=2^22; outer term <=2^34 |
| constructed orientation: Wp*(Xq*Yr-Yq*Xr) | inner products <=2^24; difference <=2^25; outer term <=2^34 |
| sum of the three orientation terms, including partial sums | <=3*2^34 <2^36 |
| line side A*X+B*Y+C*W for a temporary point | terms <=2^26,2^26,2^26; partial/final sum <=3*2^26 <2^28 |
| midpoint Xp*Wq+Xq*Wp and Y analogue | products <=2^21; sum <=2^22 |
| midpoint W=2*Wp*Wq | partial/final products <=2^19 |
| direction cross dx*ey-dy*ex | products <=2^44; difference <=2^45 <2^46 |
| ring test Y-ay*W and X-ax*W for temporary query | each product <=2^22; difference <=2^23 |
| ring edge side (bx-ax)*(Y-ay*W)-(by-ay)*(X-ax*W) | factors <=16,2^23; products <=2^27; difference <=2^28 |
| ring boundary/ray coordinate comparison | vertex-coordinate times query W <=2^22 |
| integer segment containment, orientation-sign products | same orientation formula within smaller integer domain; sign products <=1 |

All integer intermediates are strictly below 2^53 in magnitude. JavaScript uses
`Number` only, with no `BigInt`, rational package, approximate angle, or general
rational summation. Multiplications, additions, subtractions and integral
division results are exactly representable. Gcd uses integer remainder. Rust uses
`i64` and C uses `int64_t`; the bounds also exclude signed minimum absolute-value
overflow. Python uses ordinary integers. No operation needs a wider primitive.

## Fixed numeric line protocol

Input is UTF-8 ASCII integers, one nonempty operation per line, with one ASCII
space between tokens and a final newline. Output has one newline-terminated line
per input, single spaces, no labels or extra whitespace. `P` below expands to
three tokens X Y W; all point inputs except mode 0 are already canonical.
An empty input stream produces empty output. Streams contain at most 20,000 lines;
each line is at most 1,024 bytes. All operation modes are legacy behavior.

| Mode and input | Output |
|---|---|
| 0 X Y W | normalized X Y W; input W may be negative |
| 1 ax ay bx by | primitive A B C |
| 2 P Q | compare_points(P,Q) |
| 3 P Q R | orientation(P,Q,R) |
| 4 A B C P | line_side(Line,P) |
| 5 ax ay bx by cx cy dx dy | k followed by k point triples, k in {0,1,2} |
| 6 dx dy ex ey | compare_directions |
| 7 P Q | midpoint X Y W |
| 8 n x0 y0 ... x(n-1) y(n-1) P | locate_in_ring |
| 9 a b | nonnegative gcd |

Build and execution commands are in `manifest.json`. Only `solution.py`,
`solution.mjs`, `solution.rs`, or `solution.h` is the module source; each language
directory also contains its fixed caller. The documented APIs and protocol are
the complete legacy contract.
