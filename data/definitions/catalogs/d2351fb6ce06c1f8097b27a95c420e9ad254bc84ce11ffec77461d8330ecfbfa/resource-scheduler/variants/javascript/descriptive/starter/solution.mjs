export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let cursor = 0;
    let edge = 0;
    let edge_count = 0;
    let entry = 0;
    let job = 0;
    let job_count = 0;
    let log_count = 0;
    let predecessor = 0;
    let propagation = 0;
    let ready = 0;
    let selected = 0;
    let step = 0;
    let time = 0;
    const durations = Array(8).fill(0);
    const failures = Array(8).fill(0);
    const dependencies = Array(64).fill(0);
    const states = Array(8).fill(0);
    const log_jobs = Array(8).fill(0);
    const log_starts = Array(8).fill(0);
    const log_ends = Array(8).fill(0);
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
    output.push(String("L"));
    output.push(String(log_count));
    for (entry = 0; entry < log_count; entry++) {
        job = log_jobs[entry];
        output.push(String(job));
        output.push(String(log_starts[entry]));
        output.push(String(log_ends[entry]));
        if (states[job] == 2) {
            output.push(String("S"));
        }
        else {
            output.push(String("F"));
        }
    }
    output.push(String("|"));
    output.push(String(time));
    output.push(String("|"));
    for (job = 0; job < job_count; job++) {
        if (states[job] == 2) {
            output.push(String("S"));
            output.push(String(1));
        }
        else {
            if (states[job] == 3) {
                output.push(String("F"));
                output.push(String(1));
            }
            else {
                output.push(String("B"));
                output.push(String(0));
            }
        }
    }
    return output.join(" ");
}
