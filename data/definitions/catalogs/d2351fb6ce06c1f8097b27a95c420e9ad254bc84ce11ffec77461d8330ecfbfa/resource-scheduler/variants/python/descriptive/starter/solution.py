def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    job_count = tokens[0]
    edge_count = tokens[4]
    durations = [0] * 8
    failures = [0] * 8
    dependencies = [0] * 64
    states = [0] * 8
    log_jobs = [0] * 8
    log_starts = [0] * 8
    log_ends = [0] * 8
    cursor = 5
    for job in range(job_count):
        durations[job] = tokens[cursor]
        failures[job] = tokens[cursor + 3]
        cursor += 4
    for edge in range(edge_count):
        dependencies[tokens[cursor] * 8 + tokens[cursor + 1]] = 1
        cursor += 2
    time = 0
    log_count = 0
    for step in range(job_count):
        for propagation in range(job_count):
            for job in range(job_count):
                if states[job] == 0:
                    for predecessor in range(job_count):
                        if dependencies[predecessor * 8 + job] == 1 and states[predecessor] >= 3:
                            states[job] = 4
        selected = -1
        for job in range(job_count):
            if states[job] == 0:
                ready = 1
                for predecessor in range(job_count):
                    if dependencies[predecessor * 8 + job] == 1 and states[predecessor] != 2:
                        ready = 0
                if ready == 1 and selected == -1:
                    selected = job
        if selected == -1:
            break
        log_jobs[log_count] = selected
        log_starts[log_count] = time
        time += durations[selected]
        log_ends[log_count] = time
        log_count += 1
        if failures[selected] > 0:
            states[selected] = 3
        else:
            states[selected] = 2
    emit('L')
    emit(log_count)
    for entry in range(log_count):
        job = log_jobs[entry]
        emit(job)
        emit(log_starts[entry])
        emit(log_ends[entry])
        if states[job] == 2:
            emit('S')
        else:
            emit('F')
    emit('|')
    emit(time)
    emit('|')
    for job in range(job_count):
        if states[job] == 2:
            emit('S')
            emit(1)
        elif states[job] == 3:
            emit('F')
            emit(1)
        else:
            emit('B')
            emit(0)
    return " ".join(output)
