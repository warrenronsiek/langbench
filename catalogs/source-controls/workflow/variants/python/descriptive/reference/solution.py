def solve(line):
    tokens = list(map(int, line.split()))
    job_count, max_attempts, event_count = tokens[:3]
    states = ["pending"] * job_count
    attempts = [0] * job_count
    for event_index in range(event_count):
        kind, job = tokens[3 + event_index * 2:5 + event_index * 2]
        if kind == 0 and states[job] == "pending":
            states[job] = "running"
            attempts[job] += 1
        elif kind == 1 and states[job] == "running":
            states[job] = "succeeded"
        elif kind == 2 and states[job] == "running":
            states[job] = "pending" if attempts[job] < max_attempts else "failed"
        elif kind == 3 and states[job] in ("pending", "running"):
            states[job] = "cancelled"
    return " ".join(states[job] + ":" + str(attempts[job]) for job in range(job_count))
