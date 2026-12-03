def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    job_count = tokens[0]
    capacity_first = tokens[1]
    capacity_second = tokens[2]
    attempt_limit = tokens[3]
    edge_count = tokens[4]
    durations = [0] * 8
    first_demand = [0] * 8
    second_demand = [0] * 8
    failures = [0] * 8
    dependencies = [0] * 64
    states = [0] * 8
    attempts = [0] * 8
    finishes = [0] * 8
    log_jobs = [0] * 24
    log_starts = [0] * 24
    log_ends = [0] * 24
    log_results = [0] * 24
    cursor = 5
    for job in range(job_count):
        durations[job] = tokens[cursor]
        first_demand[job] = tokens[cursor + 1]
        second_demand[job] = tokens[cursor + 2]
        failures[job] = tokens[cursor + 3]
        cursor += 4
    for edge in range(edge_count):
        before = tokens[cursor]
        after = tokens[cursor + 1]
        dependencies[before * 8 + after] = 1
        cursor += 2
    remaining = job_count
    time = 0
    used_first = 0
    used_second = 0
    log_count = 0
    while remaining > 0:
        for job in range(job_count):
            if states[job] == 1 and finishes[job] == time:
                used_first -= first_demand[job]
                used_second -= second_demand[job]
                if attempts[job] <= failures[job]:
                    if attempts[job] < attempt_limit:
                        states[job] = 0
                    else:
                        states[job] = 3
                        remaining -= 1
                else:
                    states[job] = 2
                    remaining -= 1
        for propagation in range(job_count):
            for job in range(job_count):
                if states[job] == 0:
                    blocked = 0
                    for predecessor in range(job_count):
                        if dependencies[predecessor * 8 + job] == 1:
                            if states[predecessor] == 3 or states[predecessor] == 4:
                                blocked = 1
                    if blocked == 1:
                        states[job] = 4
                        remaining -= 1
        for job in range(job_count):
            if states[job] == 0:
                ready = 1
                for predecessor in range(job_count):
                    if dependencies[predecessor * 8 + job] == 1 and states[predecessor] != 2:
                        ready = 0
                if ready == 1 and used_first + first_demand[job] <= capacity_first and (used_second + second_demand[job] <= capacity_second):
                    states[job] = 1
                    attempts[job] += 1
                    finishes[job] = time + durations[job]
                    used_first += first_demand[job]
                    used_second += second_demand[job]
                    log_jobs[log_count] = job
                    log_starts[log_count] = time
                    log_ends[log_count] = finishes[job]
                    if attempts[job] <= failures[job]:
                        log_results[log_count] = 0
                    else:
                        log_results[log_count] = 1
                    log_count += 1
        if remaining == 0:
            break
        next_time = 10000
        for job in range(job_count):
            if states[job] == 1:
                next_time = min(next_time, finishes[job])
        time = next_time
    emit('L')
    emit(log_count)
    for entry in range(log_count):
        emit(log_jobs[entry])
        emit(log_starts[entry])
        emit(log_ends[entry])
        if log_results[entry] == 1:
            emit('S')
        else:
            emit('F')
    emit('|')
    emit(time)
    emit('|')
    for job in range(job_count):
        if states[job] == 2:
            emit('S')
        elif states[job] == 3:
            emit('F')
        else:
            emit('B')
        emit(attempts[job])
    return " ".join(output)
