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

/* Every capacity follows directly from the public 24-source-segment envelope. */
enum { GX_VERTICES=324, GX_EDGES=1128, GX_HALFS=2256, GX_FACES=1129, GX_DEGREE=48 };
typedef struct { Point p; int64_t dx, dy; } GxProbe;
typedef struct { const Boundary *boundary; size_t degree[GX_VERTICES], outgoing[GX_VERTICES][GX_DEGREE];
    size_t origin[GX_HALFS],target[GX_HALFS],position[GX_HALFS],next[GX_HALFS],face[GX_HALFS];
    size_t walk_count,walk_start[GX_EDGES],walk_offset[GX_EDGES],walk_length[GX_EDGES],walk_halves[GX_HALFS],walk_face[GX_EDGES];
    GxProbe probes[GX_EDGES]; int64_t *signatures; size_t face_count,face_probe[GX_FACES]; } GxGraph;

static inline void *gx_allocate(size_t count,size_t size) { void *p=calloc(count?count:1,size);if(!p)abort();return p; }
static inline void gx_direction(Point a,Point b,int64_t *dx,int64_t *dy) {*dx=b.x*a.w-a.x*b.w;*dy=b.y*a.w-a.y*b.w;}
static inline int64_t gx_probe_orientation(Point a,Point b,GxProbe probe) {
    int64_t constant=geo_orientation(a,b,probe.p);if(constant)return constant;
    int64_t ex,ey;gx_direction(a,b,&ex,&ey);return geo_sign(ex*probe.dy-ey*probe.dx);
}
static inline int64_t gx_probe_y(Point a,GxProbe probe) {int64_t constant=geo_sign(a.y*probe.p.w-probe.p.y*a.w);return constant?constant:-geo_sign(probe.dy);}
static inline void gx_winding_step(Point a,Point b,GxProbe probe,int64_t *count) {
    int64_t ay=gx_probe_y(a,probe),by=gx_probe_y(b,probe);
    if(ay<=0&&by>0&&gx_probe_orientation(a,b,probe)>0)++*count;
    else if(by<=0&&ay>0&&gx_probe_orientation(a,b,probe)<0)--*count;
}
static inline int64_t gx_layer_contains(const Layer *layer,GxProbe probe) {
    int64_t parity=0;
    for(size_t r=0;r<layer->ring_count;r++){Ring ring=layer->rings[r];int64_t winding=0;for(size_t i=0;i<ring.vertex_count;i++)gx_winding_step(ring.vertices[i],ring.vertices[(i+1)%ring.vertex_count],probe,&winding);parity^=(winding!=0);}
    return parity;
}
static inline int64_t gx_boolean(int64_t a,int64_t b,int64_t op) {
    switch(op){case 3:return a||b;case 4:return a&&b;case 5:return a&&!b;case 6:return (!!a)!=(!!b);default:abort();}
}
static inline int64_t gx_formula(const int64_t *formula,size_t count,int64_t mask) {
    int64_t stack[15];size_t length=0;
    for(size_t i=0;i<count;i++){int64_t token=formula[i];if(token<3)stack[length++]=!!(mask&(INT64_C(1)<<token));else{int64_t b=stack[--length],a=stack[--length];stack[length++]=gx_boolean(a,b,token);}}
    return stack[0];
}
static inline int gx_point_compare(const void *a,const void *b) {return (int)geo_compare_points(*(const Point*)a,*(const Point*)b);}
static inline void gx_add_point(Point *points,size_t *count,Point p) {
    for(size_t i=0;i<*count;i++)if(geo_equal_points(points[i],p))return;
    assert(*count<GX_VERTICES);points[(*count)++]=p;
}
static inline Boundary gx_geometry(const SourceSegment *segments,size_t count,size_t source_count) {
    Boundary b={0};b.source_count=source_count;b.segment_count=count;b.segments=gx_allocate(count,sizeof(SourceSegment));memcpy(b.segments,segments,count*sizeof(SourceSegment));
    b.vertices=gx_allocate(GX_VERTICES,sizeof(Point));b.edges=gx_allocate(GX_EDGES,sizeof(BoundaryEdge));
    for(size_t i=0;i<count;i++){gx_add_point(b.vertices,&b.vertex_count,segments[i].a);gx_add_point(b.vertices,&b.vertex_count,segments[i].b);
        for(size_t j=0;j<i;j++){Intersection result=geo_segment_intersection(segments[i].a,segments[i].b,segments[j].a,segments[j].b);for(size_t k=0;k<result.count;k++)gx_add_point(b.vertices,&b.vertex_count,result.points[k]);}}
    qsort(b.vertices,b.vertex_count,sizeof(Point),gx_point_compare);
    unsigned char *pieces=gx_allocate(GX_VERTICES*GX_VERTICES,1);
    for(size_t i=0;i<count;i++){
        Point a=segments[i].a,c=segments[i].b;if(geo_compare_points(a,c)>0){Point tmp=a;a=c;c=tmp;}
        Line line=geo_support_line(a.x,a.y,c.x,c.y);size_t cuts[GX_VERTICES],n=0;
        for(size_t v=0;v<b.vertex_count;v++){Point p=b.vertices[v];if(!geo_line_side(line,p)&&geo_compare_points(a,p)<=0&&geo_compare_points(p,c)<=0)cuts[n++]=v;}
        for(size_t j=1;j<n;j++)pieces[cuts[j-1]*GX_VERTICES+cuts[j]]=1;
    }
    for(size_t u=0;u<b.vertex_count;u++)for(size_t v=u+1;v<b.vertex_count;v++)if(pieces[u*GX_VERTICES+v]){assert(b.edge_count<GX_EDGES);b.edges[b.edge_count++]=(BoundaryEdge){u,v,0,0,0,0};}
    free(pieces);return b;
}
static inline int64_t gx_walk_winding(const GxGraph *g,size_t walk,GxProbe probe) {
    int64_t count=0;for(size_t i=0;i<g->walk_length[walk];i++){size_t h=g->walk_halves[g->walk_offset[walk]+i];gx_winding_step(g->boundary->vertices[g->origin[h]],g->boundary->vertices[g->target[h]],probe,&count);}return count;
}
static inline GxGraph *gx_embedding(const Boundary *b) {
    GxGraph *g=gx_allocate(1,sizeof(GxGraph));g->boundary=b;size_t half_count=2*b->edge_count;
    for(size_t e=0;e<b->edge_count;e++){BoundaryEdge edge=b->edges[e];g->origin[2*e]=edge.u;g->target[2*e]=edge.v;g->origin[2*e+1]=edge.v;g->target[2*e+1]=edge.u;
        assert(g->degree[edge.u]<GX_DEGREE&&g->degree[edge.v]<GX_DEGREE);g->outgoing[edge.u][g->degree[edge.u]++]=2*e;g->outgoing[edge.v][g->degree[edge.v]++]=2*e+1;}
    for(size_t v=0;v<b->vertex_count;v++){
        for(size_t i=1;i<g->degree[v];i++){size_t h=g->outgoing[v][i],j=i;int64_t dx,dy;gx_direction(b->vertices[g->origin[h]],b->vertices[g->target[h]],&dx,&dy);
            while(j){size_t other=g->outgoing[v][j-1];int64_t ex,ey;gx_direction(b->vertices[g->origin[other]],b->vertices[g->target[other]],&ex,&ey);if(geo_compare_directions(dx,dy,ex,ey)>=0)break;g->outgoing[v][j]=other;--j;}g->outgoing[v][j]=h;}
        for(size_t i=0;i<g->degree[v];i++)g->position[g->outgoing[v][i]]=i;
    }
    for(size_t h=0;h<half_count;h++){size_t v=g->target[h];g->next[h]=g->outgoing[v][(g->position[h^1]+g->degree[v]-1)%g->degree[v]];}
    unsigned char seen[GX_HALFS]={0};size_t stored=0;
    for(size_t start=0;start<half_count;start++)if(!seen[start]){
        size_t w=g->walk_count++;assert(w<GX_EDGES);g->walk_start[w]=start;g->walk_offset[w]=stored;size_t h=start;
        while(!seen[h]){seen[h]=1;g->walk_halves[stored++]=h;g->walk_length[w]++;h=g->next[h];}
        Point a=b->vertices[g->origin[start]],c=b->vertices[g->target[start]];int64_t dx,dy;gx_direction(a,c,&dx,&dy);g->probes[w]=(GxProbe){geo_midpoint(a,c),-dy,dx};
    }
    g->signatures=gx_allocate(g->walk_count*g->walk_count,sizeof(int64_t));
    for(size_t w=0;w<g->walk_count;w++)for(size_t other=0;other<g->walk_count;other++)g->signatures[w*g->walk_count+other]=gx_walk_winding(g,other,g->probes[w]);
    size_t group_sample[GX_EDGES],walk_group[GX_EDGES],group_count=0,zero_group=GX_EDGES;
    for(size_t w=0;w<g->walk_count;w++){
        size_t group=0;while(group<group_count&&memcmp(g->signatures+w*g->walk_count,g->signatures+group_sample[group]*g->walk_count,g->walk_count*sizeof(int64_t)))++group;
        if(group==group_count){group_sample[group_count++]=w;int zero=1;for(size_t i=0;i<g->walk_count;i++)if(g->signatures[w*g->walk_count+i])zero=0;if(zero)zero_group=group;}
        walk_group[w]=group;
    }
    if(!group_count){g->face_count=1;return g;}
    assert(zero_group<group_count);size_t group_face[GX_EDGES],next_face=1;group_face[zero_group]=0;
    for(size_t group=0;group<group_count;group++)if(group!=zero_group)group_face[group]=next_face++;
    g->face_count=group_count;for(size_t group=0;group<group_count;group++)g->face_probe[group_face[group]]=group_sample[group];
    for(size_t w=0;w<g->walk_count;w++){g->walk_face[w]=group_face[walk_group[w]];for(size_t i=0;i<g->walk_length[w];i++)g->face[g->walk_halves[g->walk_offset[w]+i]]=g->walk_face[w];}
    return g;
}
static inline void gx_free_embedding(GxGraph *g) {free(g->signatures);free(g);}
static inline size_t gx_off_graph_face(const GxGraph *g,Point p) {
    int64_t signature[GX_EDGES];GxProbe probe={p,0,0};for(size_t w=0;w<g->walk_count;w++)signature[w]=gx_walk_winding(g,w,probe);
    for(size_t f=0;f<g->face_count;f++)if(!memcmp(signature,g->signatures+g->face_probe[f]*g->walk_count,g->walk_count*sizeof(int64_t)))return f;
    abort();
}

typedef enum { GX_OVERLAY, GX_COMPOSE } GxLabelKind;
typedef struct { GxLabelKind kind; const Layer *layers; size_t layer_count; const int64_t *formula; size_t token_count;
    const Boundary *previous; const Layer *new_layer; int64_t op; } GxLabels;
static inline void gx_label(GxProbe probe,const GxLabels *labels,int64_t *mask,int64_t *selected) {
    if(labels->kind==GX_OVERLAY){*mask=0;for(size_t i=0;i<labels->layer_count;i++)*mask|=gx_layer_contains(&labels->layers[i],probe)<<i;*selected=gx_formula(labels->formula,labels->token_count,*mask);}
    else {int64_t winding=0;const Boundary *old=labels->previous;for(size_t e=0;e<old->edge_count;e++){BoundaryEdge edge=old->edges[e];if(edge.left_selected!=edge.right_selected){Point a=old->vertices[edge.u],b=old->vertices[edge.v];if(!edge.left_selected){Point tmp=a;a=b;b=tmp;}gx_winding_step(a,b,probe,&winding);}}
        int64_t a=winding!=0,b=gx_layer_contains(labels->new_layer,probe);*mask=a+2*b;*selected=gx_boolean(a,b,labels->op);}
}
static inline Boundary gx_materialize(const SourceSegment *segments,size_t count,size_t source_count,const GxLabels *labels) {
    Boundary b=gx_geometry(segments,count,source_count);GxGraph *g=gx_embedding(&b);int64_t masks[GX_FACES]={0},selected[GX_FACES]={0};
    for(size_t f=1;f<g->face_count;f++)gx_label(g->probes[g->face_probe[f]],labels,&masks[f],&selected[f]);
    for(size_t e=0;e<b.edge_count;e++){BoundaryEdge *edge=&b.edges[e];edge->left_mask=masks[g->face[2*e]];edge->right_mask=masks[g->face[2*e+1]];edge->left_selected=selected[g->face[2*e]];edge->right_selected=selected[g->face[2*e+1]];}
    gx_free_embedding(g);return b;
}
static inline void gx_append_layer(SourceSegment *segments,size_t *count,const Layer *layer) {
    for(size_t r=0;r<layer->ring_count;r++){Ring ring=layer->rings[r];for(size_t i=0;i<ring.vertex_count;i++){assert(*count<24);segments[(*count)++]=(SourceSegment){ring.vertices[i],ring.vertices[(i+1)%ring.vertex_count]};}}
}
static inline Boundary geo_overlay(const Layer *layers,size_t layer_count,const int64_t *formula,size_t token_count) {
    SourceSegment segments[24]={0};size_t count=0;for(size_t i=0;i<layer_count;i++)gx_append_layer(segments,&count,&layers[i]);
    GxLabels labels={.kind=GX_OVERLAY,.layers=layers,.layer_count=layer_count,.formula=formula,.token_count=token_count};return gx_materialize(segments,count,layer_count,&labels);
}
static inline Boundary geo_compose(const Boundary *boundary,const Layer *layer,int64_t op) {
    SourceSegment segments[24]={0};size_t count=boundary->segment_count;memcpy(segments,boundary->segments,count*sizeof(SourceSegment));gx_append_layer(segments,&count,layer);
    GxLabels labels={.kind=GX_COMPOSE,.previous=boundary,.new_layer=layer,.op=op};return gx_materialize(segments,count,2,&labels);
}

static inline size_t gx_find(size_t *parent,size_t a) {while(parent[a]!=a){parent[a]=parent[parent[a]];a=parent[a];}return a;}
static inline void gx_join(size_t *parent,size_t a,size_t b) {parent[gx_find(parent,b)]=gx_find(parent,a);}
static inline int gx_incidence_compare(const void *a,const void *b) {
    const Incidence *x=a,*y=b;if(x->component!=y->component)return (x->component>y->component)-(x->component<y->component);
    return (x->complement>y->complement)-(x->complement<y->complement);
}
static inline Topology geo_analyze(const Boundary *b,const Point *queries,size_t query_count,const ContainsQuery *contains_queries,size_t contains_count) {
    GxGraph *g=gx_embedding(b);size_t f_count=g->face_count;Topology t={0};t.halfedge_count=2*b->edge_count;t.face_count=f_count;
    t.halfedges=gx_allocate(t.halfedge_count,sizeof(Halfedge));t.faces=gx_allocate(f_count,sizeof(Face));
    for(size_t f=0;f<f_count;f++){t.faces[f].component=-1;t.faces[f].complement=-1;}
    for(size_t h=0;h<t.halfedge_count;h++){size_t f=g->face[h];BoundaryEdge edge=b->edges[h/2];t.faces[f].mask=(h%2)?edge.right_mask:edge.left_mask;t.faces[f].selected=(h%2)?edge.right_selected:edge.left_selected;t.halfedges[h]=(Halfedge){g->next[h],f};}
    for(size_t w=0;w<g->walk_count;w++)t.faces[g->walk_face[w]].walk_count++;
    size_t filled[GX_FACES]={0};for(size_t f=0;f<f_count;f++)t.faces[f].walk_starts=gx_allocate(t.faces[f].walk_count,sizeof(size_t));
    for(size_t w=0;w<g->walk_count;w++){size_t f=g->walk_face[w];t.faces[f].walk_starts[filled[f]++]=g->walk_start[w];}
    size_t parent[GX_FACES];for(size_t f=0;f<f_count;f++)parent[f]=f;
    for(size_t e=0;e<b->edge_count;e++){size_t a=g->face[2*e],c=g->face[2*e+1];if(t.faces[a].selected==t.faces[c].selected)gx_join(parent,a,c);}
    int64_t selected_root[GX_FACES],free_root[GX_FACES];size_t component_first[GX_FACES];
    for(size_t f=0;f<f_count;f++){selected_root[f]=-1;free_root[f]=-1;}
    for(size_t f=0;f<f_count;f++){size_t root=gx_find(parent,f);if(t.faces[f].selected){if(selected_root[root]<0){component_first[t.component_count]=f;selected_root[root]=(int64_t)t.component_count++;}t.faces[f].component=selected_root[root];}
        else{if(free_root[root]<0)free_root[root]=(int64_t)t.complement_count++;t.faces[f].complement=free_root[root];}}
    t.local_holes=gx_allocate(t.component_count,sizeof(size_t));unsigned char *enclosure=gx_allocate(t.component_count*t.component_count,1);
    for(size_t c=0;c<t.component_count;c++){
        for(size_t f=0;f<f_count;f++)parent[f]=f;
        for(size_t e=0;e<b->edge_count;e++){size_t a=g->face[2*e],d=g->face[2*e+1];if(t.faces[a].component!=(int64_t)c&&t.faces[d].component!=(int64_t)c)gx_join(parent,a,d);}
        unsigned char roots[GX_FACES]={0};size_t root_count=0;for(size_t f=0;f<f_count;f++)if(t.faces[f].component!=(int64_t)c){size_t root=gx_find(parent,f);if(!roots[root]){roots[root]=1;root_count++;}}
        t.local_holes[c]=root_count-1;size_t outer=gx_find(parent,0);
        for(size_t d=0;d<t.component_count;d++)enclosure[c*t.component_count+d]=(c!=d&&gx_find(parent,component_first[d])!=outer);
    }
    unsigned char active[GX_HALFS]={0};size_t boundary_next[GX_HALFS]={0};
    t.incidences=gx_allocate(b->edge_count,sizeof(Incidence));
    for(size_t e=0;e<b->edge_count;e++){BoundaryEdge edge=b->edges[e];if(edge.left_selected!=edge.right_selected){size_t h=edge.left_selected?2*e:2*e+1;active[h]=1;
        Incidence pair={(size_t)t.faces[g->face[h]].component,(size_t)t.faces[g->face[h^1]].complement};size_t j=0;while(j<t.incidence_count&&(t.incidences[j].component!=pair.component||t.incidences[j].complement!=pair.complement))j++;
        if(j==t.incidence_count)t.incidences[t.incidence_count++]=pair;}}
    qsort(t.incidences,t.incidence_count,sizeof(Incidence),gx_incidence_compare);
    for(size_t h=0;h<t.halfedge_count;h++)if(active[h]){size_t v=g->target[h],position=g->position[h^1];for(size_t offset=1;offset<=g->degree[v];offset++){size_t candidate=g->outgoing[v][(position+g->degree[v]-offset)%g->degree[v]];if(active[candidate]){boundary_next[h]=candidate;break;}}}
    t.walks=gx_allocate(b->edge_count,sizeof(BoundaryWalk));unsigned char visited[GX_HALFS]={0};
    for(size_t start=0;start<t.halfedge_count;start++)if(active[start]&&!visited[start]){
        BoundaryWalk *walk=&t.walks[t.walk_count++];walk->component=(size_t)t.faces[g->face[start]].component;size_t h=start;
        do{walk->length++;h=boundary_next[h];}while(h!=start);
        walk->halfedges=gx_allocate(walk->length,sizeof(size_t));h=start;for(size_t j=0;j<walk->length;j++){walk->halfedges[j]=h;visited[h]=1;h=boundary_next[h];}
    }
    t.location_count=query_count;t.locations=gx_allocate(query_count,sizeof(Location));
    for(size_t q=0;q<query_count;q++){
        Point p=queries[q];unsigned char incident[GX_FACES]={0};int found=0;
        for(size_t v=0;v<b->vertex_count;v++)if(geo_equal_points(b->vertices[v],p)){for(size_t j=0;j<g->degree[v];j++)incident[g->face[g->outgoing[v][j]]]=1;found=1;break;}
        if(!found)for(size_t e=0;e<b->edge_count;e++){BoundaryEdge edge=b->edges[e];Point a=b->vertices[edge.u],d=b->vertices[edge.v];if(!geo_orientation(a,d,p)&&geo_compare_points(a,p)<=0&&geo_compare_points(p,d)<=0){incident[g->face[2*e]]=1;incident[g->face[2*e+1]]=1;found=1;break;}}
        if(!found)incident[gx_off_graph_face(g,p)]=1;
        unsigned char cs[GX_FACES]={0},gs[GX_FACES]={0};Location *location=&t.locations[q];
        for(size_t f=0;f<f_count;f++)if(incident[f]){location->face_count++;if(t.faces[f].selected)cs[(size_t)t.faces[f].component]=1;else gs[(size_t)t.faces[f].complement]=1;}
        for(size_t c=0;c<t.component_count;c++)location->component_count+=cs[c];
        for(size_t c=0;c<t.complement_count;c++)location->complement_count+=gs[c];
        location->classification=(location->component_count&&location->complement_count)?0:location->component_count?1:-1;
        location->faces=gx_allocate(location->face_count,sizeof(size_t));location->components=gx_allocate(location->component_count,sizeof(size_t));location->complements=gx_allocate(location->complement_count,sizeof(size_t));
        size_t j=0;for(size_t f=0;f<f_count;f++)if(incident[f])location->faces[j++]=f;
        j=0;for(size_t c=0;c<t.component_count;c++)if(cs[c])location->components[j++]=c;
        j=0;for(size_t c=0;c<t.complement_count;c++)if(gs[c])location->complements[j++]=c;
    }
    t.contains_count=contains_count;t.contains=gx_allocate(contains_count,sizeof(ContainsAnswer));
    for(size_t i=0;i<contains_count;i++){ContainsQuery query=contains_queries[i];t.contains[i]=(ContainsAnswer){query.a,query.b,enclosure[query.a*t.component_count+query.b]};}
    free(enclosure);gx_free_embedding(g);return t;
}
static inline Wire geo_encode_boundary(const Boundary *b) {
    Wire wire={6+4*b->segment_count+3*b->vertex_count+6*b->edge_count,NULL};wire.values=gx_allocate(wire.length,sizeof(int64_t));size_t p=0;
    wire.values[p++]=100;wire.values[p++]=1;wire.values[p++]=(int64_t)b->source_count;wire.values[p++]=(int64_t)b->segment_count;
    for(size_t i=0;i<b->segment_count;i++){SourceSegment s=b->segments[i];wire.values[p++]=s.a.x;wire.values[p++]=s.a.y;wire.values[p++]=s.b.x;wire.values[p++]=s.b.y;}
    wire.values[p++]=(int64_t)b->vertex_count;for(size_t i=0;i<b->vertex_count;i++){Point v=b->vertices[i];wire.values[p++]=v.x;wire.values[p++]=v.y;wire.values[p++]=v.w;}
    wire.values[p++]=(int64_t)b->edge_count;for(size_t i=0;i<b->edge_count;i++){BoundaryEdge e=b->edges[i];wire.values[p++]=(int64_t)e.u;wire.values[p++]=(int64_t)e.v;wire.values[p++]=e.left_mask;wire.values[p++]=e.right_mask;wire.values[p++]=e.left_selected;wire.values[p++]=e.right_selected;}
    assert(p==wire.length);return wire;
}
static inline Boundary geo_decode_boundary(const int64_t *values,size_t length) {
    Boundary b={0};size_t p=2;b.source_count=(size_t)values[p++];b.segment_count=(size_t)values[p++];b.segments=gx_allocate(b.segment_count,sizeof(SourceSegment));
    for(size_t i=0;i<b.segment_count;i++){b.segments[i]=(SourceSegment){{values[p],values[p+1],1},{values[p+2],values[p+3],1}};p+=4;}
    b.vertex_count=(size_t)values[p++];b.vertices=gx_allocate(b.vertex_count,sizeof(Point));for(size_t i=0;i<b.vertex_count;i++){b.vertices[i]=(Point){values[p],values[p+1],values[p+2]};p+=3;}
    b.edge_count=(size_t)values[p++];b.edges=gx_allocate(b.edge_count,sizeof(BoundaryEdge));for(size_t i=0;i<b.edge_count;i++){b.edges[i]=(BoundaryEdge){(size_t)values[p],(size_t)values[p+1],values[p+2],values[p+3],values[p+4],values[p+5]};p+=6;}
    assert(p==length);return b;
}

/* Exact constrained mesh addition. The complete preceding baseline is retained. */
typedef struct { size_t component, a, b, c; } Triangle;
typedef struct { size_t component_count, triangle_count; Triangle *triangles; } Mesh;
typedef struct { size_t u, v; } GmEdge;

static inline void geo_free_mesh(Mesh *mesh) {
    free(mesh->triangles); *mesh=(Mesh){0};
}
static inline int64_t gm_selected_winding(const Boundary *b,GxProbe probe) {
    int64_t count=0;
    for(size_t i=0;i<b->edge_count;i++){
        BoundaryEdge e=b->edges[i];
        if(e.left_selected==e.right_selected)continue;
        Point a=b->vertices[e.u],c=b->vertices[e.v];
        if(e.left_selected)gx_winding_step(a,c,probe,&count);
        else gx_winding_step(c,a,probe,&count);
    }
    return count;
}
static inline size_t gm_find(size_t *parent,size_t i) {
    while(parent[i]!=i){parent[i]=parent[parent[i]];i=parent[i];}return i;
}
static inline Mesh geo_triangulate(const Boundary *b) {
    size_t n=b->vertex_count,edge_count=0;
    Topology topology=geo_analyze(b,NULL,0,NULL,0);
    Mesh result={topology.component_count,0,NULL};
    GmEdge edges[972];unsigned char active[324]={0};
    unsigned char *adj=gx_allocate(n*n,sizeof(unsigned char));
    size_t *constraint=gx_allocate(n*n,sizeof(size_t));
    for(size_t i=0;i<n*n;i++)constraint[i]=SIZE_MAX;
    for(size_t i=0;i<b->edge_count;i++){
        BoundaryEdge e=b->edges[i];constraint[e.u*n+e.v]=i;constraint[e.v*n+e.u]=i;
        if(e.left_selected||e.right_selected){
            assert(edge_count<972);edges[edge_count++]=(GmEdge){e.u,e.v};
            adj[e.u*n+e.v]=adj[e.v*n+e.u]=1;active[e.u]=active[e.v]=1;
        }
    }
    for(size_t u=0;u<n;u++)if(active[u])for(size_t v=u+1;v<n;v++)if(active[v]&&!adj[u*n+v]){
        Point a=b->vertices[u],c=b->vertices[v];int blocked=0;
        for(size_t w=u+1;w<v;w++)if(!geo_orientation(a,c,b->vertices[w])){blocked=1;break;}
        if(blocked)continue;
        for(size_t j=0;j<edge_count;j++){
            size_t x=edges[j].u,y=edges[j].v;
            if(x==u||x==v||y==u||y==v)continue;
            Point p=b->vertices[x],q=b->vertices[y];
            if(geo_orientation(a,c,p)*geo_orientation(a,c,q)<0&&geo_orientation(p,q,a)*geo_orientation(p,q,c)<0){blocked=1;break;}
        }
        if(!blocked&&gm_selected_winding(b,(GxProbe){geo_midpoint(a,c),0,0})){
            assert(edge_count<972);edges[edge_count++]=(GmEdge){u,v};adj[u*n+v]=adj[v*n+u]=1;
        }
    }
    size_t degree[324]={0};
    size_t *outgoing=gx_allocate(n*n,sizeof(size_t)),*position=gx_allocate(n*n,sizeof(size_t));
    for(size_t i=0;i<edge_count;i++){
        size_t u=edges[i].u,v=edges[i].v;outgoing[u*n+degree[u]++]=v;outgoing[v*n+degree[v]++]=u;
    }
    for(size_t u=0;u<n;u++){
        for(size_t i=1;i<degree[u];i++){
            size_t v=outgoing[u*n+i],j=i;int64_t dx,dy;gx_direction(b->vertices[u],b->vertices[v],&dx,&dy);
            while(j){size_t w=outgoing[u*n+j-1];int64_t ex,ey;gx_direction(b->vertices[u],b->vertices[w],&ex,&ey);
                if(geo_compare_directions(dx,dy,ex,ey)>=0)break;outgoing[u*n+j]=w;j--;}
            outgoing[u*n+j]=v;
        }
        for(size_t i=0;i<degree[u];i++)position[u*n+outgoing[u*n+i]]=i;
    }
    unsigned char *seen=gx_allocate(n*n,sizeof(unsigned char));
    Triangle faces[648];size_t face_count=0;
    for(size_t u=0;u<n;u++)for(size_t i=0;i<degree[u];i++){
        size_t v=outgoing[u*n+i];if(seen[u*n+v])continue;
        size_t a=u,c=v,count=0,walk[3]={0};
        while(!seen[a*n+c]){
            seen[a*n+c]=1;if(count<3)walk[count]=a;count++;
            size_t next=outgoing[c*n+(position[c*n+a]+degree[c]-1)%degree[c]];a=c;c=next;
        }
        if(count!=3)continue;
        Point p=b->vertices[walk[0]],q=b->vertices[walk[1]],r=b->vertices[walk[2]];
        if(geo_orientation(p,q,r)<=0)continue;
        int64_t dx,dy;gx_direction(p,q,&dx,&dy);
        if(gm_selected_winding(b,(GxProbe){geo_midpoint(p,q),-dy,dx})){
            assert(face_count<648);faces[face_count++]=(Triangle){SIZE_MAX,walk[0],walk[1],walk[2]};
        }
    }
    size_t parent[648],owner[648];for(size_t i=0;i<face_count;i++){parent[i]=i;owner[i]=SIZE_MAX;}
    size_t *incidence=gx_allocate(n*n,sizeof(size_t));for(size_t i=0;i<n*n;i++)incidence[i]=SIZE_MAX;
    for(size_t t=0;t<face_count;t++){
        size_t ids[3]={faces[t].a,faces[t].b,faces[t].c};
        for(size_t i=0;i<3;i++){
            size_t u=ids[i],v=ids[(i+1)%3],key=u*n+v;
            if(incidence[key]!=SIZE_MAX)parent[gm_find(parent,t)]=gm_find(parent,incidence[key]);
            else incidence[u*n+v]=incidence[v*n+u]=t;
            if(constraint[key]!=SIZE_MAX){
                size_t h=2*constraint[key]+(u>v);int64_t component=topology.faces[topology.halfedges[h].left_face].component;
                assert(component>=0);assert(faces[t].component==SIZE_MAX||faces[t].component==(size_t)component);faces[t].component=(size_t)component;
            }
        }
    }
    for(size_t t=0;t<face_count;t++)if(faces[t].component!=SIZE_MAX){
        size_t root=gm_find(parent,t);assert(owner[root]==SIZE_MAX||owner[root]==faces[t].component);owner[root]=faces[t].component;
    }
    result.triangle_count=face_count;
    if(face_count)result.triangles=gx_allocate(face_count,sizeof(Triangle));
    for(size_t t=0;t<face_count;t++){faces[t].component=owner[gm_find(parent,t)];assert(faces[t].component!=SIZE_MAX);result.triangles[t]=faces[t];}
    free(adj);free(constraint);free(outgoing);free(position);free(seen);free(incidence);geo_free_topology(&topology);return result;
}

#endif
