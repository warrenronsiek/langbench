#include "solution.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

static Point point(const int64_t *v, size_t i) { return (Point){v[i], v[i + 1], v[i + 2]}; }
static void packed(Point p) { printf("%" PRId64 " %" PRId64 " %" PRId64, p.x, p.y, p.w); }
static void feature_run(int64_t mode,const int64_t *values);
static void mesh_run(const int64_t *values);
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
        case 14: mesh_run(v); return;
        default: feature_run(mode,v); return;
    }
    putchar('\n');
}
typedef struct { const int64_t *values; size_t position; } Reader;
static void *caller_allocate(size_t count,size_t size){void *p=calloc(count?count:1,size);if(!p)abort();return p;}
static int64_t take(Reader *r){return r->values[r->position++];}
static Layer read_layer(Reader *r){
    Layer layer={0};layer.ring_count=(size_t)take(r);layer.rings=caller_allocate(layer.ring_count,sizeof(Ring));
    for(size_t j=0;j<layer.ring_count;j++){Ring *ring=&layer.rings[j];ring->vertex_count=(size_t)take(r);ring->vertices=caller_allocate(ring->vertex_count,sizeof(Point));for(size_t i=0;i<ring->vertex_count;i++){int64_t x=take(r);int64_t y=take(r);ring->vertices[i]=(Point){x,y,1};}}return layer;
}
static void free_layer(Layer *layer){for(size_t i=0;i<layer->ring_count;i++)free(layer->rings[i].vertices);free(layer->rings);*layer=(Layer){0};}
static Boundary read_boundary(Reader *r){size_t start=r->position;take(r);take(r);take(r);size_t n=(size_t)take(r);r->position+=4*n;n=(size_t)take(r);r->position+=3*n;n=(size_t)take(r);r->position+=6*n;return geo_decode_boundary(r->values+start,r->position-start);}
static int tokens_written=0;
static void token(int64_t value){if(tokens_written)putchar(' ');printf("%" PRId64,value);tokens_written=1;}
static void wire_tokens(const Wire *wire){for(size_t i=0;i<wire->length;i++)token(wire->values[i]);}
static void topology_tokens(const Topology *t){
    token(200);token(1);token((int64_t)t->halfedge_count);for(size_t i=0;i<t->halfedge_count;i++){token((int64_t)t->halfedges[i].next);token((int64_t)t->halfedges[i].left_face);}
    token((int64_t)t->face_count);for(size_t i=0;i<t->face_count;i++){Face f=t->faces[i];token(f.mask);token(f.selected);token(f.component);token(f.complement);token((int64_t)f.walk_count);for(size_t j=0;j<f.walk_count;j++)token((int64_t)f.walk_starts[j]);}
    token((int64_t)t->component_count);for(size_t i=0;i<t->component_count;i++)token((int64_t)t->local_holes[i]);token((int64_t)t->complement_count);token((int64_t)t->walk_count);
    for(size_t i=0;i<t->walk_count;i++){BoundaryWalk w=t->walks[i];token((int64_t)w.component);token((int64_t)w.length);for(size_t j=0;j<w.length;j++)token((int64_t)w.halfedges[j]);}
    token((int64_t)t->incidence_count);for(size_t i=0;i<t->incidence_count;i++){token((int64_t)t->incidences[i].component);token((int64_t)t->incidences[i].complement);}
    token((int64_t)t->location_count);for(size_t i=0;i<t->location_count;i++){Location q=t->locations[i];token(q.classification);token((int64_t)q.face_count);for(size_t j=0;j<q.face_count;j++)token((int64_t)q.faces[j]);token((int64_t)q.component_count);for(size_t j=0;j<q.component_count;j++)token((int64_t)q.components[j]);token((int64_t)q.complement_count);for(size_t j=0;j<q.complement_count;j++)token((int64_t)q.complements[j]);}
    token((int64_t)t->contains_count);for(size_t i=0;i<t->contains_count;i++){ContainsAnswer q=t->contains[i];token((int64_t)q.a);token((int64_t)q.b);token(q.contained);}
}
static void feature_run(int64_t mode,const int64_t *values){
    tokens_written=0;Reader reader={values,0};Boundary boundary={0};Wire prefix={0};
    if(mode==10||mode==13){size_t count=(size_t)take(&reader);Layer layers[3];for(size_t i=0;i<count;i++)layers[i]=read_layer(&reader);size_t n=(size_t)take(&reader);const int64_t *formula=values+reader.position;reader.position+=n;boundary=geo_overlay(layers,count,formula,n);for(size_t i=0;i<count;i++)free_layer(&layers[i]);
        }
    else boundary=read_boundary(&reader);
    if(!boundary.source_count){geo_free_boundary(&boundary);token(-999);return;}
    if(mode==13){prefix=geo_encode_boundary(&boundary);geo_free_boundary(&boundary);boundary=geo_decode_boundary(prefix.values,prefix.length);}
    if(mode==12||mode==13){Layer layer=read_layer(&reader);int64_t op=take(&reader);Boundary combined=geo_compose(&boundary,&layer,op);geo_free_boundary(&boundary);boundary=combined;free_layer(&layer);}
    size_t q_count=(size_t)take(&reader);Point queries[16];for(size_t i=0;i<q_count;i++){int64_t x=take(&reader);int64_t y=take(&reader);int64_t w=take(&reader);queries[i]=(Point){x,y,w};}
    size_t z=(size_t)take(&reader);ContainsQuery contains[16];for(size_t i=0;i<z;i++){size_t a=(size_t)take(&reader);size_t b=(size_t)take(&reader);contains[i]=(ContainsQuery){a,b};}
    Wire encoded=geo_encode_boundary(&boundary);if(mode==13){geo_free_boundary(&boundary);boundary=geo_decode_boundary(encoded.values,encoded.length);}
    Topology topology=geo_analyze(&boundary,queries,q_count,contains,z);wire_tokens(&prefix);wire_tokens(&encoded);topology_tokens(&topology);
    geo_free_topology(&topology);geo_free_boundary(&boundary);geo_free_wire(&encoded);geo_free_wire(&prefix);
}


static void mesh_run(const int64_t *values){
    tokens_written=0;Reader reader={values,0};int64_t kind=take(&reader);Boundary boundary={0};Wire prefix={0};
    if(kind==0||kind==2)boundary=read_boundary(&reader);
    else{
        size_t count=(size_t)take(&reader);Layer layers[3];for(size_t i=0;i<count;i++)layers[i]=read_layer(&reader);
        size_t length=(size_t)take(&reader);const int64_t *formula=values+reader.position;reader.position+=length;
        boundary=geo_overlay(layers,count,formula,length);for(size_t i=0;i<count;i++)free_layer(&layers[i]);
    }
    if(kind==3){prefix=geo_encode_boundary(&boundary);geo_free_boundary(&boundary);boundary=geo_decode_boundary(prefix.values,prefix.length);}
    if(kind==2||kind==3){Layer layer=read_layer(&reader);int64_t op=take(&reader);Boundary combined=geo_compose(&boundary,&layer,op);geo_free_boundary(&boundary);boundary=combined;free_layer(&layer);}
    Wire encoded=geo_encode_boundary(&boundary);geo_free_boundary(&boundary);boundary=geo_decode_boundary(encoded.values,encoded.length);
    Mesh mesh=geo_triangulate(&boundary);wire_tokens(&prefix);wire_tokens(&encoded);token(300);token(1);token((int64_t)mesh.component_count);token((int64_t)mesh.triangle_count);
    for(size_t i=0;i<mesh.triangle_count;i++){Triangle t=mesh.triangles[i];token((int64_t)t.component);token((int64_t)t.a);token((int64_t)t.b);token((int64_t)t.c);}
    geo_free_mesh(&mesh);geo_free_boundary(&boundary);geo_free_wire(&prefix);geo_free_wire(&encoded);
}


int main(void) {
    char *line=malloc(262146);int64_t *values=malloc(20000*sizeof(int64_t));
    if(!line||!values)abort();
    while(fgets(line,262146,stdin)) {
        size_t count=0;char *cursor=line,*end;
        while(1){int64_t value=strtoll(cursor,&end,10);if(end==cursor)break;values[count++]=value;cursor=end;}
        if(count){run(values[0],values+1);if(values[0]>=10)putchar('\n');}
    }
    free(line);free(values);return 0;
}
