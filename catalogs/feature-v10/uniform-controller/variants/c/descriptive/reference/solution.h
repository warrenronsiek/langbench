#ifndef CONTROLLER_SOLUTION_H
#define CONTROLLER_SOLUTION_H

#include <stdint.h>
#include <stdlib.h>
#include <string.h>

/* Header-only finite graph, supplied-policy safety, and complete small CNF SAT. */
typedef struct { int count, lengths[16], states[16][16]; } Components;
typedef struct { int safe; uint32_t reached; int path_length, path[16]; } PolicyResult;
typedef struct { int length, literals[20]; } Clause;
typedef struct { int satisfiable, values[20]; } SatResult;

static uint32_t reachable(const uint32_t rows[16], int n, uint32_t initial) {
    uint32_t reached = initial, pending = initial;
    while (pending != 0) {
        int state = 0;
        while ((pending & (UINT32_C(1) << state)) == 0) state++;
        pending &= ~(UINT32_C(1) << state);
        uint32_t added = rows[state] & ~reached;
        reached |= added;
        pending |= added;
    }
    (void)n;
    return reached;
}

typedef struct {
    const uint32_t *rows;
    int n, index[16], low[16], stack[16], stack_length, active[16], counter;
    Components groups;
} ComponentWalk;

static void component_visit(ComponentWalk *walk, int state) {
    walk->index[state] = walk->low[state] = walk->counter++;
    walk->stack[walk->stack_length++] = state;
    walk->active[state] = 1;
    for (int target = 0; target < walk->n; target++) {
        if ((walk->rows[state] & (UINT32_C(1) << target)) == 0) continue;
        if (walk->index[target] < 0) {
            component_visit(walk, target);
            if (walk->low[target] < walk->low[state]) walk->low[state] = walk->low[target];
        } else if (walk->active[target] && walk->index[target] < walk->low[state]) {
            walk->low[state] = walk->index[target];
        }
    }
    if (walk->low[state] == walk->index[state]) {
        int group = walk->groups.count++;
        for (;;) {
            int target = walk->stack[--walk->stack_length];
            walk->active[target] = 0;
            int length = walk->groups.lengths[group]++;
            walk->groups.states[group][length] = target;
            if (target == state) break;
        }
        int length = walk->groups.lengths[group];
        for (int i = 1; i < length; i++) {
            int value = walk->groups.states[group][i], at = i;
            while (at > 0 && walk->groups.states[group][at - 1] > value) {
                walk->groups.states[group][at] = walk->groups.states[group][at - 1];
                at--;
            }
            walk->groups.states[group][at] = value;
        }
    }
}

static Components strong_components(const uint32_t rows[16], int n) {
    ComponentWalk walk = {0};
    walk.rows = rows;
    walk.n = n;
    for (int state = 0; state < n; state++) walk.index[state] = -1;
    for (int state = 0; state < n; state++) if (walk.index[state] < 0) component_visit(&walk, state);
    for (int i = 0; i < walk.groups.count; i++) {
        for (int j = i + 1; j < walk.groups.count; j++) {
            if (walk.groups.states[j][0] < walk.groups.states[i][0]) {
                int length = walk.groups.lengths[i], temporary[16];
                memcpy(temporary, walk.groups.states[i], sizeof temporary);
                walk.groups.lengths[i] = walk.groups.lengths[j];
                memcpy(walk.groups.states[i], walk.groups.states[j], sizeof temporary);
                walk.groups.lengths[j] = length;
                memcpy(walk.groups.states[j], temporary, sizeof temporary);
            }
        }
    }
    return walk.groups;
}

static PolicyResult check_policy(const uint32_t actions[16][2], const int policy[16], int n, uint32_t initial, uint32_t unsafe_states) {
    PolicyResult result = {0};
    result.reached = initial;
    int queue[16], count = 0, parent[16], failure = -1;
    for (int state = 0; state < n; state++) {
        parent[state] = -1;
        if (initial & (UINT32_C(1) << state)) queue[count++] = state;
    }
    for (int at = 0; at < count; at++) {
        int state = queue[at];
        uint32_t successors = actions[state][policy[state]];
        if (failure < 0 && ((unsafe_states & (UINT32_C(1) << state)) || successors == 0)) failure = state;
        for (int target = 0; target < n; target++) {
            uint32_t bit = UINT32_C(1) << target;
            if ((successors & bit) && !(result.reached & bit)) {
                result.reached |= bit;
                parent[target] = state;
                queue[count++] = target;
            }
        }
    }
    while (failure >= 0) {
        result.path[result.path_length++] = failure;
        failure = parent[failure];
    }
    for (int i = 0; i < result.path_length / 2; i++) {
        int value = result.path[i];
        result.path[i] = result.path[result.path_length - 1 - i];
        result.path[result.path_length - 1 - i] = value;
    }
    result.safe = result.path_length == 0;
    return result;
}

static int cnf_search(int n, const Clause clauses[96], int clause_count, int current[20], int answer[20]) {
    int changed = 1;
    while (changed) {
        changed = 0;
        for (int c = 0; c < clause_count; c++) {
            int unresolved[20], unresolved_count = 0, satisfied = 0;
            for (int i = 0; i < clauses[c].length; i++) {
                int literal = clauses[c].literals[i];
                int variable = (literal < 0 ? -literal : literal) - 1;
                int value = current[variable];
                if (value == (literal > 0)) { satisfied = 1; break; }
                if (value < 0) {
                    int duplicate = 0;
                    for (int j = 0; j < unresolved_count; j++) if (unresolved[j] == literal) duplicate = 1;
                    if (!duplicate) unresolved[unresolved_count++] = literal;
                }
            }
            if (satisfied) continue;
            if (unresolved_count == 0) return 0;
            if (unresolved_count == 1) {
                int literal = unresolved[0];
                current[(literal < 0 ? -literal : literal) - 1] = literal > 0;
                changed = 1;
            }
        }
    }
    int variable = 0;
    while (variable < n && current[variable] >= 0) variable++;
    if (variable == n) {
        for (int i = 0; i < n; i++) answer[i] = current[i];
        return 1;
    }
    for (int value = 0; value <= 1; value++) {
        int branch[20];
        memcpy(branch, current, sizeof branch);
        branch[variable] = value;
        if (cnf_search(n, clauses, clause_count, branch, answer)) return 1;
    }
    return 0;
}

static SatResult solve_cnf(int n, const Clause clauses[96], int clause_count, const int assumptions[20], int assumption_count) {
    SatResult result = {0};
    int values[20];
    for (int i = 0; i < 20; i++) values[i] = -1;
    for (int i = 0; i < assumption_count; i++) {
        int literal = assumptions[i];
        int variable = (literal < 0 ? -literal : literal) - 1, value = literal > 0;
        if (values[variable] >= 0 && values[variable] != value) return result;
        values[variable] = value;
    }
    result.satisfiable = cnf_search(n, clauses, clause_count, values, result.values);
    return result;
}

typedef struct {
    int state_count, observation_count;
    int observations[16], priorities[16];
    uint32_t actions[16][2];
} Game;
typedef struct { int memory_count; int action[2][5], update[2][5]; } Controller;
typedef struct { int state, memory; } ProductState;
typedef struct { int found; Controller controller; } SynthesisResult;
typedef struct {
    int kind, path_length;
    ProductState path[32];
    int cycle_length;
    ProductState cycle[32];
} CheckResult;

static ProductState product_state(int q, int k) {
    ProductState result = {q / k, q % k};
    return result;
}

static int product_prefix(const int parent[32], int q, int k, ProductState output[32]) {
    int length = 0;
    while (q >= 0) {
        output[length++] = product_state(q, k);
        q = parent[q];
    }
    for (int i = 0; i < length / 2; i++) {
        ProductState temporary = output[i];
        output[i] = output[length - i - 1];
        output[length - i - 1] = temporary;
    }
    return length;
}

static CheckResult check(const Game *game, uint32_t initial, const Controller *controller) {
    int k = controller->memory_count, n = game->state_count, count = n * k;
    uint32_t rows[32] = {0};
    int disabled[32] = {0}, parent[32], queue[32], queue_length = 0;
    for (int q = 0; q < count; q++) {
        int state = q / k, memory = q % k;
        int action = controller->action[memory][game->observations[state]];
        uint32_t successors = game->actions[state][action];
        disabled[q] = successors == 0;
        for (int target = 0; target < n; target++) if (successors & (UINT32_C(1) << target)) {
            int after = controller->update[memory][game->observations[target]];
            rows[q] |= UINT32_C(1) << (target * k + after);
        }
        parent[q] = -2;
    }
    for (int state = 0; state < n; state++) if (initial & (UINT32_C(1) << state)) {
        queue[queue_length++] = state * k;
        parent[state * k] = -1;
    }
    int illegal = -1;
    for (int at = 0; at < queue_length; at++) {
        int q = queue[at];
        if (illegal < 0 && disabled[q]) illegal = q;
        for (int target = 0; target < count; target++) if ((rows[q] & (UINT32_C(1) << target)) && parent[target] == -2) {
            parent[target] = q;
            queue[queue_length++] = target;
        }
    }
    CheckResult result = {0};
    if (illegal >= 0) {
        result.kind = 0;
        result.path_length = product_prefix(parent, illegal, k, result.path);
        return result;
    }
    for (int priority = 1; priority <= 5; priority += 2) {
        int eligible[32];
        for (int q = 0; q < count; q++) eligible[q] = parent[q] != -2 && game->priorities[q / k] <= priority;
        for (int anchor = 0; anchor < count; anchor++) {
            if (!eligible[anchor] || game->priorities[anchor / k] != priority) continue;
            int distance[32], reverse_queue[32], reverse_length = 1;
            for (int q = 0; q < count; q++) distance[q] = -1;
            distance[anchor] = 0;
            reverse_queue[0] = anchor;
            for (int at = 0; at < reverse_length; at++) {
                int target = reverse_queue[at];
                for (int source = 0; source < count; source++) if (eligible[source] && distance[source] < 0 && (rows[source] & (UINT32_C(1) << target))) {
                    distance[source] = distance[target] + 1;
                    reverse_queue[reverse_length++] = source;
                }
            }
            int target = -1;
            for (int q = 0; q < count; q++) if (eligible[q] && (rows[anchor] & (UINT32_C(1) << q)) && distance[q] >= 0) {
                if (target < 0 || distance[q] < distance[target]) target = q;
            }
            if (target < 0) continue;
            result.kind = 2;
            result.path_length = product_prefix(parent, anchor, k, result.path);
            result.cycle[result.cycle_length++] = product_state(anchor, k);
            while (target != anchor) {
                result.cycle[result.cycle_length++] = product_state(target, k);
                for (int q = 0; q < count; q++) if (eligible[q] && (rows[target] & (UINT32_C(1) << q)) && distance[q] == distance[target] - 1) {
                    target = q;
                    break;
                }
            }
            return result;
        }
    }
    result.kind = 1;
    return result;
}

typedef struct { uint32_t positive, negative; } ControllerConstraint;

static int controller_search(uint32_t full, const ControllerConstraint *clauses, int count, uint32_t assigned, uint32_t values, uint32_t *answer) {
    int changed = 1;
    while (changed) {
        changed = 0;
        for (int c = 0; c < count; c++) {
            uint32_t positive = clauses[c].positive, negative = clauses[c].negative;
            if ((positive & values) | (negative & assigned & ~values)) continue;
            uint32_t unresolved = (positive | negative) & ~assigned;
            if (unresolved == 0) return 0;
            if ((unresolved & (unresolved - 1)) == 0) {
                assigned |= unresolved;
                if (positive & unresolved) values |= unresolved;
                else values &= ~unresolved;
                changed = 1;
            }
        }
    }
    uint32_t pending = full & ~assigned;
    if (pending == 0) { *answer = values; return 1; }
    uint32_t bit = pending & (UINT32_C(0) - pending);
    return controller_search(full, clauses, count, assigned | bit, values & ~bit, answer)
        || controller_search(full, clauses, count, assigned | bit, values | bit, answer);
}

static void use_action(const Game *game, ProductState q, uint32_t *used) {
    *used |= UINT32_C(1) << (q.memory * game->observation_count + game->observations[q.state]);
}

static void use_edge(const Game *game, int k, int width, ProductState source, ProductState target, uint32_t *used) {
    use_action(game, source, used);
    if (k == 2) *used |= UINT32_C(1) << (width + source.memory * game->observation_count + game->observations[target.state]);
}

static SynthesisResult synthesize(const Game *game, uint32_t initial, int memory_bound) {
    SynthesisResult result = {0};
    int o = game->observation_count;
    for (int k = 1; k <= memory_bound; k++) {
        int width = k * o, variables = width * (k == 2 ? 2 : 1), capacity = 32, count = 0;
        ControllerConstraint *clauses = malloc((size_t)capacity * sizeof *clauses);
        if (clauses == NULL) abort();
        uint32_t values;
        while (controller_search((UINT32_C(1) << variables) - 1, clauses, count, 0, 0, &values)) {
            Controller controller = {0};
            controller.memory_count = k;
            for (int m = 0; m < k; m++) for (int b = 0; b < o; b++) {
                controller.action[m][b] = (int)((values >> (m * o + b)) & 1);
                controller.update[m][b] = k == 1 ? 0 : (int)((values >> (width + m * o + b)) & 1);
            }
            CheckResult checked = check(game, initial, &controller);
            if (checked.kind == 1) {
                result.found = 1;
                result.controller = controller;
                free(clauses);
                return result;
            }
            uint32_t used = 0;
            for (int i = 1; i < checked.path_length; i++) use_edge(game, k, width, checked.path[i - 1], checked.path[i], &used);
            if (checked.kind == 0) use_action(game, checked.path[checked.path_length - 1], &used);
            else for (int i = 0; i < checked.cycle_length; i++) use_edge(game, k, width, checked.cycle[i], checked.cycle[(i + 1) % checked.cycle_length], &used);
            if (count == capacity) {
                capacity *= 2;
                ControllerConstraint *grown = realloc(clauses, (size_t)capacity * sizeof *clauses);
                if (grown == NULL) { free(clauses); abort(); }
                clauses = grown;
            }
            clauses[count].positive = used & ~values;
            clauses[count++].negative = used & values;
        }
        free(clauses);
    }
    return result;
}



typedef struct { uint32_t request, grant; } FairnessAssumption;
typedef struct {
    int kind, path_length;
    ProductState path[32];
    int walk_length;
    ProductState walk[1024];
} FairCheck;

static FairCheck check_fair(const Game *game, uint32_t initial, const FairnessAssumption assumptions[2], int fairness_count, const Controller *controller) {
    int k = controller->memory_count, n = game->state_count, f = fairness_count, count = n * k;
    int adjacent[32][16], lengths[32] = {0}, events[32] = {0}, disabled[32] = {0};
    int parent[32], queue[32], queue_length = 0;
    for (int q = 0; q < count; q++) {
        int v = q / k, m = q % k;
        uint32_t successors = game->actions[v][controller->action[m][game->observations[v]]];
        disabled[q] = successors == 0;
        for (int t = 0; t < n; t++) if (successors & (UINT32_C(1) << t)) {
            adjacent[q][lengths[q]++] = t * k + controller->update[m][game->observations[t]];
        }
        for (int i = 0; i < f; i++) {
            if (assumptions[i].request & (UINT32_C(1) << v)) events[q] |= 1 << i;
            if (assumptions[i].grant & (UINT32_C(1) << v)) events[q] |= 1 << (f + i);
        }
        parent[q] = -2;
    }
    for (int v = 0; v < n; v++) if (initial & (UINT32_C(1) << v)) {
        queue[queue_length++] = v * k;
        parent[v * k] = -1;
    }
    int illegal = -1;
    for (int at = 0; at < queue_length; at++) {
        int q = queue[at];
        if (illegal < 0 && disabled[q]) illegal = q;
        for (int i = 0; i < lengths[q]; i++) {
            int t = adjacent[q][i];
            if (parent[t] == -2) { parent[t] = q; queue[queue_length++] = t; }
        }
    }
    FairCheck result = {0};
    if (illegal >= 0) {
        result.kind = 0;
        result.path_length = product_prefix(parent, illegal, k, result.path);
        return result;
    }
    int masks = 1 << (2 * f), requests = (1 << f) - 1;
    for (int p = 1; p <= 5; p += 2) {
        for (int anchor = 0; anchor < count; anchor++) {
            if (parent[anchor] == -2 || game->priorities[anchor / k] != p) continue;
            int start = anchor * masks + events[anchor];
            int previous[512], pending[512], pending_length = 1;
            for (int i = 0; i < count * masks; i++) previous[i] = -2;
            previous[start] = -1;
            pending[0] = start;
            for (int at = 0; at < pending_length; at++) {
                int node = pending[at], q = node / masks, seen = node % masks;
                for (int i = 0; i < lengths[q]; i++) {
                    int target = adjacent[q][i];
                    if (game->priorities[target / k] > p) continue;
                    int after = seen | events[target];
                    if (target == anchor && ((after & requests) & ~(after >> f)) == 0) {
                        result.kind = 2;
                        result.path_length = product_prefix(parent, anchor, k, result.path);
                        result.walk[result.walk_length++] = product_state(anchor, k);
                        for (int code = node; code >= 0; code = previous[code]) {
                            result.walk[result.walk_length++] = product_state(code / masks, k);
                        }
                        for (int j = 0; j < result.walk_length / 2; j++) {
                            ProductState temporary = result.walk[j];
                            result.walk[j] = result.walk[result.walk_length - j - 1];
                            result.walk[result.walk_length - j - 1] = temporary;
                        }
                        return result;
                    }
                    int next = target * masks + after;
                    if (previous[next] == -2) { previous[next] = node; pending[pending_length++] = next; }
                }
            }
        }
    }
    result.kind = 1;
    return result;
}

static SynthesisResult synthesize_fair(const Game *game, uint32_t initial, const FairnessAssumption assumptions[2], int fairness_count, int memory_bound) {
    SynthesisResult result = {0};
    int o = game->observation_count;
    for (int k = 1; k <= memory_bound; k++) {
        int width = k * o, variables = width * (k == 2 ? 2 : 1), capacity = 32, count = 0;
        ControllerConstraint *clauses = malloc((size_t)capacity * sizeof *clauses);
        if (clauses == NULL) abort();
        uint32_t values;
        while (controller_search((UINT32_C(1) << variables) - 1, clauses, count, 0, 0, &values)) {
            Controller controller = {0};
            controller.memory_count = k;
            for (int m = 0; m < k; m++) for (int b = 0; b < o; b++) {
                controller.action[m][b] = (int)((values >> (m * o + b)) & 1);
                controller.update[m][b] = k == 1 ? 0 : (int)((values >> (width + m * o + b)) & 1);
            }
            FairCheck checked = check_fair(game, initial, assumptions, fairness_count, &controller);
            if (checked.kind == 1) {
                result.found = 1;
                result.controller = controller;
                free(clauses);
                return result;
            }
            uint32_t used = 0;
            for (int i = 1; i < checked.path_length; i++) use_edge(game, k, width, checked.path[i - 1], checked.path[i], &used);
            if (checked.kind == 0) use_action(game, checked.path[checked.path_length - 1], &used);
            else for (int i = 1; i < checked.walk_length; i++) use_edge(game, k, width, checked.walk[i - 1], checked.walk[i], &used);
            if (count == capacity) {
                capacity *= 2;
                ControllerConstraint *grown = realloc(clauses, (size_t)capacity * sizeof *clauses);
                if (grown == NULL) { free(clauses); abort(); }
                clauses = grown;
            }
            clauses[count].positive = used & ~values;
            clauses[count++].negative = used & values;
        }
        free(clauses);
    }
    return result;
}

#endif
