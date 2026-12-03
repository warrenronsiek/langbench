export function solve(line) {
    const tokens = line.trim().split(/\s+/).map(Number);
    const answers = [];
    let actor = 0;
    let counter = 0;
    let cursor = 0;
    let dot = 0;
    let item = 0;
    let kind = 0;
    let known_count = 0;
    let operation_count = 0;
    let query_count = 0;
    let removal_count = 0;
    let removed_count = 0;
    let replica = 0;
    let replica_count = 0;
    let source_replica = 0;
    let visible_count = 0;
    const additions = new Array(72).fill(0);
    const tombstones = new Array(72).fill(0);
    const visible = new Array(6).fill(0);
    answers.push(0);
    replica_count = tokens[0];
    operation_count = tokens[1];
    cursor = 2;
    additions.fill(0);
    tombstones.fill(0);
    visible.fill(0);
    query_count = 0;
    for (let operation_index = 0; operation_index < operation_count; operation_index++) {
        kind = tokens[cursor];
        replica = tokens[(cursor + 1)];
        cursor += 2;
        if ((kind == 0)) {
            actor = tokens[cursor];
            counter = tokens[(cursor + 1)];
            item = tokens[(cursor + 2)];
            cursor += 3;
            dot = (((actor * 8) + counter) - 1);
            additions[((replica * 24) + dot)] = (item + 1);
        }
        if ((kind == 1)) {
            removal_count = tokens[cursor];
            cursor += 1;
            for (let removal_index = 0; removal_index < removal_count; removal_index++) {
                dot = (((tokens[cursor] * 8) + tokens[(cursor + 1)]) - 1);
                cursor += 2;
                tombstones[((replica * 24) + dot)] = 1;
            }
        }
        if ((kind == 2)) {
            item = tokens[cursor];
            cursor += 1;
            for (let dot_index = 0; dot_index < 24; dot_index++) {
                if ((additions[((replica * 24) + dot_index)] == (item + 1))) {
                    tombstones[((replica * 24) + dot_index)] = 1;
                }
            }
        }
        if ((kind == 3)) {
            source_replica = tokens[cursor];
            cursor += 1;
            for (let dot_index = 0; dot_index < 24; dot_index++) {
                if ((additions[((source_replica * 24) + dot_index)] != 0)) {
                    additions[((replica * 24) + dot_index)] = additions[((source_replica * 24) + dot_index)];
                }
                if ((tombstones[((source_replica * 24) + dot_index)] != 0)) {
                    tombstones[((replica * 24) + dot_index)] = 1;
                }
            }
        }
        if ((kind == 4)) {
            query_count += 1;
            answers.push(replica);
            known_count = 0;
            removed_count = 0;
            for (let dot_index = 0; dot_index < 24; dot_index++) {
                if ((additions[((replica * 24) + dot_index)] != 0)) {
                    known_count += 1;
                }
                if ((tombstones[((replica * 24) + dot_index)] != 0)) {
                    removed_count += 1;
                }
            }
            answers.push(known_count);
            for (let dot_index = 0; dot_index < 24; dot_index++) {
                if ((additions[((replica * 24) + dot_index)] != 0)) {
                    answers.push(Math.floor((dot_index / 8)));
                    answers.push(((dot_index % 8) + 1));
                    answers.push((additions[((replica * 24) + dot_index)] - 1));
                }
            }
            answers.push(removed_count);
            for (let dot_index = 0; dot_index < 24; dot_index++) {
                if ((tombstones[((replica * 24) + dot_index)] != 0)) {
                    answers.push(Math.floor((dot_index / 8)));
                    answers.push(((dot_index % 8) + 1));
                }
            }
            visible_count = 0;
            for (let item_index = 0; item_index < 6; item_index++) {
                visible[item_index] = 0;
                for (let dot_index = 0; dot_index < 24; dot_index++) {
                    if (((additions[((replica * 24) + dot_index)] == (item_index + 1)) && !(tombstones[((replica * 24) + dot_index)] != 0))) {
                        visible[item_index] = 1;
                    }
                }
                visible_count += visible[item_index];
            }
            answers.push(visible_count);
            for (let item_index = 0; item_index < 6; item_index++) {
                if ((visible[item_index] != 0)) {
                    answers.push(item_index);
                }
            }
        }
    }
    answers[0] = query_count;
    answers.push(replica_count);
    for (let replica = 0; replica < replica_count; replica++) {
        answers.push(replica);
        known_count = 0;
        removed_count = 0;
        for (let dot_index = 0; dot_index < 24; dot_index++) {
            if ((additions[((replica * 24) + dot_index)] != 0)) {
                known_count += 1;
            }
            if ((tombstones[((replica * 24) + dot_index)] != 0)) {
                removed_count += 1;
            }
        }
        answers.push(known_count);
        for (let dot_index = 0; dot_index < 24; dot_index++) {
            if ((additions[((replica * 24) + dot_index)] != 0)) {
                answers.push(Math.floor((dot_index / 8)));
                answers.push(((dot_index % 8) + 1));
                answers.push((additions[((replica * 24) + dot_index)] - 1));
            }
        }
        answers.push(removed_count);
        for (let dot_index = 0; dot_index < 24; dot_index++) {
            if ((tombstones[((replica * 24) + dot_index)] != 0)) {
                answers.push(Math.floor((dot_index / 8)));
                answers.push(((dot_index % 8) + 1));
            }
        }
        visible_count = 0;
        for (let item_index = 0; item_index < 6; item_index++) {
            visible[item_index] = 0;
            for (let dot_index = 0; dot_index < 24; dot_index++) {
                if (((additions[((replica * 24) + dot_index)] == (item_index + 1)) && !(tombstones[((replica * 24) + dot_index)] != 0))) {
                    visible[item_index] = 1;
                }
            }
            visible_count += visible[item_index];
        }
        answers.push(visible_count);
        for (let item_index = 0; item_index < 6; item_index++) {
            if ((visible[item_index] != 0)) {
                answers.push(item_index);
            }
        }
    }
    return answers.join(' ');
}
