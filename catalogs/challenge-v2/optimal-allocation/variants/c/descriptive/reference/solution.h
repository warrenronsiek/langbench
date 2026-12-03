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
    long long best_cost = 0;
    long long best_reward = 0;
    long long budget = 0;
    long long candidate_count = 0;
    long long code = 0;
    long long cost = 0;
    long long cursor = 0;
    long long job = 0;
    long long job_count = 0;
    long long remainder = 0;
    long long reverse_index = 0;
    long long reward = 0;
    long long valid = 0;
    long long worker = 0;
    long long worker_count = 0;
    long long capacities[3] = {0};
    long long rewards[8] = {0};
    long long demands[8] = {0};
    long long allowed[8] = {0};
    long long costs[24] = {0};
    long long used[3] = {0};
    long long assignment[8] = {0};
    long long best_assignment[8] = {0};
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
    candidate_count = 1;
    for (job = 0; job < job_count; job++) {
        candidate_count *= (worker_count + 1);
    }
    best_reward = (-1);
    best_cost = 0;
    for (code = 0; code < candidate_count; code++) {
        remainder = code;
        for (reverse_index = 0; reverse_index < job_count; reverse_index++) {
            job = ((job_count - reverse_index) - 1);
            assignment[job] = (remainder % (worker_count + 1));
            remainder = (remainder / (worker_count + 1));
        }
        for (worker = 0; worker < worker_count; worker++) {
            used[worker] = 0;
        }
        valid = 1;
        reward = 0;
        cost = 0;
        for (job = 0; job < job_count; job++) {
            worker = assignment[job];
            if (worker < worker_count) {
                if ((allowed[job] & (1 << worker)) == 0) {
                    valid = 0;
                }
                used[worker] += demands[job];
                if (used[worker] > capacities[worker]) {
                    valid = 0;
                }
                reward += rewards[job];
                cost += costs[((job * 3) + worker)];
            }
        }
        if (cost > budget) {
            valid = 0;
        }
        if (valid == 1) {
            if ((reward > best_reward) || ((reward == best_reward) && (cost < best_cost))) {
                best_reward = reward;
                best_cost = cost;
                for (job = 0; job < job_count; job++) {
                    best_assignment[job] = assignment[job];
                }
            }
        }
    }
    emit_number(best_reward);
    emit_number(best_cost);
    emit_text("|");
    for (job = 0; job < job_count; job++) {
        if (best_assignment[job] == worker_count) {
            emit_text("-");
        }
        else {
            emit_number(best_assignment[job]);
        }
    }
    return output;
}
