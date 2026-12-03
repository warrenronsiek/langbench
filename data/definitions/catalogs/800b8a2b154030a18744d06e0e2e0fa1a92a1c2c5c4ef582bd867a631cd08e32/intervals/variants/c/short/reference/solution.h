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
    for (int v6 = v21 * 2 + 2; v6 < length; v6 += 2) {
        int v15 = v0[v6], v16 = v0[v6 + 1], v40 = 0;
        for (int v22 = 0; v22 < v39; v22++) {
            int v17 = v13[v22].v17, v18 = v13[v22].v18;
            if (v16 <= v17 || v15 >= v18) v14[v40++] = v13[v22];
            else {
                if (v17 < v15) v14[v40++] = (Interval){v17, v15};
                if (v16 < v18) v14[v40++] = (Interval){v16, v18};
            }
        }
        v39 = v40;
        memcpy(v13, v14, v39 * sizeof(Interval));
    }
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
