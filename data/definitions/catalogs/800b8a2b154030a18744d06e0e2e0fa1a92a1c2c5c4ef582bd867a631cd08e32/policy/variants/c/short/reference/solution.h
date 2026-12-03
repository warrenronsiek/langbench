#include <stdlib.h>
#include <string.h>
long long solve(char *v46) {
    char *v0[310]; int length = 0;
    for (char *token = strtok(v46, " "); token; token = strtok(NULL, " ")) v0[length++] = token;
    char *v23 = v0[0], *v24 = v0[1];
    int v25 = 0, v21 = atoi(v0[2]);
    for (int v6 = 3; v6 < 3 + v21 * 3; v6 += 3) {
        char *v26 = v0[v6], *v27 = v0[v6 + 1], *v29 = v0[v6 + 2];
        int v30 = !strcmp(v29, "*") || !strcmp(v29, v24);
        size_t v38 = strlen(v29);
        if (v38 >= 2 && !strcmp(v29 + v38 - 2, "/*")) v30 = !strncmp(v24, v29, v38 - 1);
        if ((!strcmp(v27, "*") || !strcmp(v27, v23)) && v30) {
            if (!strcmp(v26, "deny")) return 0;
            v25 = 1;
        }
    }
    return v25;
}
