#ifndef CONTROLLER_SOLUTION_H
#define CONTROLLER_SOLUTION_H

#include <stdint.h>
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

#include <stdio.h>
#include <stdlib.h>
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

static SynthesisResult synthesize(const Game *game, uint32_t initial, int memory_bound) {
    (void)game; (void)initial; (void)memory_bound;
    SynthesisResult result = {0}; return result; /* TODO: implement synthesis */
}
static CheckResult check(const Game *game, uint32_t initial, const Controller *controller) {
    (void)game; (void)initial; (void)controller;
    CheckResult result = {0}; return result; /* TODO: implement checking */
}
#endif
