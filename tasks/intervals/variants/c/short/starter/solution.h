#include <stdlib.h>
#include <string.h>
typedef struct { int v17, v18; } Interval;
static int compare(const void *v42, const void *v43) {
    const Interval *v44 = v42, *v45 = v43;
    return v44->v17 - v45->v17;
}
long long solve(char *v46) {
    int v0[130], length = 0;
    for (char *token = strtok(v46, " "); token; token = strtok(NULL, " ")) v0[length++] = atoi(token);
    int v21 = v0[0], v39 = v21;
    Interval v13[1000], v14[1000];
    for (int v22 = 0; v22 < v21; v22++) v13[v22] = (Interval){v0[1 + v22 * 2], v0[2 + v22 * 2]};
    qsort(v13, v39, sizeof(Interval), compare);
    int v19 = 0, v20 = -101;
    for (int v22 = 0; v22 < v39; v22++) {
        int v17 = v13[v22].v17, v18 = v13[v22].v18;
        int v41 = v17 > v20 ? v17 : v20;
        if (v18 > v41) v19 += v18 - v41;
        if (v18 > v20) v20 = v18;
    }
    return v19;
}
