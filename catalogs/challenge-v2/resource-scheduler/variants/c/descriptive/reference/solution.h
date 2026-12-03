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
    long long after = 0;
    long long attempt_limit = 0;
    long long before = 0;
    long long blocked = 0;
    long long capacity_first = 0;
    long long capacity_second = 0;
    long long cursor = 0;
    long long edge = 0;
    long long edge_count = 0;
    long long entry = 0;
    long long job = 0;
    long long job_count = 0;
    long long log_count = 0;
    long long next_time = 0;
    long long predecessor = 0;
    long long propagation = 0;
    long long ready = 0;
    long long remaining = 0;
    long long time = 0;
    long long used_first = 0;
    long long used_second = 0;
    long long durations[8] = {0};
    long long first_demand[8] = {0};
    long long second_demand[8] = {0};
    long long failures[8] = {0};
    long long dependencies[64] = {0};
    long long states[8] = {0};
    long long attempts[8] = {0};
    long long finishes[8] = {0};
    long long log_jobs[24] = {0};
    long long log_starts[24] = {0};
    long long log_ends[24] = {0};
    long long log_results[24] = {0};
    job_count = tokens[0];
    capacity_first = tokens[1];
    capacity_second = tokens[2];
    attempt_limit = tokens[3];
    edge_count = tokens[4];
    cursor = 5;
    for (job = 0; job < job_count; job++) {
        durations[job] = tokens[cursor];
        first_demand[job] = tokens[(cursor + 1)];
        second_demand[job] = tokens[(cursor + 2)];
        failures[job] = tokens[(cursor + 3)];
        cursor += 4;
    }
    for (edge = 0; edge < edge_count; edge++) {
        before = tokens[cursor];
        after = tokens[(cursor + 1)];
        dependencies[((before * 8) + after)] = 1;
        cursor += 2;
    }
    remaining = job_count;
    time = 0;
    used_first = 0;
    used_second = 0;
    log_count = 0;
    while (remaining > 0) {
        for (job = 0; job < job_count; job++) {
            if ((states[job] == 1) && (finishes[job] == time)) {
                used_first -= first_demand[job];
                used_second -= second_demand[job];
                if (attempts[job] <= failures[job]) {
                    if (attempts[job] < attempt_limit) {
                        states[job] = 0;
                    }
                    else {
                        states[job] = 3;
                        remaining -= 1;
                    }
                }
                else {
                    states[job] = 2;
                    remaining -= 1;
                }
            }
        }
        for (propagation = 0; propagation < job_count; propagation++) {
            for (job = 0; job < job_count; job++) {
                if (states[job] == 0) {
                    blocked = 0;
                    for (predecessor = 0; predecessor < job_count; predecessor++) {
                        if (dependencies[((predecessor * 8) + job)] == 1) {
                            if ((states[predecessor] == 3) || (states[predecessor] == 4)) {
                                blocked = 1;
                            }
                        }
                    }
                    if (blocked == 1) {
                        states[job] = 4;
                        remaining -= 1;
                    }
                }
            }
        }
        for (job = 0; job < job_count; job++) {
            if (states[job] == 0) {
                ready = 1;
                for (predecessor = 0; predecessor < job_count; predecessor++) {
                    if ((dependencies[((predecessor * 8) + job)] == 1) && (states[predecessor] != 2)) {
                        ready = 0;
                    }
                }
                if ((ready == 1) && ((used_first + first_demand[job]) <= capacity_first) && ((used_second + second_demand[job]) <= capacity_second)) {
                    states[job] = 1;
                    attempts[job] += 1;
                    finishes[job] = (time + durations[job]);
                    used_first += first_demand[job];
                    used_second += second_demand[job];
                    log_jobs[log_count] = job;
                    log_starts[log_count] = time;
                    log_ends[log_count] = finishes[job];
                    if (attempts[job] <= failures[job]) {
                        log_results[log_count] = 0;
                    }
                    else {
                        log_results[log_count] = 1;
                    }
                    log_count += 1;
                }
            }
        }
        if (remaining == 0) {
            break;
        }
        next_time = 10000;
        for (job = 0; job < job_count; job++) {
            if (states[job] == 1) {
                next_time = number_min(next_time, finishes[job]);
            }
        }
        time = next_time;
    }
    emit_text("L");
    emit_number(log_count);
    for (entry = 0; entry < log_count; entry++) {
        emit_number(log_jobs[entry]);
        emit_number(log_starts[entry]);
        emit_number(log_ends[entry]);
        if (log_results[entry] == 1) {
            emit_text("S");
        }
        else {
            emit_text("F");
        }
    }
    emit_text("|");
    emit_number(time);
    emit_text("|");
    for (job = 0; job < job_count; job++) {
        if (states[job] == 2) {
            emit_text("S");
        }
        else {
            if (states[job] == 3) {
                emit_text("F");
            }
            else {
                emit_text("B");
            }
        }
        emit_number(attempts[job]);
    }
    return output;
}
