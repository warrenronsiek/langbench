import sys
from solution import (Point, normalize_point, support_line, compare_points, orientation,
                      Line, line_side, segment_intersection, compare_directions,
                      midpoint, locate_in_ring, gcd)


def legacy_run(values):
    mode, v = values[0], values[1:]
    def point(i):
        return Point(*v[i:i + 3])
    def packed(p):
        return f"{p.x} {p.y} {p.w}"
    if mode == 0:
        return packed(normalize_point(*v))
    if mode == 1:
        line = support_line(*v)
        return f"{line.a} {line.b} {line.c}"
    if mode == 2:
        return str(compare_points(point(0), point(3)))
    if mode == 3:
        return str(orientation(point(0), point(3), point(6)))
    if mode == 4:
        return str(line_side(Line(*v[:3]), point(3)))
    if mode == 5:
        ps = [Point(v[i], v[i + 1], 1) for i in range(0, 8, 2)]
        found = segment_intersection(*ps)
        return " ".join([str(len(found)), *(packed(p) for p in found)])
    if mode == 6:
        return str(compare_directions(*v))
    if mode == 7:
        return packed(midpoint(point(0), point(3)))
    if mode == 8:
        n = v[0]
        ring = [Point(v[i], v[i + 1], 1) for i in range(1, 1 + 2 * n, 2)]
        return str(locate_in_ring(ring, point(1 + 2 * n)))
    if mode == 9:
        return str(gcd(*v))
    raise ValueError("unknown mode")


import solution as g


class Reader:
    def __init__(self, values):
        self.values, self.position = values, 0

    def take(self):
        value = self.values[self.position]
        self.position += 1
        return value

    def layer(self):
        return [[g.Point(self.take(), self.take(), 1) for _ in range(self.take())]
                for _ in range(self.take())]

    def layers(self):
        return [self.layer() for _ in range(self.take())]

    def formula(self):
        return [self.take() for _ in range(self.take())]

    def boundary(self):
        start = self.position
        self.take(); self.take(); self.take()
        count = self.take()
        self.position += 4 * count
        count = self.take()
        self.position += 3 * count
        count = self.take()
        self.position += 6 * count
        return g.decode_boundary(self.values[start:self.position])

    def queries(self):
        points = [g.Point(self.take(), self.take(), self.take()) for _ in range(self.take())]
        contains = [g.ContainsQuery(self.take(), self.take()) for _ in range(self.take())]
        return points, contains


def topology_tokens(t):
    result = [200, 1, len(t.halfedges)]
    for h in t.halfedges:
        result.extend((h.next, h.left_face))
    result.append(len(t.faces))
    for f in t.faces:
        result.extend((f.mask, f.selected, f.component, f.complement, len(f.walk_starts), *f.walk_starts))
    result.extend((len(t.local_holes), *t.local_holes, t.complement_count, len(t.walks)))
    for walk in t.walks:
        result.extend((walk.component, len(walk.halfedges), *walk.halfedges))
    result.append(len(t.incidences))
    for incidence in t.incidences:
        result.extend((incidence.component, incidence.complement))
    result.append(len(t.locations))
    for q in t.locations:
        result.extend((q.classification, len(q.faces), *q.faces,
                       len(q.components), *q.components, len(q.complements), *q.complements))
    result.append(len(t.contains))
    for query in t.contains:
        result.extend((query.a, query.b, query.contained))
    return result


def feature_run(values):
    if values[0] < 10:
        return legacy_run(values)
    reader = Reader(values[1:])
    mode = values[0]
    prefix = []
    if mode in (10, 13):
        layers, formula = reader.layers(), reader.formula()
        boundary = g.overlay(layers, formula)
    else:
        boundary = reader.boundary()
    if boundary.source_count == 0:
        return "-999"
    if mode == 13:
        prefix = g.encode_boundary(boundary)
        boundary = g.decode_boundary(prefix)
    if mode in (12, 13):
        layer, op = reader.layer(), reader.take()
        boundary = g.compose(boundary, layer, op)
    queries, contains = reader.queries()
    encoded = g.encode_boundary(boundary)
    if mode == 13:
        boundary = g.decode_boundary(encoded)
    topology = g.analyze(boundary, queries, contains)
    return " ".join(map(str, prefix + encoded + topology_tokens(topology)))



def mesh_run(values):
    reader = Reader(values[1:])
    kind = reader.take()
    prefix = []
    if kind in (0, 2):
        boundary = reader.boundary()
    else:
        boundary = g.overlay(reader.layers(), reader.formula())
    if kind == 3:
        prefix = g.encode_boundary(boundary)
        boundary = g.decode_boundary(prefix)
    if kind in (2, 3):
        boundary = g.compose(boundary, reader.layer(), reader.take())
    encoded = g.encode_boundary(boundary)
    boundary = g.decode_boundary(encoded)
    mesh = g.triangulate(boundary)
    result = [300, 1, mesh.component_count, len(mesh.triangles)]
    for triangle in mesh.triangles:
        result.extend((triangle.component, triangle.a, triangle.b, triangle.c))
    return " ".join(map(str, prefix + encoded + result))


for line in sys.stdin:
    values = list(map(int, line.split()))
    print(mesh_run(values) if values[0] == 14 else feature_run(values))
