#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char output[131072];
static void emit_text(const char *text) {
    if (output[0] != 0) strcat(output, " ");
    strcat(output, text);
}
static void emit_number(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    emit_text(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    output[0] = 0;
    long long tokens[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        tokens[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long budget = 0;
    long long charge = 0;
    long long cost = 0;
    long long cursor = 0;
    long long job = 0;
    long long job_count = 0;
    long long reward = 0;
    long long selected = 0;
    long long selected_cost = 0;
    long long worker = 0;
    long long worker_count = 0;
    long long capacities[3] = {0};
    long long rewards[8] = {0};
    long long demands[8] = {0};
    long long allowed[8] = {0};
    long long costs[24] = {0};
    long long used[3] = {0};
    long long assignment[8] = {0};
    job_count = tokens[0];
    worker_count = tokens[1];
    budget = tokens[2];
    for (worker = 0; worker < worker_count; worker++) {
        capacities[worker] = tokens[(3 + worker)];
    }
    cursor = (3 + worker_count);
    for (job = 0; job < job_count; job++) {
        rewards[job] = tokens[cursor];
        demands[job] = tokens[(cursor + 1)];
        allowed[job] = tokens[(cursor + 2)];
        cursor += 3;
        for (worker = 0; worker < worker_count; worker++) {
            costs[((job * 3) + worker)] = tokens[cursor];
            cursor += 1;
        }
    }
    reward = 0;
    cost = 0;
    for (job = 0; job < job_count; job++) {
        selected = worker_count;
        selected_cost = 10000;
        for (worker = 0; worker < worker_count; worker++) {
            if (((allowed[job] & (1 << worker)) != 0) && ((used[worker] + demands[job]) <= capacities[worker])) {
                charge = costs[((job * 3) + worker)];
                if (((cost + charge) <= budget) && (charge < selected_cost)) {
                    selected = worker;
                    selected_cost = charge;
                }
            }
        }
        assignment[job] = selected;
        if (selected < worker_count) {
            used[selected] += demands[job];
            reward += rewards[job];
            cost += selected_cost;
        }
    }
    emit_number(reward);
    emit_number(cost);
    emit_text("|");
    for (job = 0; job < job_count; job++) {
        if (assignment[job] == worker_count) {
            emit_text("-");
        }
        else {
            emit_number(assignment[job]);
        }
    }
    return output;
}
