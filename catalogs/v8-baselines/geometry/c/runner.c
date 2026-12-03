#include "solution.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

static Point point(const int64_t *v, size_t i) { return (Point){v[i], v[i + 1], v[i + 2]}; }
static void packed(Point p) { printf("%" PRId64 " %" PRId64 " %" PRId64, p.x, p.y, p.w); }
static void run(int64_t mode, const int64_t *v) {
    switch (mode) {
        case 0: packed(geo_normalize_point(v[0], v[1], v[2])); break;
        case 1: {
            Line l = geo_support_line(v[0], v[1], v[2], v[3]);
            printf("%" PRId64 " %" PRId64 " %" PRId64, l.a, l.b, l.c); break;
        }
        case 2: printf("%" PRId64, geo_compare_points(point(v, 0), point(v, 3))); break;
        case 3: printf("%" PRId64, geo_orientation(point(v, 0), point(v, 3), point(v, 6))); break;
        case 4: printf("%" PRId64, geo_line_side((Line){v[0], v[1], v[2]}, point(v, 3))); break;
        case 5: {
            Intersection found = geo_segment_intersection((Point){v[0], v[1], 1}, (Point){v[2], v[3], 1},
                (Point){v[4], v[5], 1}, (Point){v[6], v[7], 1});
            printf("%zu", found.count);
            for (size_t i = 0; i < found.count; ++i) { putchar(' '); packed(found.points[i]); }
            break;
        }
        case 6: printf("%" PRId64, geo_compare_directions(v[0], v[1], v[2], v[3])); break;
        case 7: packed(geo_midpoint(point(v, 0), point(v, 3))); break;
        case 8: {
            size_t n = (size_t)v[0];
            Point ring[24];
            for (size_t i = 0; i < n; ++i) ring[i] = (Point){v[1 + 2 * i], v[2 + 2 * i], 1};
            printf("%" PRId64, geo_locate_in_ring(ring, n, point(v, 1 + 2 * n))); break;
        }
        case 9: printf("%" PRId64, geo_gcd(v[0], v[1])); break;
        default: abort();
    }
    putchar('\n');
}
int main(void) {
    char line[4096];
    while (fgets(line, sizeof(line), stdin)) {
        int64_t values[64];
        size_t count = 0;
        char *cursor = line, *end;
        while (1) {
            int64_t value = strtoll(cursor, &end, 10);
            if (end == cursor) break;
            values[count++] = value; cursor = end;
        }
        if (count) run(values[0], values + 1);
    }
    return 0;
}
