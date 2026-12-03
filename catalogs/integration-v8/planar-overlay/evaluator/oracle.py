"""Independent Fraction geometry; global faces come from vertical cells/event columns.

No feature implementation, native output, numerical primitive or gold kernel is imported.
"""
from fractions import Fraction as F
from functools import cmp_to_key
from math import gcd, lcm
from pathlib import Path
import json


class Invalid(ValueError):
    pass


class DSU:
    def __init__(self, n=0):
        self.p = list(range(n))

    def add(self):
        self.p.append(len(self.p))
        return len(self.p) - 1

    def find(self, a):
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.p[b] = a


def sub(a, b):
    return a[0] - b[0], a[1] - b[1]


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def on(p, a, b):
    return cross(sub(p, a), sub(b, a)) == 0 and all(min(a[i], b[i]) <= p[i] <= max(a[i], b[i]) for i in (0, 1))


def intersections(a, b, c, d):
    ab, cd = sub(b, a), sub(d, c)
    den = cross(ab, cd)
    if den:
        t, u = cross(sub(c, a), cd) / den, cross(sub(c, a), ab) / den
        return [(a[0] + t * ab[0], a[1] + t * ab[1])] if 0 <= t <= 1 and 0 <= u <= 1 else []
    return list({p for p in (a, b, c, d) if on(p, a, b) and on(p, c, d)})


def split(segments):
    cuts = [set(s) for s in segments]
    for i, (a, b) in enumerate(segments):
        for j in range(i):
            ps = intersections(a, b, *segments[j])
            cuts[i].update(ps)
            cuts[j].update(ps)
    pieces = set()
    for ps in cuts:
        ordered = sorted(ps)
        pieces.update(zip(ordered, ordered[1:]))
    vertices = sorted({p for edge in pieces for p in edge})
    ids = {p: i for i, p in enumerate(vertices)}
    return vertices, sorted((ids[a], ids[b]) for a, b in pieces)


class Atlas:
    """Exact trapezoidal cells joined only through open event-column intervals."""
    def __init__(self, vertices, edges):
        self.v, self.e = vertices, edges
        xs = sorted({p[0] for p in vertices})
        ys = [p[1] for p in vertices]
        self.bottom, self.top = (min(ys) - 1, max(ys) + 1) if ys else (F(-1), F(1))
        self.xs = ([xs[0] - 1] + xs + [xs[-1] + 1]) if xs else [F(-1), F(1)]
        self.dsu, self.slabs, self.samples = DSU(), [], {}
        for left, right in zip(self.xs, self.xs[1:]):
            mid = (left + right) / 2
            crossing = sorted((self.y_at(i, mid), i) for i, (u, v) in enumerate(edges)
                              if vertices[u][0] < mid < vertices[v][0])
            heights = [self.bottom] + [y for y, _ in crossing] + [self.top]
            cells = [self.dsu.add() for _ in range(len(heights) - 1)]
            for cell, low, high in zip(cells, heights, heights[1:]):
                self.samples[cell] = (mid, (low + high) / 2)
            self.slabs.append((crossing, cells))
        for event in range(1, len(self.xs) - 1):
            x = self.xs[event]
            stops = {self.bottom, self.top}
            vertical = []
            for i, (u, v) in enumerate(edges):
                a, b = vertices[u], vertices[v]
                if a[0] == b[0] == x:
                    stops.update((a[1], b[1])); vertical.append((a[1], b[1]))
                elif a[0] <= x <= b[0] and a[0] != b[0]:
                    stops.add(self.y_at(i, x))
            heights = sorted(stops)
            for low, high in zip(heights, heights[1:]):
                y = (low + high) / 2
                if any(a < y < b for a, b in vertical):
                    continue
                left = self.at_limit(event - 1, x, y)
                right = self.at_limit(event, x, y)
                if left is not None and right is not None:
                    self.dsu.union(left, right)
        self.outside = self.dsu.find(self.slabs[0][1][0])

    def y_at(self, i, x):
        a, b = (self.v[j] for j in self.e[i])
        return a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0])

    def at_limit(self, slab, x, y):
        crossing, cells = self.slabs[slab]
        heights = [self.bottom] + [self.y_at(i, x) for _, i in crossing] + [self.top]
        return next((cell for cell, low, high in zip(cells, heights, heights[1:]) if low < y < high), None)

    def sides(self, i):
        a, b = (self.v[j] for j in self.e[i])
        if a[0] == b[0]:
            event = self.xs.index(a[0]); y = (a[1] + b[1]) / 2
            cells = self.at_limit(event - 1, a[0], y), self.at_limit(event, a[0], y)
        else:
            slab = next(s for s in range(len(self.slabs)) if a[0] <= self.xs[s] < self.xs[s + 1] <= b[0])
            crossing, ids = self.slabs[slab]
            j = next(j for j, (_, edge) in enumerate(crossing) if edge == i)
            cells = ids[j + 1], ids[j]
        if any(c is None for c in cells):
            raise Invalid("missing open side cell")
        return tuple(self.dsu.find(c) for c in cells)

    def locate(self, p):
        x, y = p
        if x <= self.xs[0] or x >= self.xs[-1] or y <= self.bottom or y >= self.top:
            return self.outside
        for s in range(len(self.slabs)):
            if self.xs[s] <= x <= self.xs[s + 1]:
                cell = self.at_limit(s, x, y)
                if cell is not None:
                    return self.dsu.find(cell)
        raise Invalid("point on graph passed to open-cell location")


def angle_compare(a, b):
    half = lambda d: 0 if d[1] > 0 or (d[1] == 0 and d[0] > 0) else 1
    x, y = half(a), half(b)
    if x != y:
        return x - y
    c = cross(a, b)
    return -1 if c > 0 else 1 if c < 0 else 0


def orbits(nxt, included=None):
    included = set(range(len(nxt))) if included is None else set(included)
    seen, result = set(), []
    for start in sorted(included):
        if start in seen:
            continue
        walk, h = [], start
        while h not in seen:
            if h not in included:
                raise Invalid("walk leaves halfedge set")
            seen.add(h); walk.append(h); h = nxt[h]
        if h != start:
            raise Invalid("nonpermutation walk")
        minimum = walk.index(min(walk))
        result.append(walk[minimum:] + walk[:minimum])
    return sorted(result)


def ring_inside(p, ring):
    x, y = p; odd = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > y) != (b[1] > y):
            crossing = a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if crossing > x:
                odd = not odd
    return odd


def layer_inside(p, rings):
    return sum(ring_inside(p, ring) for ring in rings) % 2


def evaluate(mask, formula):
    stack = []
    for t in formula:
        if t < 3:
            stack.append(bool(mask & (1 << t)))
        else:
            b, a = stack.pop(), stack.pop()
            stack.append({3: a or b, 4: a and b, 5: a and not b, 6: a != b}[t])
    return int(stack[0])


def segments_of(layer):
    return [(a, b) for ring in layer for a, b in zip(ring, ring[1:] + ring[:1])]


def make_boundary(k, registry, label):
    vertices, edges = split(registry)
    atlas = Atlas(vertices, edges)
    labels = {}
    for cell, p in atlas.samples.items():
        root, value = atlas.dsu.find(cell), label(p)
        if root in labels and labels[root] != value:
            raise Invalid("labels not constant on an open global face")
        labels[root] = value
    labeled = [(u, v, *labels[left], *labels[right]) for (u, v), (left, right) in
               zip(edges, [atlas.sides(i) for i in range(len(edges))])]
    # Public edge order is masks first, then selected flags.
    labeled = [(u, v, lm, rm, ls, rs) for u, v, lm, ls, rm, rs in labeled]
    return {"k": k, "registry": registry, "vertices": vertices, "edges": labeled}


def overlay(layers, formula):
    registry = [edge for layer in layers for edge in segments_of(layer)]
    def label(p):
        mask = sum(layer_inside(p, layer) << i for i, layer in enumerate(layers))
        return mask, evaluate(mask, formula)
    return make_boundary(len(layers), registry, label)


def topology(boundary, queries=(), contains=()):
    vs, labeled = boundary["vertices"], boundary["edges"]
    edges = [(e[0], e[1]) for e in labeled]
    atlas = Atlas(vs, edges)
    side_roots = [atlas.sides(i) for i in range(len(edges))]
    incident = {}
    for e, (left, right) in enumerate(side_roots):
        incident.setdefault(left, []).append(2 * e); incident.setdefault(right, []).append(2 * e + 1)
    roots = [atlas.outside] + sorted((r for r in incident if r != atlas.outside), key=lambda r: min(incident[r]))
    ids = {r: i for i, r in enumerate(roots)}
    lefts = [ids[r] for sides in side_roots for r in sides]
    labels = {0: (0, 0)}
    for i, e in enumerate(labeled):
        for face, value in ((lefts[2 * i], (e[2], e[4])), (lefts[2 * i + 1], (e[3], e[5]))):
            if face in labels and labels[face] != value:
                raise Invalid("inconsistent literal face labels")
            labels[face] = value
    n = len(roots); outgoing = [[] for _ in vs]
    for h in range(2 * len(edges)):
        u, v = edges[h // 2]
        outgoing[u if h % 2 == 0 else v].append(h)
    def origin(h):
        return edges[h // 2][h % 2]
    def target(h):
        return edges[h // 2][1 - h % 2]
    for u, hs in enumerate(outgoing):
        hs.sort(key=cmp_to_key(lambda a, b: angle_compare(sub(vs[target(a)], vs[u]), sub(vs[target(b)], vs[u]))))
    nxt = [outgoing[target(h)][(outgoing[target(h)].index(h ^ 1) - 1) % len(outgoing[target(h)])] for h in range(2 * len(edges))]
    full_walks = orbits(nxt)
    walks_by_face = [[] for _ in roots]
    for walk in full_walks:
        face = lefts[walk[0]]
        if any(lefts[h] != face for h in walk):
            raise Invalid("slab grouping contradicts local face walk")
        walks_by_face[face].append(walk[0])
    selected = [labels[i][1] for i in range(n)]
    union = DSU(n)
    for e in range(len(edges)):
        a, b = lefts[2 * e:2 * e + 2]
        if selected[a] == selected[b]:
            union.union(a, b)
    components = sorted({union.find(i) for i in range(n) if selected[i]}, key=lambda r: min(i for i in range(n) if union.find(i) == r))
    outside = union.find(0)
    groups = [outside] + sorted({union.find(i) for i in range(n) if not selected[i]} - {outside}, key=lambda r: min(i for i in range(n) if union.find(i) == r))
    comp = [components.index(union.find(i)) if selected[i] else -1 for i in range(n)]
    group = [groups.index(union.find(i)) if not selected[i] else -1 for i in range(n)]
    complements = []
    for c in range(len(components)):
        dsu = DSU(n)
        for e in range(len(edges)):
            a, b = lefts[2 * e:2 * e + 2]
            if comp[a] != c and comp[b] != c:
                dsu.union(a, b)
        complements.append(dsu)
    holes = [len({d.find(i) for i in range(n) if comp[i] != c}) - 1 for c, d in enumerate(complements)]
    active = {h for h in range(len(nxt)) if selected[lefts[h]] and not selected[lefts[h ^ 1]]}
    bnxt = list(nxt)
    for h in active:
        hs = outgoing[target(h)]; at = hs.index(h ^ 1)
        bnxt[h] = next(hs[(at - step) % len(hs)] for step in range(1, len(hs) + 1) if hs[(at - step) % len(hs)] in active)
    boundary_walks = orbits(bnxt, active)
    walks = [(comp[lefts[w[0]]], w) for w in boundary_walks]
    incidences = sorted({(comp[lefts[h]], group[lefts[h ^ 1]]) for h in active})
    locations = []
    for p in queries:
        touching = [i for i, point in enumerate(vs) if point == p]
        if touching:
            fs = sorted({lefts[h] for i in touching for h in outgoing[i]})
        else:
            hit = next((e for e, (u, v) in enumerate(edges) if on(p, vs[u], vs[v])), None)
            fs = sorted(set(lefts[2 * hit:2 * hit + 2])) if hit is not None else [ids[atlas.locate(p)]]
        cs = sorted({comp[f] for f in fs} - {-1}); gs = sorted({group[f] for f in fs} - {-1})
        locations.append((0 if cs and gs else 1 if cs else -1, fs, cs, gs))
    answers = []
    for a, b in contains:
        representative = next(i for i in range(n) if comp[i] == b)
        answers.append((a, b, int(a != b and complements[a].find(representative) != complements[a].find(0))))
    return {"halfedges": list(zip(nxt, lefts)), "faces": [(labels[i][0], selected[i], comp[i], group[i], sorted(walks_by_face[i])) for i in range(n)],
            "local_holes": holes, "groups": len(groups), "walks": walks, "incidences": incidences, "locations": locations, "contains": answers,
            "atlas": atlas, "root_face": ids, "face_comp": comp, "face_group": group, "full_walks": full_walks}


def compose(boundary, layer, op):
    old = topology(boundary)
    def label(p):
        f = old["root_face"][old["atlas"].locate(p)]
        mask = old["faces"][f][1] | (layer_inside(p, layer) << 1)
        return mask, evaluate(mask, [0, 1, op])
    return make_boundary(2, boundary["registry"] + segments_of(layer), label)


def homogeneous(p):
    w = lcm(p[0].denominator, p[1].denominator)
    return int(p[0] * w), int(p[1] * w), w


def encode_b(b):
    out = [100, 1, b["k"], len(b["registry"])]
    for a, c in b["registry"]:
        out += [int(a[0]), int(a[1]), int(c[0]), int(c[1])]
    out += [len(b["vertices"])]
    for p in b["vertices"]:
        out += list(homogeneous(p))
    out += [len(b["edges"])]
    for e in b["edges"]:
        out += list(e)
    return out


def encode_t(t):
    out = [200, 1, len(t["halfedges"])]
    for pair in t["halfedges"]:
        out += list(pair)
    out += [len(t["faces"])]
    for mask, selected, c, g, walks in t["faces"]:
        out += [mask, selected, c, g, len(walks)] + walks
    out += [len(t["local_holes"])] + t["local_holes"] + [t["groups"], len(t["walks"])]
    for c, walk in t["walks"]:
        out += [c, len(walk)] + walk
    out += [len(t["incidences"])]
    for pair in t["incidences"]:
        out += list(pair)
    out += [len(t["locations"])]
    for location, fs, cs, gs in t["locations"]:
        out += [location, len(fs)] + fs + [len(cs)] + cs + [len(gs)] + gs
    out += [len(t["contains"])]
    for triple in t["contains"]:
        out += list(triple)
    return out


class Reader:
    def __init__(self, text):
        try:
            self.a = [int(x) for x in text.split()]
        except ValueError as error:
            raise Invalid("noninteger output") from error
        self.i = 0

    def take(self):
        if self.i >= len(self.a):
            raise Invalid("incomplete sequence")
        x = self.a[self.i]; self.i += 1; return x

    def count(self, cap=10000):
        n = self.take()
        if not 0 <= n <= cap:
            raise Invalid("invalid count")
        return n

    def point(self):
        x, y, w = self.take(), self.take(), self.take()
        if w <= 0:
            raise Invalid("nonpositive point denominator")
        return F(x, w), F(y, w)

    def layer(self):
        return [[(F(self.take()), F(self.take())) for _ in range(self.count())] for _ in range(self.count())]

    def layers(self):
        return [self.layer() for _ in range(self.count(3))]

    def formula(self):
        return [self.take() for _ in range(self.count(15))]

    def queries(self):
        ps = [self.point() for _ in range(self.count(16))]
        pairs = [(self.take(), self.take()) for _ in range(self.count(16))]
        return ps, pairs

    def boundary(self):
        if [self.take(), self.take()] != [100, 1]:
            raise Invalid("missing B1")
        k, m = self.count(3), self.count(24)
        registry = [((F(self.take()), F(self.take())), (F(self.take()), F(self.take()))) for _ in range(m)]
        vertices = [self.point() for _ in range(self.count(3000))]
        edges = [tuple(self.take() for _ in range(6)) for _ in range(self.count(5000))]
        for u, v, lm, rm, ls, rs in edges:
            if not 0 <= u < len(vertices) or not 0 <= v < len(vertices) or vertices[u] == vertices[v] or not 0 <= lm < 1 << k or not 0 <= rm < 1 << k or ls not in (0, 1) or rs not in (0, 1):
                raise Invalid("invalid boundary edge")
        return {"k": k, "registry": registry, "vertices": vertices, "edges": edges}

    def end(self):
        if self.i != len(self.a):
            raise Invalid("extra sequence tokens")


def request(text):
    r = Reader(text); mode = r.take(); initial = None
    if mode in (10, 13):
        layers = r.layers(); formula = r.formula(); boundary = overlay(layers, formula)
        if mode == 13:
            initial = boundary; layer = r.layer(); op = r.take(); boundary = compose(boundary, layer, op)
    elif mode in (11, 12):
        boundary = r.boundary()
        if mode == 12:
            layer = r.layer(); op = r.take(); boundary = compose(boundary, layer, op)
    else:
        raise Invalid("legacy request; use separately frozen lookup")
    queries, pairs = r.queries(); r.end()
    result = topology(boundary, queries, pairs)
    return initial, boundary, result, queries, pairs


def answer(text):
    initial, b, t, _, _ = request(text)
    words = (encode_b(initial) if initial is not None else []) + encode_b(b) + encode_t(t)
    return " ".join(map(str, words))


def main():
    root = Path(__file__).resolve().parents[3]
    own = Path(__file__).resolve().parent
    cases = json.loads((root / "results/difficulty-v8-development/geometry-feature/proposed-inputs.json").read_text())
    legacy_root = root / "results/difficulty-v8-development/geometry-baseline"
    legacy = {r["input"]: r["expected"] for r in json.loads((legacy_root / "legacy-cases.json").read_text())}
    held = json.loads((own / "manual-hold.json").read_text())
    checks = []
    for row in held["root_hand_packets"]:
        _, b, t, _, _ = request(row["input"])
        expected = row["expected"]
        actual = {"vertices": len(b["vertices"]), "atomic_edges": len(b["edges"]), "global_faces": len(t["faces"]),
                  "components": len(t["local_holes"]), "global_holes": t["groups"] - 1,
                  "component_local_holes": sorted(t["local_holes"]), "selected_boundary_walk_lengths": sorted(len(w) for _, w in t["walks"])}
        for key, value in actual.items():
            assert value == expected[key], (row["id"], key, value, expected[key])
        for actual_q, expected_q in zip(t["locations"], expected["point_queries"]):
            assert (actual_q[0], len(actual_q[1]), len(actual_q[2]), len(actual_q[3])) == (expected_q["location"], expected_q["incident_faces"], expected_q["incident_components"], expected_q["incident_complement_groups"])
        checks.append({"id": row["id"], "passed": True, "actual": actual})
    outputs = [{**row, "expected": legacy[row["input"]] if int(row["input"].split()[0]) < 10 else answer(row["input"])} for row in cases]
    with (own / "independent-answers.json").open("x") as stream:
        stream.write(json.dumps(outputs, indent=2) + "\n")
    with (own / "independent-answers.txt").open("x") as stream:
        stream.write("\n".join(row["expected"] for row in outputs) + "\n")
    (own / "manual-checks.json").write_text(json.dumps(checks, indent=2) + "\n")
    print("held independent complete answers", len(outputs))


if __name__ == "__main__":
    main()
