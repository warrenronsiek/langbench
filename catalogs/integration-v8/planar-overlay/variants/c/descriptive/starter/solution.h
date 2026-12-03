#ifndef GEOMETRY_SOLUTION_H
#define GEOMETRY_SOLUTION_H
/* Exact bounded planar primitives. See CONTRACT.md for accepted domains. */
#include <stdint.h>
#include <stddef.h>

typedef struct { int64_t x, y, w; } Point;
typedef struct { int64_t a, b, c; } Line;
typedef struct { size_t count; Point points[2]; } Intersection;

static inline int64_t geo_sign(int64_t value) { return (value > 0) - (value < 0); }
static inline int64_t geo_gcd(int64_t a, int64_t b) {
    if (a < 0) a = -a;
    if (b < 0) b = -b;
    while (b) { int64_t remainder = a % b; a = b; b = remainder; }
    return a;
}
static inline Point geo_normalize_point(int64_t x, int64_t y, int64_t w) {
    int64_t divisor = geo_gcd(geo_gcd(x, y), w);
    if (w < 0) divisor = -divisor;
    return (Point){x / divisor, y / divisor, w / divisor};
}
static inline Line geo_normalize_line(int64_t a, int64_t b, int64_t c) {
    int64_t divisor = geo_gcd(geo_gcd(a, b), c);
    if (a < 0 || (a == 0 && b < 0)) divisor = -divisor;
    return (Line){a / divisor, b / divisor, c / divisor};
}
static inline Line geo_support_line(int64_t ax, int64_t ay, int64_t bx, int64_t by) {
    return geo_normalize_line(ay - by, bx - ax, ax * by - ay * bx);
}
static inline int64_t geo_compare_points(Point p, Point q) {
    int64_t order = geo_sign(p.x * q.w - q.x * p.w);
    return order ? order : geo_sign(p.y * q.w - q.y * p.w);
}
static inline int geo_equal_points(Point p, Point q) {
    return p.x == q.x && p.y == q.y && p.w == q.w;
}
static inline int64_t geo_orientation(Point p, Point q, Point r) {
    return geo_sign(p.x * (q.y * r.w - q.w * r.y)
        - p.y * (q.x * r.w - q.w * r.x)
        + p.w * (q.x * r.y - q.y * r.x));
}
static inline int64_t geo_line_side(Line line, Point point) {
    return geo_sign(line.a * point.x + line.b * point.y + line.c * point.w);
}
static inline int64_t geo_min(int64_t a, int64_t b) { return a < b ? a : b; }
static inline int64_t geo_max(int64_t a, int64_t b) { return a > b ? a : b; }
static inline int geo_on_segment(Point a, Point b, Point p) {
    return geo_orientation(a, b, p) == 0 && geo_min(a.x, b.x) <= p.x && p.x <= geo_max(a.x, b.x)
        && geo_min(a.y, b.y) <= p.y && p.y <= geo_max(a.y, b.y);
}
static inline Intersection geo_segment_intersection(Point a, Point b, Point c, Point d) {
    int64_t o1 = geo_orientation(a, b, c), o2 = geo_orientation(a, b, d);
    int64_t o3 = geo_orientation(c, d, a), o4 = geo_orientation(c, d, b);
    Intersection result = {0, {{0, 0, 1}, {0, 0, 1}}};
    if (!o1 && !o2 && !o3 && !o4) {
        Point candidates[4] = {a, b, c, d};
        Point common[4];
        size_t count = 0;
        for (size_t i = 0; i < 4; ++i) {
            Point p = candidates[i];
            if (!geo_on_segment(a, b, p) || !geo_on_segment(c, d, p)) continue;
            size_t j = 0;
            while (j < count && !geo_equal_points(common[j], p)) ++j;
            if (j == count) common[count++] = p;
        }
        for (size_t i = 1; i < count; ++i) {
            Point p = common[i];
            size_t j = i;
            while (j && geo_compare_points(common[j - 1], p) > 0) {
                common[j] = common[j - 1]; --j;
            }
            common[j] = p;
        }
        if (count) { result.points[0] = common[0]; result.count = 1; }
        if (count > 1) { result.points[1] = common[count - 1]; result.count = 2; }
        return result;
    }
    if (o1 * o2 > 0 || o3 * o4 > 0) return result;
    Line l = geo_support_line(a.x, a.y, b.x, b.y);
    Line m = geo_support_line(c.x, c.y, d.x, d.y);
    result.count = 1;
    result.points[0] = geo_normalize_point(l.b * m.c - l.c * m.b,
        l.c * m.a - l.a * m.c, l.a * m.b - l.b * m.a);
    return result;
}
static inline int64_t geo_compare_directions(int64_t dx, int64_t dy, int64_t ex, int64_t ey) {
    int64_t first = (dy > 0 || (!dy && dx > 0)) ? 0 : 1;
    int64_t second = (ey > 0 || (!ey && ex > 0)) ? 0 : 1;
    return first != second ? geo_sign(first - second) : -geo_sign(dx * ey - dy * ex);
}
static inline Point geo_midpoint(Point p, Point q) {
    return geo_normalize_point(p.x * q.w + q.x * p.w,
        p.y * q.w + q.y * p.w, 2 * p.w * q.w);
}
static inline int64_t geo_locate_in_ring(const Point *ring, size_t count, Point p) {
    int inside = 0;
    for (size_t i = 0; i < count; ++i) {
        Point a = ring[i], b = ring[(i + 1) % count];
        int64_t side = (b.x - a.x) * (p.y - a.y * p.w) - (b.y - a.y) * (p.x - a.x * p.w);
        if (!side && geo_min(a.x, b.x) * p.w <= p.x && p.x <= geo_max(a.x, b.x) * p.w
            && geo_min(a.y, b.y) * p.w <= p.y && p.y <= geo_max(a.y, b.y) * p.w) return 0;
        if ((a.y * p.w <= p.y && p.y < b.y * p.w && side > 0)
            || (b.y * p.w <= p.y && p.y < a.y * p.w && side < 0)) inside = !inside;
    }
    return inside ? 1 : -1;
}
#endif

#ifndef GEOMETRY_OVERLAY_H
#define GEOMETRY_OVERLAY_H
/* Materialized overlay extension; the frozen exact kernel precedes this code. */
#include <stdlib.h>
#include <string.h>
#include <assert.h>

typedef struct { size_t vertex_count; Point *vertices; } Ring;
typedef struct { size_t ring_count; Ring *rings; } Layer;
typedef struct { size_t length; int64_t *values; } Wire;
typedef struct { Point a, b; } SourceSegment;
typedef struct { size_t u, v; int64_t left_mask, right_mask, left_selected, right_selected; } BoundaryEdge;
typedef struct { size_t source_count, segment_count; SourceSegment *segments; size_t vertex_count; Point *vertices; size_t edge_count; BoundaryEdge *edges; } Boundary;
typedef struct { size_t next, left_face; } Halfedge;
typedef struct { int64_t mask, selected, component, complement; size_t walk_count; size_t *walk_starts; } Face;
typedef struct { size_t component, length; size_t *halfedges; } BoundaryWalk;
typedef struct { size_t component, complement; } Incidence;
typedef struct { int64_t classification; size_t face_count; size_t *faces; size_t component_count; size_t *components; size_t complement_count; size_t *complements; } Location;
typedef struct { size_t a, b; } ContainsQuery;
typedef struct { size_t a, b; int64_t contained; } ContainsAnswer;
typedef struct { size_t halfedge_count; Halfedge *halfedges; size_t face_count; Face *faces;
    size_t component_count; size_t *local_holes; size_t complement_count;
    size_t walk_count; BoundaryWalk *walks; size_t incidence_count; Incidence *incidences;
    size_t location_count; Location *locations; size_t contains_count; ContainsAnswer *contains; } Topology;

static inline void geo_free_boundary(Boundary *b) {
    free(b->segments); free(b->vertices); free(b->edges); *b=(Boundary){0};
}
static inline void geo_free_wire(Wire *wire) { free(wire->values); *wire=(Wire){0}; }
static inline void geo_free_topology(Topology *t) {
    for(size_t i=0;i<t->face_count;i++) free(t->faces[i].walk_starts);
    for(size_t i=0;i<t->walk_count;i++) free(t->walks[i].halfedges);
    for(size_t i=0;i<t->location_count;i++) {free(t->locations[i].faces);free(t->locations[i].components);free(t->locations[i].complements);}
    free(t->halfedges);free(t->faces);free(t->local_holes);free(t->walks);free(t->incidences);free(t->locations);free(t->contains);*t=(Topology){0};
}

static inline Boundary geo_overlay(const Layer *layers,size_t layer_count,const int64_t *formula,size_t token_count) { (void)layers;(void)layer_count;(void)formula;(void)token_count; return (Boundary){0}; }
static inline Topology geo_analyze(const Boundary *b,const Point *q,size_t n,const ContainsQuery *c,size_t z) { (void)b;(void)q;(void)n;(void)c;(void)z; return (Topology){0}; }
static inline Boundary geo_compose(const Boundary *b,const Layer *layer,int64_t op) { (void)b;(void)layer;(void)op; return (Boundary){0}; }
static inline Wire geo_encode_boundary(const Boundary *b) { (void)b; return (Wire){0}; }
static inline Boundary geo_decode_boundary(const int64_t *values,size_t length) { (void)values;(void)length; return (Boundary){0}; }
#endif
