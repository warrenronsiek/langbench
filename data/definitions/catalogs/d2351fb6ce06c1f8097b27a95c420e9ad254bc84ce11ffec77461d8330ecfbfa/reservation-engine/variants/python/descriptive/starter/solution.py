def solve(line):
    tokens = list(map(int, line.split()))
    answers = []
    asset_count = tokens[0]
    reservation_count = tokens[1]
    operation_count = tokens[2]
    cursor = 3
    stock = [0] * 3
    states = [0] * 8
    submitted = [0] * 8
    requested = [0] * 24
    visited = [0] * 8
    for asset_index in range(asset_count):
        stock[asset_index] = tokens[cursor]
        cursor += 1
    answers.append(operation_count + 1)
    for operation_index in range(-1, operation_count):
        if operation_index >= 0:
            kind = tokens[cursor]
            now = tokens[cursor + 1]
            command_id = tokens[cursor + 2]
            identity = tokens[cursor + 3]
            priority = tokens[cursor + 4]
            expiry = tokens[cursor + 5]
            cursor += 6
            if kind == 0:
                for asset_index in range(asset_count):
                    stock[asset_index] += tokens[cursor + asset_index]
            if kind == 1 and states[identity] == 0:
                states[identity] = 1
                submitted[identity] = operation_index
                for asset_index in range(asset_count):
                    requested[identity * 3 + asset_index] = tokens[cursor + asset_index]
            if kind == 2 and (states[identity] == 1 or states[identity] == 2):
                if states[identity] == 2:
                    for asset_index in range(asset_count):
                        stock[asset_index] += requested[identity * 3 + asset_index]
                states[identity] = 4
            if kind == 3 and states[identity] == 2:
                states[identity] = 5
            cursor += asset_count
            for reservation_index in range(reservation_count):
                visited[reservation_index] = 0
            for scheduling_step in range(reservation_count):
                selected = -1
                for candidate in range(reservation_count):
                    if states[candidate] == 1 and not visited[candidate]:
                        if selected < 0 or submitted[candidate] < submitted[selected]:
                            selected = candidate
                if selected >= 0:
                    visited[selected] = 1
                    fits = 1
                    for asset_index in range(asset_count):
                        if requested[selected * 3 + asset_index] > stock[asset_index]:
                            fits = 0
                    if fits:
                        for asset_index in range(asset_count):
                            stock[asset_index] -= requested[selected * 3 + asset_index]
                        states[selected] = 2
        for asset_index in range(asset_count):
            answers.append(stock[asset_index])
        for reservation_index in range(reservation_count):
            answers.append(states[reservation_index])
    return ' '.join(map(str, answers))
