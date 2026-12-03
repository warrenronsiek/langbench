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


def _direction(a, b):
    return b.x * a.w - a.x * b.w, b.y * a.w - a.y * b.w


def _probe_orientation(a, b, probe):
    p, dx, dy = probe
    constant = orientation(a, b, p)
    if constant:
        return constant
    ex, ey = _direction(a, b)
    return sign(ex * dy - ey * dx)


def _probe_y(a, probe):
    p, _, dy = probe
    constant = sign(a.y * p.w - p.y * a.w)
    return constant if constant else -sign(dy)


def _winding(edges, probe):
    count = 0
    for a, b in edges:
        ay, by = _probe_y(a, probe), _probe_y(b, probe)
        if ay <= 0 < by and _probe_orientation(a, b, probe) > 0:
            count += 1
        elif by <= 0 < ay and _probe_orientation(a, b, probe) < 0:
            count -= 1
    return count


def _ring_edges(ring):
    return list(zip(ring, ring[1:] + ring[:1]))


def _layer_contains(layer, probe):
    return sum(_winding(_ring_edges(ring), probe) != 0 for ring in layer) % 2


def _formula_value(tokens, mask):
    stack = []
    for token in tokens:
        if token < 3:
            stack.append(bool(mask & (1 << token)))
        else:
            b, a = stack.pop(), stack.pop()
            stack.append(_boolean(a, b, token))
    return int(stack[0])


def _boolean(a, b, op):
    if op == 3:
        return bool(a or b)
    if op == 4:
        return bool(a and b)
    if op == 5:
        return bool(a and not b)
    return bool(a) != bool(b)


def _source_segments(layers):
    return [SourceSegment(a, b) for layer in layers for ring in layer
            for a, b in _ring_edges(ring)]


def _geometry(segments):
    points = {p for segment in segments for p in (segment.a, segment.b)}
    for i, segment in enumerate(segments):
        for other in segments[:i]:
            points.update(segment_intersection(segment.a, segment.b, other.a, other.b))
    vertices = sorted(points, key=cmp_to_key(compare_points))
    edges = set()
    for segment in segments:
        a, b = segment.a, segment.b
        if compare_points(a, b) > 0:
            a, b = b, a
        line = support_line(a.x, a.y, b.x, b.y)
        cut = [i for i, p in enumerate(vertices) if line_side(line, p) == 0
               and compare_points(a, p) <= 0 and compare_points(p, b) <= 0]
        edges.update(zip(cut, cut[1:]))
    return vertices, [BoundaryEdge(u, v, 0, 0, 0, 0) for u, v in sorted(edges)]


class _Embedding:
    """Local halfedge walks plus global face identity from exact winding signatures."""
    def __init__(self, vertices, edges):
        self.vertices, self.edges = vertices, edges
        self.out = [[] for _ in vertices]
        self.origin, self.target = [], []
        for i, edge in enumerate(edges):
            self.origin.extend((edge.u, edge.v))
            self.target.extend((edge.v, edge.u))
            self.out[edge.u].append(2 * i)
            self.out[edge.v].append(2 * i + 1)
        directions = [_direction(vertices[a], vertices[b])
                      for a, b in zip(self.origin, self.target)]
        self.position = [0] * len(self.origin)
        for outgoing in self.out:
            outgoing.sort(key=cmp_to_key(lambda a, b: compare_directions(*directions[a], *directions[b])))
            for i, h in enumerate(outgoing):
                self.position[h] = i
        self.next = [self.out[b][(self.position[h ^ 1] - 1) % len(self.out[b])]
                     for h, b in enumerate(self.target)]
        self.walks = _cycles(self.next, range(len(self.next)))
        self.walk_edges = [[(vertices[self.origin[h]], vertices[self.target[h]]) for h in walk]
                           for walk in self.walks]
        self.probes = []
        for walk in self.walks:
            h = walk[0]
            a, b = vertices[self.origin[h]], vertices[self.target[h]]
            dx, dy = directions[h]
            self.probes.append((midpoint(a, b), -dy, dx))
        signatures = [self.signature(probe) for probe in self.probes]
        zero = (0,) * len(self.walks)
        groups = {}
        for i, signature in enumerate(signatures):
            groups.setdefault(signature, []).append(i)
        if not groups:
            groups[zero] = []
        ordered = sorted(groups, key=lambda s: (s != zero, min((self.walks[w][0] for w in groups[s]), default=-1)))
        self.signature_face = {signature: i for i, signature in enumerate(ordered)}
        self.face_walks = [[self.walks[w][0] for w in groups[s]] for s in ordered]
        self.face_probes = [self.probes[groups[s][0]] if groups[s] else None for s in ordered]
        self.face = [0] * len(self.next)
        for i, walk in enumerate(self.walks):
            face = self.signature_face[signatures[i]]
            for h in walk:
                self.face[h] = face

    def signature(self, probe):
        return tuple(_winding(edges, probe) for edges in self.walk_edges)

    def incident_faces(self, point):
        for v, p in enumerate(self.vertices):
            if equal_points(p, point):
                return sorted({self.face[h] for h in self.out[v]})
        for e, edge in enumerate(self.edges):
            a, b = self.vertices[edge.u], self.vertices[edge.v]
            if (orientation(a, b, point) == 0 and compare_points(a, point) <= 0
                    and compare_points(point, b) <= 0):
                return sorted({self.face[2 * e], self.face[2 * e + 1]})
        return [self.signature_face[self.signature((point, 0, 0))]]


def _cycles(successor, domain):
    unseen = set(domain)
    result = []
    while unseen:
        start = min(unseen)
        cycle, h = [], start
        while h in unseen:
            unseen.remove(h)
            cycle.append(h)
            h = successor[h]
        result.append(cycle)
    return sorted(result)


def _materialize(segments, source_count, label_face):
    vertices, edges = _geometry(segments)
    embedding = _Embedding(vertices, edges)
    labels = [(0, 0)] + [label_face(probe) for probe in embedding.face_probes[1:]]
    for e, edge in enumerate(edges):
        edge.left_mask, edge.left_selected = labels[embedding.face[2 * e]]
        edge.right_mask, edge.right_selected = labels[embedding.face[2 * e + 1]]
    registry = [SourceSegment(Point(s.a.x, s.a.y, 1), Point(s.b.x, s.b.y, 1)) for s in segments]
    return Boundary(source_count, registry, vertices, edges)


def overlay(layers, formula):
    def label_face(probe):
        mask = sum(_layer_contains(layer, probe) << i for i, layer in enumerate(layers))
        return mask, _formula_value(formula, mask)
    return _materialize(_source_segments(layers), len(layers), label_face)


def compose(boundary, layer, op):
    active = []
    for edge in boundary.edges:
        if edge.left_selected != edge.right_selected:
            a, b = boundary.vertices[edge.u], boundary.vertices[edge.v]
            active.append((a, b) if edge.left_selected else (b, a))
    def label_face(probe):
        a, b = int(_winding(active, probe) != 0), _layer_contains(layer, probe)
        return a + 2 * b, int(_boolean(a, b, op))
    return _materialize(boundary.segments + _source_segments([layer]), 2, label_face)


class _UnionFind:
    def __init__(self, count):
        self.parent = list(range(count))

    def find(self, a):
        while self.parent[a] != a:
            self.parent[a] = self.parent[self.parent[a]]
            a = self.parent[a]
        return a

    def join(self, a, b):
        self.parent[self.find(b)] = self.find(a)


def analyze(boundary, queries, contains_queries):
    graph = _Embedding(boundary.vertices, boundary.edges)
    count = len(graph.face_walks)
    masks, selected = [0] * count, [0] * count
    for h, f in enumerate(graph.face):
        edge = boundary.edges[h // 2]
        masks[f] = edge.left_mask if h % 2 == 0 else edge.right_mask
        selected[f] = edge.left_selected if h % 2 == 0 else edge.right_selected
    union = _UnionFind(count)
    for e in range(len(boundary.edges)):
        a, b = graph.face[2 * e], graph.face[2 * e + 1]
        if selected[a] == selected[b]:
            union.join(a, b)
    selected_groups, free_groups = {}, {}
    for f in range(count):
        groups = selected_groups if selected[f] else free_groups
        groups.setdefault(union.find(f), []).append(f)
    components = sorted(selected_groups.values(), key=lambda fs: fs[0])
    complements = sorted(free_groups.values(), key=lambda fs: (0 not in fs, fs[0]))
    component_of, complement_of = [-1] * count, [-1] * count
    for c, faces in enumerate(components):
        for f in faces:
            component_of[f] = c
    for c, faces in enumerate(complements):
        for f in faces:
            complement_of[f] = c
    local_holes, enclosure = [], []
    for c in range(len(components)):
        free = _UnionFind(count)
        for e in range(len(boundary.edges)):
            a, b = graph.face[2 * e], graph.face[2 * e + 1]
            if component_of[a] != c and component_of[b] != c:
                free.join(a, b)
        local_holes.append(len({free.find(f) for f in range(count) if component_of[f] != c}) - 1)
        enclosure.append([int(d != c and free.find(faces[0]) != free.find(0))
                          for d, faces in enumerate(components)])
    active, incidence = set(), set()
    for e, edge in enumerate(boundary.edges):
        if edge.left_selected != edge.right_selected:
            h = 2 * e if edge.left_selected else 2 * e + 1
            active.add(h)
            incidence.add((component_of[graph.face[h]], complement_of[graph.face[h ^ 1]]))
    boundary_next = {}
    for h in active:
        outgoing = graph.out[graph.target[h]]
        position = graph.position[h ^ 1]
        for offset in range(1, len(outgoing) + 1):
            candidate = outgoing[(position - offset) % len(outgoing)]
            if candidate in active:
                boundary_next[h] = candidate
                break
    walks = [BoundaryWalk(component_of[graph.face[cycle[0]]], cycle)
             for cycle in _cycles(boundary_next, active)]
    locations = []
    for point in queries:
        faces = graph.incident_faces(point)
        cs = sorted({component_of[f] for f in faces if selected[f]})
        gs = sorted({complement_of[f] for f in faces if not selected[f]})
        classification = 0 if cs and gs else 1 if cs else -1
        locations.append(Location(classification, faces, cs, gs))
    return Topology([Halfedge(n, f) for n, f in zip(graph.next, graph.face)],
                    [Face(masks[f], selected[f], component_of[f], complement_of[f], graph.face_walks[f])
                     for f in range(count)], local_holes, len(complements), walks,
                    [Incidence(c, g) for c, g in sorted(incidence)], locations,
                    [ContainsAnswer(q.a, q.b, enclosure[q.a][q.b]) for q in contains_queries])


def encode_boundary(boundary):
    values = [100, 1, boundary.source_count, len(boundary.segments)]
    for segment in boundary.segments:
        values.extend((segment.a.x, segment.a.y, segment.b.x, segment.b.y))
    values.append(len(boundary.vertices))
    for p in boundary.vertices:
        values.extend((p.x, p.y, p.w))
    values.append(len(boundary.edges))
    for e in boundary.edges:
        values.extend((e.u, e.v, e.left_mask, e.right_mask, e.left_selected, e.right_selected))
    return values


def decode_boundary(values):
    tokens = iter(values)
    marker, version, k, m = next(tokens), next(tokens), next(tokens), next(tokens)
    segments = [SourceSegment(Point(next(tokens), next(tokens), 1), Point(next(tokens), next(tokens), 1)) for _ in range(m)]
    vertices = [Point(next(tokens), next(tokens), next(tokens)) for _ in range(next(tokens))]
    edges = [BoundaryEdge(*(next(tokens) for _ in range(6))) for _ in range(next(tokens))]
    return Boundary(k, segments, vertices, edges)

# Constrained mesh extension. Every preceding baseline operation is preserved.
@dataclass(frozen=True)
class Triangle:
    component: int
    a: int
    b: int
    c: int


@dataclass(frozen=True)
class Mesh:
    component_count: int
    triangles: list[Triangle]


def triangulate(boundary: Boundary) -> Mesh:
    vertices = boundary.vertices
    topology = analyze(boundary, [], [])
    oriented_boundary = []
    edges = set()
    active = set()
    constraints = {}
    for index, edge in enumerate(boundary.edges):
        constraints[(edge.u, edge.v)] = index
        if edge.left_selected or edge.right_selected:
            edges.add((edge.u, edge.v))
            active.update((edge.u, edge.v))
        if edge.left_selected != edge.right_selected:
            a, b = vertices[edge.u], vertices[edge.v]
            oriented_boundary.append((a, b) if edge.left_selected else (b, a))

    # A maximal noncrossing straight-line graph in the selected open faces
    # triangulates those faces, including holes and dangling constraints.
    for u in sorted(active):
        for v in sorted(active):
            if u >= v or (u, v) in edges:
                continue
            a, b = vertices[u], vertices[v]
            if any(orientation(a, b, vertices[w]) == 0 for w in range(u + 1, v)):
                continue
            crossing = False
            for x, y in edges:
                if u in (x, y) or v in (x, y):
                    continue
                c, d = vertices[x], vertices[y]
                if (orientation(a, b, c) * orientation(a, b, d) < 0
                        and orientation(c, d, a) * orientation(c, d, b) < 0):
                    crossing = True
                    break
            if not crossing and _winding(oriented_boundary, (midpoint(a, b), 0, 0)):
                edges.add((u, v))

    outgoing = [[] for _ in vertices]
    for u, v in sorted(edges):
        outgoing[u].append(v)
        outgoing[v].append(u)
    positions = {}
    for u in active:
        def compare(v, w):
            return compare_directions(*_direction(vertices[u], vertices[v]),
                                      *_direction(vertices[u], vertices[w]))
        outgoing[u].sort(key=cmp_to_key(compare))
        for i, v in enumerate(outgoing[u]):
            positions[(u, v)] = i
    seen, faces = set(), []
    for u, v in sorted((a, b) for a, neighbors in enumerate(outgoing) for b in neighbors):
        if (u, v) in seen:
            continue
        walk, edge = [], (u, v)
        while edge not in seen:
            seen.add(edge)
            a, b = edge
            walk.append(a)
            edge = (b, outgoing[b][(positions[(b, a)] - 1) % len(outgoing[b])])
        if len(walk) != 3:
            continue
        a, b, c = (vertices[i] for i in walk)
        if orientation(a, b, c) <= 0:
            continue
        dx, dy = _direction(a, b)
        if _winding(oriented_boundary, (midpoint(a, b), -dy, dx)):
            faces.append(walk)

    parent = list(range(len(faces)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    incidence, seeds = {}, []
    for t, face in enumerate(faces):
        for u, v in zip(face, face[1:] + face[:1]):
            key = (min(u, v), max(u, v))
            if key in incidence:
                parent[find(t)] = find(incidence[key])
            else:
                incidence[key] = t
            if key in constraints:
                h = 2 * constraints[key] + int(u > v)
                component = topology.faces[topology.halfedges[h].left_face].component
                assert component >= 0
                seeds.append((t, component))
    components = {}
    for t, component in seeds:
        root = find(t)
        assert root not in components or components[root] == component
        components[root] = component
    result = [Triangle(components[find(t)], *face) for t, face in enumerate(faces)]
    return Mesh(len(topology.local_holes), result)
