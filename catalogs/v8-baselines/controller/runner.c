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
    int mode = take(&input, 1, 4);
    int n = take(&input, 0, mode == 4 ? 20 : 16);
    if (!input.valid) { puts("ERROR"); return; }
    int limit = (1 << n) - 1, output[64], output_length = 0;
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
    } else {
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
