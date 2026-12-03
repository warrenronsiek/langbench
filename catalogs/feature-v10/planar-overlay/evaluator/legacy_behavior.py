"""Independent complete geometric observation, separate from canonical wire equality.

Only the public wire contract and the independent Fraction/slab oracle are used.
No specimen/native implementation is imported or executed. A returned strict
failure requires a complete parse and a coherent embedded geometric object.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("v10_mesh_legacy_geometry", Path(__file__).with_name("legacy_oracle.py"))
geo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(geo)
Invalid = geo.Invalid


class Incomplete(Invalid):
    pass


class Representation(Invalid):
    pass


class BoundedReader(geo.Reader):
    def __init__(self, text):
        if len(text) > 224 * 1024:
            raise Invalid("output exceeds public complete-line envelope")
        super().__init__(text)
        if any(abs(x) > 1 << 22 for x in self.a):
            raise Invalid("integer outside public output envelope")

    def boundary(self):
        if [self.take(), self.take()] != [100, 1]:
            raise Incomplete("missing B1")
        k, m = self.count(3), self.count(24)
        registry = [((F(self.take()), F(self.take())), (F(self.take()), F(self.take()))) for _ in range(m)]
        if any(abs(x) > 8 for s in registry for p in s for x in p):
            raise Representation("registry coordinate outside public domain")
        vertices = [self.point() for _ in range(self.count(324))]
        if any(abs(x) > 8 for p in vertices for x in p) or any(max(abs(x), abs(y)) > 4096 or w > 512 for x, y, w in map(geo.homogeneous, vertices)):
            raise Representation("vertex outside public coordinate envelope")
        edges = [tuple(self.take() for _ in range(6)) for _ in range(self.count(1128))]
        for u, v, lm, rm, ls, rs in edges:
            if not 0 <= u < len(vertices) or not 0 <= v < len(vertices) or vertices[u] == vertices[v] or not 0 <= lm < 1 << k or not 0 <= rm < 1 << k or ls not in (0, 1) or rs not in (0, 1):
                raise Representation("invalid boundary edge")
        return {"k": k, "registry": registry, "vertices": vertices, "edges": edges}


def cycle(xs):
    if not xs:
        raise Representation("empty walk")
    # Identical duplicated traversal is representation duplication, not topology.
    for n in range(1, len(xs) + 1):
        if len(xs) % n == 0 and xs == xs[:n] * (len(xs) // n):
            xs = xs[:n]
            break
    if len(set(xs)) != len(xs):
        raise Representation("walk repeats a physical halfedge")
    j = xs.index(min(xs))
    return tuple(xs[j:] + xs[:j])


def parse_t(r):
    if [r.take(), r.take()] != [200, 1]:
        raise Incomplete("missing T1")
    hs = [(r.take(), r.take()) for _ in range(r.count(2256))]
    fs = []
    for _ in range(r.count(1129)):
        mask, selected, c, g = (r.take() for _ in range(4))
        fs.append((mask, selected, c, g, [r.take() for _ in range(r.count(2256))]))
    holes = [r.count(1129) for _ in range(r.count(1129))]
    groups = r.count(1129)
    walks = []
    for _ in range(r.count(2256)):
        c = r.take()
        walks.append((c, [r.take() for _ in range(r.count(2256))]))
    incidences = [(r.take(), r.take()) for _ in range(r.count(2256))]
    locations = []
    for _ in range(r.count(16)):
        location = r.take()
        sets = [[r.take() for _ in range(r.count(2256))] for _ in range(3)]
        locations.append((location, *sets))
    contains = [tuple(r.take() for _ in range(3)) for _ in range(r.count(16))]
    return {"halfedges": hs, "faces": fs, "local_holes": holes, "groups": groups,
            "walks": walks, "incidences": incidences, "locations": locations, "contains": contains}


def parse_output(text, mode):
    r = BoundedReader(text)
    bs = [r.boundary() for _ in range(2 if mode == 13 else 1)]
    t = parse_t(r)
    r.end()
    return bs, t


def geometry_union_equal(sa, sb):
    """Exact coverage of every common-refinement relative edge interior."""
    if not sa and not sb:
        return True
    vs, es = geo.split(sa + sb)
    for u, v in es:
        p = ((vs[u][0] + vs[v][0]) / 2, (vs[u][1] + vs[v][1]) / 2)
        if any(geo.on(p, *s) for s in sa) != any(geo.on(p, *s) for s in sb):
            return False
    return True


def canonical_boundary(b):
    """Recover physical oriented pieces before interpreting any claimed IDs.

    Splits, noncanonical edge directions/IDs, and consistent duplicate vertices
    or edge occurrences are accepted. Crossing an undeclared non-degree-two
    vertex is rejected later by the expanded successor check.
    """
    vs, raw = b["vertices"], b["edges"]
    if not 1 <= b["k"] <= 3:
        raise Representation("invalid source channel count")
    if any(a == c for a, c in b["registry"]):
        raise Representation("zero-length registry segment")
    segments = [(vs[e[0]], vs[e[1]]) for e in raw]
    if set(vs) != {p for s in segments for p in s}:
        raise Representation("isolated or absent vertex")
    if not geometry_union_equal(segments, b["registry"]):
        raise Incomplete("edge geometry does not cover its complete source registry")
    vertices, es = geo.split(segments)
    edges, expansions = [], [[] for _ in range(2 * len(raw))]
    for i, (u, v) in enumerate(es):
        a, c = vertices[u], vertices[v]
        labels = []
        for j, (x, y, lm, rm, ls, rs) in enumerate(raw):
            p, q = vs[x], vs[y]
            if geo.on(a, p, q) and geo.on(c, p, q):
                forward = p < q
                labels.append((lm, rm, ls, rs) if forward else (rm, lm, rs, ls))
                expansions[2 * j].append(2 * i if forward else 2 * i + 1)
                expansions[2 * j + 1].append(2 * i + 1 if forward else 2 * i)
        if not labels or len(set(labels)) != 1:
            raise Representation("overlapping pieces have inconsistent side labels")
        edges.append((u, v, *labels[0]))
    def origin(h):
        e = edges[h // 2]
        return vertices[e[h % 2]]
    for h, path in enumerate(expansions):
        path.sort(key=origin, reverse=vs[raw[h // 2][h % 2]] > vs[raw[h // 2][1 - h % 2]])
    result = {"k": b["k"], "registry": b["registry"], "vertices": vertices, "edges": edges}
    try:
        top = geo.topology(result)
    except Invalid as error:
        raise Representation(str(error)) from error
    return result, top, expansions


def validate_report(b, report, queries, pair_count):
    """Validate physical representation; collect math claims that disagree.

    Invalid indices and broken walks are representation failures. A valid
    geometric object with wrong global grouping/counts or returned mathematical
    answers remains a complete semantic observation and can be a strict failure.
    """
    cb, truth, expansions = canonical_boundary(b)
    hs, fs = report["halfedges"], report["faces"]
    c, g = len(report["local_holes"]), report["groups"]
    if len(hs) != 2 * len(b["edges"]) or not fs or g < 1:
        raise Incomplete("missing halfedges/faces/complement")
    if len(report["locations"]) != len(queries) or len(report["contains"]) != pair_count:
        raise Incomplete("query answer count differs from request")
    if any(not 0 <= nxt < len(hs) or not 0 <= f < len(fs) for nxt, f in hs):
        raise Representation("halfedge next/face index out of range")
    for mask, selected, ci, gi, starts in fs:
        if not 0 <= mask < 1 << cb["k"] or selected not in (0, 1):
            raise Representation("face label outside declared type")
        if selected and (not 0 <= ci < c or gi != -1) or not selected and (ci != -1 or not 0 <= gi < g):
            raise Representation("face component/group index outside declared type")
        if any(not 0 <= h < len(hs) for h in starts):
            raise Representation("face walk index out of range")
    for ci, walk in report["walks"]:
        if not 0 <= ci < c or any(not 0 <= h < len(hs) for h in walk):
            raise Representation("boundary walk index out of range")
    if any(not 0 <= ci < c or not 0 <= gi < g for ci, gi in report["incidences"]):
        raise Representation("incidence index out of range")
    for loc, faces, comps, groups in report["locations"]:
        if loc not in (-1, 0, 1) or any(not 0 <= f < len(fs) for f in faces) or any(not 0 <= ci < c for ci in comps) or any(not 0 <= gi < g for gi in groups):
            raise Representation("point answer index outside declared type")
    if any(not 0 <= a < c or not 0 <= z < c or value not in (0, 1) for a, z, value in report["contains"]):
        raise Representation("enclosure answer outside declared type")
    nxt = [pair[0] for pair in hs]
    raw_orbits = geo.orbits(nxt)
    own_next = [pair[0] for pair in truth["halfedges"]]
    for h, path in enumerate(expansions):
        for a, z in zip(path, path[1:] + expansions[nxt[h]][:1]):
            if own_next[a] != z:
                raise Representation("successor is not the geometric local face successor")
    orbit_of, physical_orbits = {}, {}
    for j, orbit in enumerate(raw_orbits):
        expanded = cycle([p for h in orbit for p in expansions[h]])
        physical_orbits[j] = expanded
        for h in orbit:
            orbit_of[h] = j
    if set(physical_orbits.values()) != {tuple(w) for w in truth["full_walks"]}:
        raise Incomplete("full graph walk coverage incomplete")
    strict, label, notes = [], [], []
    # Recover reported global faces by all their physical incident halfedges.
    claimed = [set() for _ in fs]
    for h, (_, f) in enumerate(hs):
        claimed[f].update(expansions[h])
    actual_sets = [set() for _ in truth["faces"]]
    for h, (_, f) in enumerate(truth["halfedges"]):
        actual_sets[f].add(h)
    face_map = {}
    if not hs:
        if len(fs) != 1:
            strict.append("empty graph has more than one global face")
        face_map = {i: 0 for i in range(len(fs))}
    else:
        for f, members in enumerate(claimed):
            choices = {truth["halfedges"][h][1] for h in members}
            if len(choices) != 1:
                strict.append("reported global face merges distinct open faces" if choices else "reported global face has no geometric incidence")
            else:
                own = next(iter(choices)); face_map[f] = own
                if members != actual_sets[own]:
                    strict.append("reported global face splits a connected open face")
        if set(face_map.values()) != set(range(len(actual_sets))):
            strict.append("reported global face coverage differs")
    for f, (_, _, _, _, starts) in enumerate(fs):
        expected_orbits = {orbit_of[h] for h in range(len(hs)) if hs[h][1] == f}
        if {orbit_of[h] for h in starts} != expected_orbits:
            raise Incomplete("face does not enumerate all of its full walks")
        for j in expected_orbits:
            if any(hs[h][1] != f for h in raw_orbits[j]):
                strict.append("one local face walk changes global face identity")
    cmap, gmap = {}, {}
    for f, own in face_map.items():
        mask, selected, ci, gi, _ = fs[f]
        om, os, oc, og, _ = truth["faces"][own]
        if mask != om:
            label.append("reported face mask disagrees with its geometric edge side")
        if selected != os:
            strict.append("reported face selection disagrees with its geometric edge side")
            continue
        mapping, key, value = (cmap, ci, oc) if selected else (gmap, gi, og)
        if key in mapping and mapping[key] != value:
            strict.append("reported region identity merges disconnected geometric regions")
        mapping[key] = value
    if len(cmap) != c or len(set(cmap.values())) != len(truth["local_holes"]) or len(set(cmap.values())) != len(cmap):
        strict.append("selected component partition/count differs")
    if len(gmap) != g or len(set(gmap.values())) != truth["groups"] or len(set(gmap.values())) != len(gmap):
        strict.append("complement partition/global hole count differs")
    for ci, own in cmap.items():
        if report["local_holes"][ci] != truth["local_holes"][own]:
            strict.append("component local hole count differs")
    physical_active = set()
    expected_active = {(ci, tuple(w)) for ci, w in truth["walks"]}
    for ci, walk in report["walks"]:
        if not walk:
            raise Representation("empty active boundary walk")
        expanded = cycle([p for h in walk for p in expansions[h]])
        physical_active.add((cmap.get(ci, -2), expanded))
    if {w for _, w in physical_active} != {w for _, w in expected_active}:
        raise Representation("active boundary walks do not follow the complete geometric active graph")
    if physical_active != expected_active:
        strict.append("active boundary walk component ownership differs")
    actual_incidence = {(cmap.get(ci, -2), gmap.get(gi, -2)) for ci, gi in report["incidences"]}
    if actual_incidence != set(truth["incidences"]):
        strict.append("component/complement boundary incidence differs")
    own_queries = geo.topology(cb, queries)["locations"]
    for i, ((loc, faces, comps, groups), expected) in enumerate(zip(report["locations"], own_queries)):
        normalized = (loc, sorted({face_map.get(f, -2) for f in faces}), sorted({cmap.get(ci, -2) for ci in comps}), sorted({gmap.get(gi, -2) for gi in groups}))
        if normalized != expected:
            strict.append(f"point-sector/location answer {i} differs")
    pairs = [(cmap.get(a, -2), cmap.get(z, -2)) for a, z, _ in report["contains"]]
    if any(a < 0 or z < 0 for a, z in pairs):
        strict.append("enclosure references unmatched region identity")
    else:
        answers = geo.topology(cb, (), pairs)["contains"]
        if [value for _, _, value in report["contains"]] != [value for _, _, value in answers]:
            strict.append("enclosure answer differs")
    return {"boundary": cb, "topology": truth, "face_map": face_map, "component_map": cmap, "group_map": gmap,
            "reported_contains": [(a, z, value) for (a, z), (_, _, value) in zip(pairs, report["contains"])],
            "strict": sorted(set(strict)), "label": sorted(set(label)), "notes": notes}


def segments(b):
    return [(b["vertices"][e[0]], b["vertices"][e[1]]) for e in b["edges"]]


def object_compare(expected, actual):
    """Exhaustively match open cells and edge sides on a finite exact refinement."""
    eb, ab = expected["boundary"], actual["boundary"]
    et, at = expected["topology"], actual["topology"]
    vs, es = geo.split(segments(eb) + segments(ab))
    atlas = geo.Atlas(vs, es)
    strict, label = [], []
    fmap, cmap, gmap = defaultdict(set), defaultdict(set), defaultdict(set)
    cell_observations = []
    for root in sorted({atlas.dsu.find(c) for c in atlas.samples}):
        p = next(p for c, p in atlas.samples.items() if atlas.dsu.find(c) == root)
        ef = et["root_face"][et["atlas"].locate(p)]
        af = at["root_face"][at["atlas"].locate(p)]
        em, selected, ec, eg, _ = et["faces"][ef]
        am, actual_selected, ac, ag, _ = at["faces"][af]
        fmap[ef].add(af)
        if selected != actual_selected:
            strict.append("selected open arrangement cell differs")
        elif selected:
            cmap[ec].add(ac)
        else:
            gmap[eg].add(ag)
        if em != am:
            label.append("source membership differs on an open arrangement cell")
        cell_observations.append({"point": geo.homogeneous(p), "expected_face": ef, "actual_face": af, "expected_selected": selected, "actual_selected": actual_selected})
    def bijection(mapping, left_count, right_count):
        return len(mapping) == left_count and all(len(v) == 1 for v in mapping.values()) and len({x for v in mapping.values() for x in v}) == right_count == left_count
    if not bijection(fmap, len(et["faces"]), len(at["faces"])):
        strict.append("global open face geometry/partition differs")
    if not bijection(cmap, len(et["local_holes"]), len(at["local_holes"])):
        strict.append("selected interior component geometry/partition differs")
    if not bijection(gmap, et["groups"], at["groups"]):
        strict.append("open complement/global hole geometry/partition differs")
    # Compare complete relative edge interiors, not a user query/sample list.
    edge_observations = []
    def side_labels(b, t, a, z):
        p = ((a[0] + z[0]) / 2, (a[1] + z[1]) / 2)
        for u, v, lm, rm, ls, rs in b["edges"]:
            if geo.on(a, b["vertices"][u], b["vertices"][v]) and geo.on(z, b["vertices"][u], b["vertices"][v]):
                return lm, rm, ls, rs
        f = t["root_face"][t["atlas"].locate(p)]
        m, s, *_ = t["faces"][f]
        return m, m, s, s
    for u, v in es:
        a, z = vs[u], vs[v]
        ex, ac = side_labels(eb, et, a, z), side_labels(ab, at, a, z)
        if ex[2:] != ac[2:]:
            strict.append("selected active boundary/sector differs")
        if ex[:2] != ac[:2]:
            label.append("source membership differs on an edge side")
        edge_observations.append({"endpoints": [geo.homogeneous(a), geo.homogeneous(z)], "expected": ex, "actual": ac})
    registry = lambda b: Counter(tuple(sorted(s)) for s in b["registry"])
    if eb["k"] != ab["k"] or registry(eb) != registry(ab):
        label.append("source channel count or original occurrence provenance differs")
    cm = {key: next(iter(value)) for key, value in cmap.items() if len(value) == 1}
    gm = {key: next(iter(value)) for key, value in gmap.items() if len(value) == 1}
    if not strict:
        if any(et["local_holes"][c] != at["local_holes"][a] for c, a in cm.items()):
            strict.append("component local holes differ after geometric matching")
        if {(cm[c], gm[g]) for c, g in et["incidences"]} != set(at["incidences"]):
            strict.append("boundary incidence differs after geometric matching")
    return {"strict": sorted(set(strict)), "label": sorted(set(label)), "component_map": cm, "group_map": gm,
            "common_cells": cell_observations, "common_edge_sides": edge_observations}


def legacy_observe(mode, expected, actual):
    # A saved legacy evaluator may explicitly expect an error sentinel. This is
    # compatibility with that supplied observation, not a new geometry result.
    if expected.strip() == "ERROR":
        same = actual.strip() == "ERROR"
        return {"exact_success": same, "behavioral_success": same,
                "strict_semantic_failure": False, "complete_semantic_output": same,
                "classification": "expected_legacy_error" if same else "uninterpretable_legacy_error_response",
                "issues": [] if same else ["legacy expected-error sentinel differs"]}
    e, a = geo.Reader(expected), geo.Reader(actual)
    if mode in (0, 7):
        ev, av = e.point(), a.point()
    elif mode == 1:
        ev, av = tuple(e.take() for _ in range(3)), tuple(a.take() for _ in range(3))
        def line(v):
            first = next((x for x in v if x), 1)
            return tuple(F(x, first) for x in v)
        ev, av = line(ev), line(av)
    elif mode == 5:
        en, an = e.count(2), a.count(2)
        ev = (en, sorted(e.point() for _ in range(en)))
        av = (an, sorted(a.point() for _ in range(an)))
    else:
        ev, av = e.take(), a.take()
    e.end(); a.end()
    same = ev == av
    return {"exact_success": expected.strip() == actual.strip(), "behavioral_success": same,
            "strict_semantic_failure": not same, "complete_semantic_output": True,
            "classification": "equivalent" if same else "legacy_value_difference", "issues": [] if same else ["legacy mathematical value differs"]}


def observe(stdin, expected, actual):
    """Interpret one normally completed line; execution status belongs to caller.

    Complete means full typed output plus coherent local geometric representation.
    It does not assert process exit status or changed-source provenance, which
    are separately required by the experiment's strict witness gate.
    """
    if not isinstance(actual, str):
        return {"exact_success": False, "behavioral_success": False,
                "strict_semantic_failure": False, "complete_semantic_output": False,
                "classification": "missing_output" if actual is None else "malformed_output",
                "issues": ["no textual output" if actual is None else "output is not text"]}
    exact = expected.strip() == actual.strip()
    try:
        mode = int(stdin.split()[0])
        if mode < 10:
            return legacy_observe(mode, expected, actual)
        _, _, _, queries, pairs = geo.request(stdin)
        ebs, et = parse_output(expected, mode)
        abs_, at = parse_output(actual, mode)
        ev = validate_report(ebs[-1], et, queries, len(pairs))
        if ev["strict"] or ev["label"]:
            raise RuntimeError("independent expected output is internally inconsistent")
        av = validate_report(abs_[-1], at, queries, len(pairs))
        comp = object_compare(ev, av)
        strict = av["strict"] + comp["strict"]
        labels = av["label"] + comp["label"]
        if mode == 13:
            ec, etop, _ = canonical_boundary(ebs[0]); ac, atop, _ = canonical_boundary(abs_[0])
            initial = object_compare({"boundary": ec, "topology": etop}, {"boundary": ac, "topology": atop})
            strict += ["initial compose object: " + s for s in initial["strict"]]
            labels += ["initial compose object: " + s for s in initial["label"]]
        cm = comp["component_map"]
        expected_pairs = [(cm.get(a, -2), cm.get(b, -2), value) for a, b, value in ev["reported_contains"]]
        if expected_pairs != av["reported_contains"]:
            strict.append("requested enclosure pair/value differs after geometric identity matching")
        classification = "selected_region_difference" if any("selected open" in s or "active boundary/sector" in s for s in strict) else "topology_or_query_difference" if strict else "source_label_difference" if labels else "equivalent"
        return {"exact_success": exact, "behavioral_success": not strict and not labels,
                "strict_semantic_failure": bool(strict), "complete_semantic_output": True,
                "classification": classification, "issues": sorted(set(strict + labels)),
                "normalized_witness": comp}
    except (Invalid, IndexError, KeyError, StopIteration, ZeroDivisionError) as error:
        return {"exact_success": exact, "behavioral_success": False, "strict_semantic_failure": False,
                "complete_semantic_output": False, "classification": "incomplete_output" if isinstance(error, Incomplete) or "incomplete" in str(error) else "inconsistent_representation" if isinstance(error, Representation) else "malformed_output",
                "issues": [str(error)]}
