import sys
from solution import (Point, normalize_point, support_line, compare_points, orientation,
                      Line, line_side, segment_intersection, compare_directions,
                      midpoint, locate_in_ring, gcd)


def run(values):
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


for line in sys.stdin:
    print(run(list(map(int, line.split()))))
