#include <stdlib.h>
#include <string.h>
long long solve(char *line) {
    char *tokens[310]; int length = 0;
    for (char *token = strtok(line, " "); token; token = strtok(NULL, " ")) tokens[length++] = token;
    char *action = tokens[0], *resource = tokens[1];
    int allowed = 0, count = atoi(tokens[2]);
    for (int offset = 3; offset < 3 + count * 3; offset += 3) {
        char *effect = tokens[offset], *rule_action = tokens[offset + 1], *scope = tokens[offset + 2];
        int scope_matches = !strcmp(scope, "*") || !strcmp(scope, resource);
        if ((!strcmp(rule_action, "*") || !strcmp(rule_action, action)) && scope_matches) {
            if (!strcmp(effect, "deny")) return 0;
            allowed = 1;
        }
    }
    return allowed;
}
