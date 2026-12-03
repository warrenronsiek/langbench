"""Exact bounded planar primitives; see CONTRACT.md for domains and ordering."""
from dataclasses import dataclass


def gcd(a: int, b: int) -> int:
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def sign(value: int) -> int:
    return (value > 0) - (value < 0)


@dataclass(frozen=True)
class Point:
    x: int
    y: int
    w: int


@dataclass(frozen=True)
class Line:
    a: int
    b: int
    c: int


def normalize_point(x: int, y: int, w: int) -> Point:
    divisor = gcd(gcd(x, y), w)
    if w < 0:
        divisor = -divisor
    return Point(x // divisor, y // divisor, w // divisor)


def normalize_line(a: int, b: int, c: int) -> Line:
    divisor = gcd(gcd(a, b), c)
    if a < 0 or (a == 0 and b < 0):
        divisor = -divisor
    return Line(a // divisor, b // divisor, c // divisor)


def support_line(ax: int, ay: int, bx: int, by: int) -> Line:
    return normalize_line(ay - by, bx - ax, ax * by - ay * bx)


def compare_points(p: Point, q: Point) -> int:
    order = sign(p.x * q.w - q.x * p.w)
    return order if order else sign(p.y * q.w - q.y * p.w)


def equal_points(p: Point, q: Point) -> bool:
    return p == q


def orientation(p: Point, q: Point, r: Point) -> int:
    determinant = (p.x * (q.y * r.w - q.w * r.y)
                   - p.y * (q.x * r.w - q.w * r.x)
                   + p.w * (q.x * r.y - q.y * r.x))
    return sign(determinant)


def line_side(line: Line, point: Point) -> int:
    return sign(line.a * point.x + line.b * point.y + line.c * point.w)


def on_segment(a: Point, b: Point, p: Point) -> bool:
    return (orientation(a, b, p) == 0
            and min(a.x, b.x) <= p.x <= max(a.x, b.x)
            and min(a.y, b.y) <= p.y <= max(a.y, b.y))


def segment_intersection(a: Point, b: Point, c: Point, d: Point) -> list[Point]:
    """Arguments are integer points (w=1), including zero-length segments."""
    o1, o2 = orientation(a, b, c), orientation(a, b, d)
    o3, o4 = orientation(c, d, a), orientation(c, d, b)
    if o1 == o2 == o3 == o4 == 0:
        common = sorted({p for p in (a, b, c, d)
                         if on_segment(a, b, p) and on_segment(c, d, p)},
                        key=lambda p: (p.x, p.y))
        return common if len(common) < 3 else [common[0], common[-1]]
    if o1 * o2 > 0 or o3 * o4 > 0:
        return []
    l = support_line(a.x, a.y, b.x, b.y)
    m = support_line(c.x, c.y, d.x, d.y)
    return [normalize_point(l.b * m.c - l.c * m.b,
                            l.c * m.a - l.a * m.c,
                            l.a * m.b - l.b * m.a)]


def compare_directions(dx: int, dy: int, ex: int, ey: int) -> int:
    first = 0 if dy > 0 or (dy == 0 and dx > 0) else 1
    second = 0 if ey > 0 or (ey == 0 and ex > 0) else 1
    return sign(first - second) if first != second else -sign(dx * ey - dy * ex)


def midpoint(p: Point, q: Point) -> Point:
    return normalize_point(p.x * q.w + q.x * p.w,
                           p.y * q.w + q.y * p.w, 2 * p.w * q.w)


def locate_in_ring(ring: list[Point], p: Point) -> int:
    """One simple integer ring; -1 outside, 0 boundary, +1 inside."""
    inside = False
    for i, a in enumerate(ring):
        b = ring[(i + 1) % len(ring)]
        side = ((b.x - a.x) * (p.y - a.y * p.w)
                - (b.y - a.y) * (p.x - a.x * p.w))
        if (side == 0 and min(a.x, b.x) * p.w <= p.x <= max(a.x, b.x) * p.w
                and min(a.y, b.y) * p.w <= p.y <= max(a.y, b.y) * p.w):
            return 0
        if ((a.y * p.w <= p.y < b.y * p.w and side > 0)
                or (b.y * p.w <= p.y < a.y * p.w and side < 0)):
            inside = not inside
    return 1 if inside else -1

# Materialized overlay extension. The complete frozen legacy kernel precedes this.
from functools import cmp_to_key


@dataclass
class SourceSegment:
    a: Point
    b: Point


@dataclass
class BoundaryEdge:
    u: int
    v: int
    left_mask: int
    right_mask: int
    left_selected: int
    right_selected: int


@dataclass
class Boundary:
    source_count: int
    segments: list[SourceSegment]
    vertices: list[Point]
    edges: list[BoundaryEdge]


@dataclass
class Halfedge:
    next: int
    left_face: int


@dataclass
class Face:
    mask: int
    selected: int
    component: int
    complement: int
    walk_starts: list[int]


@dataclass
class BoundaryWalk:
    component: int
    halfedges: list[int]


@dataclass
class Incidence:
    component: int
    complement: int


@dataclass
class Location:
    classification: int
    faces: list[int]
    components: list[int]
    complements: list[int]


@dataclass
class ContainsQuery:
    a: int
    b: int


@dataclass
class ContainsAnswer:
    a: int
    b: int
    contained: int


@dataclass
class Topology:
    halfedges: list[Halfedge]
    faces: list[Face]
    local_holes: list[int]
    complement_count: int
    walks: list[BoundaryWalk]
    incidences: list[Incidence]
    locations: list[Location]
    contains: list[ContainsAnswer]


def overlay(layers, formula):
    return Boundary(0, [], [], [])

def analyze(boundary, queries, contains_queries):
    return Topology([], [], [], 0, [], [], [], [])

def compose(boundary, layer, op):
    return Boundary(0, [], [], [])

def encode_boundary(boundary):
    return []

def decode_boundary(values):
    return Boundary(0, [], [], [])
