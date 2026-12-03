def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    job_count = tokens[0]
    worker_count = tokens[1]
    budget = tokens[2]
    capacities = [0] * 3
    rewards = [0] * 8
    demands = [0] * 8
    allowed = [0] * 8
    costs = [0] * 24
    used = [0] * 3
    assignment = [0] * 8
    best_assignment = [0] * 8
    for worker in range(worker_count):
        capacities[worker] = tokens[3 + worker]
    cursor = 3 + worker_count
    for job in range(job_count):
        rewards[job] = tokens[cursor]
        demands[job] = tokens[cursor + 1]
        allowed[job] = tokens[cursor + 2]
        cursor += 3
        for worker in range(worker_count):
            costs[job * 3 + worker] = tokens[cursor]
            cursor += 1
    candidate_count = 1
    for job in range(job_count):
        candidate_count *= worker_count + 1
    best_reward = -1
    best_cost = 0
    for code in range(candidate_count):
        remainder = code
        for reverse_index in range(job_count):
            job = job_count - reverse_index - 1
            assignment[job] = remainder % (worker_count + 1)
            remainder = remainder // (worker_count + 1)
        for worker in range(worker_count):
            used[worker] = 0
        valid = 1
        reward = 0
        cost = 0
        for job in range(job_count):
            worker = assignment[job]
            if worker < worker_count:
                if allowed[job] & 1 << worker == 0:
                    valid = 0
                used[worker] += demands[job]
                if used[worker] > capacities[worker]:
                    valid = 0
                reward += rewards[job]
                cost += costs[job * 3 + worker]
        if cost > budget:
            valid = 0
        if valid == 1:
            if reward > best_reward or (reward == best_reward and cost < best_cost):
                best_reward = reward
                best_cost = cost
                for job in range(job_count):
                    best_assignment[job] = assignment[job]
    emit(best_reward)
    emit(best_cost)
    emit('|')
    for job in range(job_count):
        if best_assignment[job] == worker_count:
            emit('-')
        else:
            emit(best_assignment[job])
    return " ".join(output)
