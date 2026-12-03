export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let after = 0;
    let attempt_limit = 0;
    let before = 0;
    let blocked = 0;
    let capacity_first = 0;
    let capacity_second = 0;
    let cursor = 0;
    let edge = 0;
    let edge_count = 0;
    let entry = 0;
    let job = 0;
    let job_count = 0;
    let log_count = 0;
    let next_time = 0;
    let predecessor = 0;
    let propagation = 0;
    let ready = 0;
    let remaining = 0;
    let time = 0;
    let used_first = 0;
    let used_second = 0;
    const durations = Array(8).fill(0);
    const first_demand = Array(8).fill(0);
    const second_demand = Array(8).fill(0);
    const failures = Array(8).fill(0);
    const dependencies = Array(64).fill(0);
    const states = Array(8).fill(0);
    const attempts = Array(8).fill(0);
    const finishes = Array(8).fill(0);
    const log_jobs = Array(24).fill(0);
    const log_starts = Array(24).fill(0);
    const log_ends = Array(24).fill(0);
    const log_results = Array(24).fill(0);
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
                next_time = Math.min(next_time, finishes[job]);
            }
        }
        time = next_time;
    }
    output.push(String("L"));
    output.push(String(log_count));
    for (entry = 0; entry < log_count; entry++) {
        output.push(String(log_jobs[entry]));
        output.push(String(log_starts[entry]));
        output.push(String(log_ends[entry]));
        if (log_results[entry] == 1) {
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
        }
        else {
            if (states[job] == 3) {
                output.push(String("F"));
            }
            else {
                output.push(String("B"));
            }
        }
        output.push(String(attempts[job]));
    }
    return output.join(" ");
}
