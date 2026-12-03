def solve(line):
    tokens = list(map(int, line.split()))
    answers = []
    answers.append(0)
    replica_count = tokens[0]
    operation_count = tokens[1]
    cursor = 2
    additions = [0] * 72
    tombstones = [0] * 72
    visible = [0] * 6
    query_count = 0
    for operation_index in range(operation_count):
        kind = tokens[cursor]
        replica = tokens[cursor + 1]
        cursor += 2
        if kind == 0:
            actor = tokens[cursor]
            counter = tokens[cursor + 1]
            item = tokens[cursor + 2]
            cursor += 3
            dot = actor * 8 + counter - 1
            additions[replica * 24 + dot] = item + 1
        if kind == 1:
            removal_count = tokens[cursor]
            cursor += 1
            for removal_index in range(removal_count):
                dot = tokens[cursor] * 8 + tokens[cursor + 1] - 1
                cursor += 2
                tombstones[replica * 24 + dot] = 1
        if kind == 2:
            item = tokens[cursor]
            cursor += 1
            for dot_index in range(24):
                if additions[replica * 24 + dot_index] == item + 1:
                    tombstones[replica * 24 + dot_index] = 1
        if kind == 3:
            source_replica = tokens[cursor]
            cursor += 1
            for dot_index in range(24):
                if additions[source_replica * 24 + dot_index]:
                    additions[replica * 24 + dot_index] = additions[source_replica * 24 + dot_index]
                if tombstones[source_replica * 24 + dot_index]:
                    tombstones[replica * 24 + dot_index] = 1
        if kind == 4:
            query_count += 1

            answers.append(replica)
            known_count = 0
            removed_count = 0
            for dot_index in range(24):
                if additions[replica * 24 + dot_index]:
                    known_count += 1
                if tombstones[replica * 24 + dot_index]:
                    removed_count += 1
            answers.append(known_count)
            for dot_index in range(24):
                if additions[replica * 24 + dot_index]:
                    answers.append(dot_index // 8)
                    answers.append(dot_index % 8 + 1)
                    answers.append(additions[replica * 24 + dot_index] - 1)
            answers.append(removed_count)
            for dot_index in range(24):
                if tombstones[replica * 24 + dot_index]:
                    answers.append(dot_index // 8)
                    answers.append(dot_index % 8 + 1)
            visible_count = 0
            for item_index in range(6):
                visible[item_index] = 0
                for dot_index in range(24):
                    if additions[replica * 24 + dot_index] == item_index + 1 and not tombstones[replica * 24 + dot_index]:
                        visible[item_index] = 1
                visible_count += visible[item_index]
            answers.append(visible_count)
            for item_index in range(6):
                if visible[item_index]:
                    answers.append(item_index)

    answers[0] = query_count
    answers.append(replica_count)
    for replica in range(replica_count):

        answers.append(replica)
        known_count = 0
        removed_count = 0
        for dot_index in range(24):
            if additions[replica * 24 + dot_index]:
                known_count += 1
            if tombstones[replica * 24 + dot_index]:
                removed_count += 1
        answers.append(known_count)
        for dot_index in range(24):
            if additions[replica * 24 + dot_index]:
                answers.append(dot_index // 8)
                answers.append(dot_index % 8 + 1)
                answers.append(additions[replica * 24 + dot_index] - 1)
        answers.append(removed_count)
        for dot_index in range(24):
            if tombstones[replica * 24 + dot_index]:
                answers.append(dot_index // 8)
                answers.append(dot_index % 8 + 1)
        visible_count = 0
        for item_index in range(6):
            visible[item_index] = 0
            for dot_index in range(24):
                if additions[replica * 24 + dot_index] == item_index + 1 and not tombstones[replica * 24 + dot_index]:
                    visible[item_index] = 1
            visible_count += visible[item_index]
        answers.append(visible_count)
        for item_index in range(6):
            if visible[item_index]:
                answers.append(item_index)
    return ' '.join(map(str, answers))
