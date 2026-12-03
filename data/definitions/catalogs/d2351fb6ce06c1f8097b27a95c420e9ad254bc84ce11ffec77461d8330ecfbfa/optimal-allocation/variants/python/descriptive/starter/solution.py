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
    reward = 0
    cost = 0
    for job in range(job_count):
        selected = worker_count
        selected_cost = 10000
        for worker in range(worker_count):
            if allowed[job] & 1 << worker != 0 and used[worker] + demands[job] <= capacities[worker]:
                charge = costs[job * 3 + worker]
                if cost + charge <= budget and charge < selected_cost:
                    selected = worker
                    selected_cost = charge
        assignment[job] = selected
        if selected < worker_count:
            used[selected] += demands[job]
            reward += rewards[job]
            cost += selected_cost
    emit(reward)
    emit(cost)
    emit('|')
    for job in range(job_count):
        if assignment[job] == worker_count:
            emit('-')
        else:
            emit(assignment[job])
    return " ".join(output)
