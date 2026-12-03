export function solve(line) {
    const tokens = line.trim().split(/\s+/).map(Number);
    const answers = [];
    let asset_count = 0;
    let command_id = 0;
    let cursor = 0;
    let expiry = 0;
    let fits = 0;
    let identity = 0;
    let kind = 0;
    let now = 0;
    let operation_count = 0;
    let priority = 0;
    let reservation_count = 0;
    let selected = 0;
    const stock = new Array(3).fill(0);
    const states = new Array(8).fill(0);
    const priorities = new Array(8).fill(0);
    const submitted = new Array(8).fill(0);
    const expiries = new Array(8).fill(0);
    const requested = new Array(24).fill(0);
    const seen_commands = new Array(128).fill(0);
    const visited = new Array(8).fill(0);
    asset_count = tokens[0];
    reservation_count = tokens[1];
    operation_count = tokens[2];
    cursor = 3;
    stock.fill(0);
    states.fill(0);
    priorities.fill(0);
    submitted.fill(0);
    expiries.fill(0);
    requested.fill(0);
    seen_commands.fill(0);
    visited.fill(0);
    for (let asset_index = 0; asset_index < asset_count; asset_index++) {
        stock[asset_index] = tokens[cursor];
        cursor += 1;
    }
    answers.push((operation_count + 1));
    for (let operation_index = (-1); operation_index < operation_count; operation_index++) {
        if ((operation_index >= 0)) {
            kind = tokens[cursor];
            now = tokens[(cursor + 1)];
            command_id = tokens[(cursor + 2)];
            identity = tokens[(cursor + 3)];
            priority = tokens[(cursor + 4)];
            expiry = tokens[(cursor + 5)];
            cursor += 6;
            for (let reservation_index = 0; reservation_index < reservation_count; reservation_index++) {
                if ((((states[reservation_index] == 1) || (states[reservation_index] == 2)) && (expiries[reservation_index] <= now))) {
                    if ((states[reservation_index] == 2)) {
                        for (let asset_index = 0; asset_index < asset_count; asset_index++) {
                            stock[asset_index] += requested[((reservation_index * 3) + asset_index)];
                        }
                    }
                    states[reservation_index] = 3;
                }
            }
            if (!(seen_commands[command_id] != 0)) {
                seen_commands[command_id] = 1;
                if ((kind == 0)) {
                    for (let asset_index = 0; asset_index < asset_count; asset_index++) {
                        stock[asset_index] += tokens[(cursor + asset_index)];
                    }
                }
                if (((kind == 1) && (states[identity] == 0))) {
                    states[identity] = 1;
                    priorities[identity] = priority;
                    submitted[identity] = operation_index;
                    expiries[identity] = expiry;
                    for (let asset_index = 0; asset_index < asset_count; asset_index++) {
                        requested[((identity * 3) + asset_index)] = tokens[(cursor + asset_index)];
                    }
                }
                if (((kind == 2) && ((states[identity] == 1) || (states[identity] == 2)))) {
                    if ((states[identity] == 2)) {
                        for (let asset_index = 0; asset_index < asset_count; asset_index++) {
                            stock[asset_index] += requested[((identity * 3) + asset_index)];
                        }
                    }
                    states[identity] = 4;
                }
                if (((kind == 3) && (states[identity] == 2))) {
                    states[identity] = 5;
                }
            }
            cursor += asset_count;
            for (let reservation_index = 0; reservation_index < reservation_count; reservation_index++) {
                visited[reservation_index] = 0;
            }
            for (let scheduling_step = 0; scheduling_step < reservation_count; scheduling_step++) {
                selected = (-1);
                for (let candidate = 0; candidate < reservation_count; candidate++) {
                    if (((states[candidate] == 1) && !(visited[candidate] != 0))) {
                        if (((selected < 0) || (priorities[candidate] < priorities[selected]) || ((priorities[candidate] == priorities[selected]) && (submitted[candidate] < submitted[selected])))) {
                            selected = candidate;
                        }
                    }
                }
                if ((selected >= 0)) {
                    visited[selected] = 1;
                    fits = 1;
                    for (let asset_index = 0; asset_index < asset_count; asset_index++) {
                        if ((requested[((selected * 3) + asset_index)] > stock[asset_index])) {
                            fits = 0;
                        }
                    }
                    if ((fits != 0)) {
                        for (let asset_index = 0; asset_index < asset_count; asset_index++) {
                            stock[asset_index] -= requested[((selected * 3) + asset_index)];
                        }
                        states[selected] = 2;
                    }
                }
            }
        }
        for (let asset_index = 0; asset_index < asset_count; asset_index++) {
            answers.push(stock[asset_index]);
        }
        for (let reservation_index = 0; reservation_index < reservation_count; reservation_index++) {
            answers.push(states[reservation_index]);
        }
    }
    return answers.join(' ');
}
