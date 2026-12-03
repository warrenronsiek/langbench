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
    long long cursor = 0;
    long long edge = 0;
    long long edge_count = 0;
    long long entry = 0;
    long long job = 0;
    long long job_count = 0;
    long long log_count = 0;
    long long predecessor = 0;
    long long propagation = 0;
    long long ready = 0;
    long long selected = 0;
    long long step = 0;
    long long time = 0;
    long long durations[8] = {0};
    long long failures[8] = {0};
    long long dependencies[64] = {0};
    long long states[8] = {0};
    long long log_jobs[8] = {0};
    long long log_starts[8] = {0};
    long long log_ends[8] = {0};
    job_count = tokens[0];
    edge_count = tokens[4];
    cursor = 5;
    for (job = 0; job < job_count; job++) {
        durations[job] = tokens[cursor];
        failures[job] = tokens[(cursor + 3)];
        cursor += 4;
    }
    for (edge = 0; edge < edge_count; edge++) {
        dependencies[((tokens[cursor] * 8) + tokens[(cursor + 1)])] = 1;
        cursor += 2;
    }
    time = 0;
    log_count = 0;
    for (step = 0; step < job_count; step++) {
        for (propagation = 0; propagation < job_count; propagation++) {
            for (job = 0; job < job_count; job++) {
                if (states[job] == 0) {
                    for (predecessor = 0; predecessor < job_count; predecessor++) {
                        if ((dependencies[((predecessor * 8) + job)] == 1) && (states[predecessor] >= 3)) {
                            states[job] = 4;
                        }
                    }
                }
            }
        }
        selected = (-1);
        for (job = 0; job < job_count; job++) {
            if (states[job] == 0) {
                ready = 1;
                for (predecessor = 0; predecessor < job_count; predecessor++) {
                    if ((dependencies[((predecessor * 8) + job)] == 1) && (states[predecessor] != 2)) {
                        ready = 0;
                    }
                }
                if ((ready == 1) && (selected == (-1))) {
                    selected = job;
                }
            }
        }
        if (selected == (-1)) {
            break;
        }
        log_jobs[log_count] = selected;
        log_starts[log_count] = time;
        time += durations[selected];
        log_ends[log_count] = time;
        log_count += 1;
        if (failures[selected] > 0) {
            states[selected] = 3;
        }
        else {
            states[selected] = 2;
        }
    }
    emit_text("L");
    emit_number(log_count);
    for (entry = 0; entry < log_count; entry++) {
        job = log_jobs[entry];
        emit_number(job);
        emit_number(log_starts[entry]);
        emit_number(log_ends[entry]);
        if (states[job] == 2) {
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
            emit_number(1);
        }
        else {
            if (states[job] == 3) {
                emit_text("F");
                emit_number(1);
            }
            else {
                emit_text("B");
                emit_number(0);
            }
        }
    }
    return output;
}
