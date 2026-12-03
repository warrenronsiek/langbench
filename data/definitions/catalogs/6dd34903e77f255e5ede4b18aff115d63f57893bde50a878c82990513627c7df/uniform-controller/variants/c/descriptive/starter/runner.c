#include <stdio.h>
#include "solution.h"

typedef struct { int values[8192], count, position, valid; } Reader;

static int take(Reader *input, int low, int high) {
    if (input->position >= input->count) { input->valid = 0; return 0; }
    int value = input->values[input->position++];
    if (value < low || value > high) input->valid = 0;
    return value;
}

static int literal(Reader *input, int n) {
    int value = take(input, -n, n);
    if (value == 0) input->valid = 0;
    return value;
}

static int parse(Reader *input, const unsigned char *line, int length) {
    int at = 0;
    while (at < length) {
        if (line[at] == ' ' || line[at] == '\t' || line[at] == '\r') { at++; continue; }
        int start = at, negative = line[at] == '-', value = 0;
        if (negative) at++;
        int digits = at;
        while (at < length && line[at] != ' ' && line[at] != '\t' && line[at] != '\r') {
            if (line[at] < '0' || line[at] > '9' || at - start >= 7) return 0;
            value = value * 10 + line[at++] - '0';
        }
        if (at == digits || value > 65535 || input->count == 8192) return 0;
        input->values[input->count++] = negative ? -value : value;
    }
    return 1;
}

static int append_states(int output[64], int length, uint32_t mask, int n) {
    for (int state = 0; state < n; state++) if (mask & (UINT32_C(1) << state)) output[length++] = state;
    return length;
}

static void run(const unsigned char *line, int length, int overlong) {
    Reader input = {0};
    input.valid = 1;
    if (overlong || !parse(&input, line, length)) { puts("ERROR"); return; }
    int mode = take(&input, 1, 8);
    int n = take(&input, 0, mode == 4 ? 20 : 16);
    if (!input.valid) { puts("ERROR"); return; }
    int limit = (1 << n) - 1, output[2115], output_length = 0;
    if (mode == 1) {
        uint32_t initial = (uint32_t)take(&input, 0, limit), rows[16] = {0};
        for (int state = 0; state < n; state++) rows[state] = (uint32_t)take(&input, 0, limit);
        if (!input.valid) { puts("ERROR"); return; }
        output_length = append_states(output, 1, reachable(rows, n, initial), n);
        output[0] = output_length - 1;
    } else if (mode == 2) {
        uint32_t rows[16] = {0};
        for (int state = 0; state < n; state++) rows[state] = (uint32_t)take(&input, 0, limit);
        if (!input.valid) { puts("ERROR"); return; }
        Components groups = strong_components(rows, n);
        output[output_length++] = groups.count;
        for (int c = 0; c < groups.count; c++) {
            output[output_length++] = groups.lengths[c];
            for (int i = 0; i < groups.lengths[c]; i++) output[output_length++] = groups.states[c][i];
        }
    } else if (mode == 3) {
        uint32_t initial = (uint32_t)take(&input, 0, limit);
        uint32_t unsafe_states = (uint32_t)take(&input, 0, limit);
        uint32_t actions[16][2] = {{0}};
        int policy[16] = {0};
        for (int state = 0; state < n; state++) {
            actions[state][0] = (uint32_t)take(&input, 0, limit);
            actions[state][1] = (uint32_t)take(&input, 0, limit);
        }
        for (int state = 0; state < n; state++) policy[state] = take(&input, 0, 1);
        if (!input.valid) { puts("ERROR"); return; }
        PolicyResult result = check_policy(actions, policy, n, initial, unsafe_states);
        output[0] = result.safe;
        output_length = append_states(output, 2, result.reached, n);
        output[1] = output_length - 2;
        output[output_length++] = result.path_length;
        for (int i = 0; i < result.path_length; i++) output[output_length++] = result.path[i];
    } else if (mode == 4) {
        int count = take(&input, 0, 96), assumption_count = take(&input, 0, 20), assumptions[20] = {0};
        if (!input.valid) { puts("ERROR"); return; }
        for (int i = 0; i < assumption_count; i++) assumptions[i] = literal(&input, n);
        Clause clauses[96] = {{0}};
        int total = 0;
        for (int c = 0; c < count; c++) {
            clauses[c].length = take(&input, 0, 20);
            total += clauses[c].length;
            if (!input.valid || total > 256) { puts("ERROR"); return; }
            for (int i = 0; i < clauses[c].length; i++) clauses[c].literals[i] = literal(&input, n);
        }
        if (!input.valid) { puts("ERROR"); return; }
        SatResult result = solve_cnf(n, clauses, count, assumptions, assumption_count);
        output[output_length++] = result.satisfiable;
        if (result.satisfiable) {
            output[output_length++] = n;
            for (int i = 0; i < n; i++) output[output_length++] = result.values[i];
        }
    } else if (mode >= 7) {
        Game game = {0};
        game.state_count = n;
        game.observation_count = take(&input, 1, 4);
        uint32_t initial = (uint32_t)take(&input, 0, limit);
        int bound = mode == 7 ? take(&input, 1, 2) : 0;
        int f = take(&input, 0, 2);
        if (!input.valid) { puts("ERROR"); return; }
        int o = game.observation_count;
        for (int v = 0; v < n; v++) {
            game.observations[v] = take(&input, 0, o - 1);
            game.priorities[v] = take(&input, 0, 5);
            game.actions[v][0] = (uint32_t)take(&input, 0, limit);
            game.actions[v][1] = (uint32_t)take(&input, 0, limit);
        }
        FairnessAssumption assumptions[2] = {{0}};
        for (int i = 0; i < f; i++) {
            assumptions[i].request = (uint32_t)take(&input, 0, limit);
            assumptions[i].grant = (uint32_t)take(&input, 0, limit);
        }
        if (!input.valid) { puts("ERROR"); return; }
        if (mode == 7) {
            SynthesisResult result = synthesize_fair(&game, initial, assumptions, f, bound);
            output[output_length++] = result.found;
            if (result.found) {
                output[output_length++] = result.controller.memory_count;
                for (int m = 0; m < result.controller.memory_count; m++) for (int b = 0; b < o; b++) output[output_length++] = result.controller.action[m][b];
                for (int m = 0; m < result.controller.memory_count; m++) for (int b = 0; b < o; b++) output[output_length++] = result.controller.update[m][b];
            }
        } else {
            Controller controller = {0};
            controller.memory_count = take(&input, 1, 2);
            if (!input.valid) { puts("ERROR"); return; }
            int k = controller.memory_count;
            for (int m = 0; m < k; m++) for (int b = 0; b < o; b++) controller.action[m][b] = take(&input, 0, 1);
            for (int m = 0; m < k; m++) for (int b = 0; b < o; b++) controller.update[m][b] = take(&input, 0, k - 1);
            if (!input.valid) { puts("ERROR"); return; }
            FairCheck result = check_fair(&game, initial, assumptions, f, &controller);
            output[output_length++] = result.kind;
            if (result.kind != 1) {
                output[output_length++] = result.path_length;
                for (int i = 0; i < result.path_length; i++) {
                    output[output_length++] = result.path[i].state;
                    output[output_length++] = result.path[i].memory;
                }
                if (result.kind == 2) {
                    output[output_length++] = result.walk_length;
                    for (int i = 0; i < result.walk_length; i++) {
                        output[output_length++] = result.walk[i].state;
                        output[output_length++] = result.walk[i].memory;
                    }
                }
            }
        }
    } else {
        Game game = {0};
        game.state_count = n;
        game.observation_count = take(&input, 1, 5);
        uint32_t initial = (uint32_t)take(&input, 0, limit);
        int bound = mode == 5 ? take(&input, 1, 2) : 0;
        if (!input.valid) { puts("ERROR"); return; }
        int o = game.observation_count;
        for (int state = 0; state < n; state++) {
            game.observations[state] = take(&input, 0, o - 1);
            game.priorities[state] = take(&input, 0, 5);
            game.actions[state][0] = (uint32_t)take(&input, 0, limit);
            game.actions[state][1] = (uint32_t)take(&input, 0, limit);
        }
        if (!input.valid) { puts("ERROR"); return; }
        if (mode == 5) {
            SynthesisResult result = synthesize(&game, initial, bound);
            output[output_length++] = result.found;
            if (result.found) {
                output[output_length++] = result.controller.memory_count;
                for (int m = 0; m < result.controller.memory_count; m++) for (int b = 0; b < o; b++) output[output_length++] = result.controller.action[m][b];
                for (int m = 0; m < result.controller.memory_count; m++) for (int b = 0; b < o; b++) output[output_length++] = result.controller.update[m][b];
            }
        } else {
            Controller controller = {0};
            controller.memory_count = take(&input, 1, 2);
            if (!input.valid) { puts("ERROR"); return; }
            int k = controller.memory_count;
            for (int m = 0; m < k; m++) for (int b = 0; b < o; b++) controller.action[m][b] = take(&input, 0, 1);
            for (int m = 0; m < k; m++) for (int b = 0; b < o; b++) controller.update[m][b] = take(&input, 0, k - 1);
            if (!input.valid) { puts("ERROR"); return; }
            CheckResult result = check(&game, initial, &controller);
            output[output_length++] = result.kind;
            if (result.kind != 1) {
                output[output_length++] = result.path_length;
                for (int i = 0; i < result.path_length; i++) {
                    output[output_length++] = result.path[i].state;
                    output[output_length++] = result.path[i].memory;
                }
                if (result.kind == 2) {
                    output[output_length++] = result.cycle_length;
                    for (int i = 0; i < result.cycle_length; i++) {
                        output[output_length++] = result.cycle[i].state;
                        output[output_length++] = result.cycle[i].memory;
                    }
                }
            }
        }
    }
    if (!input.valid || input.position != input.count) { puts("ERROR"); return; }
    for (int i = 0; i < output_length; i++) printf(i == 0 ? "%d" : " %d", output[i]);
    putchar('\n');
}

int main(void) {
    unsigned char line[16384];
    int length = 0, overlong = 0, ch;
    while ((ch = getchar()) != EOF) {
        if (ch == '\n') {
            run(line, length, overlong);
            length = overlong = 0;
        } else if (length < 16384) line[length++] = (unsigned char)ch;
        else overlong = 1;
    }
    if (length != 0 || overlong) run(line, length, overlong);
    return 0;
}
