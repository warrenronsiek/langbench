export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let cursor = 0;
    let identity = 0;
    let key = 0;
    let kind = 0;
    let lateness = 0;
    let left = 0;
    let operation_count = 0;
    let operation_index = 0;
    let pair_count = 0;
    let query_count = 0;
    let right = 0;
    let right_slot = 0;
    let side = 0;
    let slot = 0;
    let timestamp = 0;
    let value = 0;
    let width = 0;
    const active = Array(32).fill(0);
    const event_keys = Array(32).fill(0);
    const event_times = Array(32).fill(0);
    const event_values = Array(32).fill(0);
    const watermarks = Array(2).fill(0);
    width = tokens[0];
    lateness = tokens[1];
    operation_count = tokens[2];
    watermarks[0] = (-1000);
    watermarks[1] = (-1000);
    query_count = 0;
    cursor = 3;
    for (operation_index = 0; operation_index < operation_count; operation_index++) {
        kind = tokens[cursor];
        side = tokens[(cursor + 1)];
        identity = tokens[(cursor + 2)];
        key = tokens[(cursor + 3)];
        timestamp = tokens[(cursor + 4)];
        value = tokens[(cursor + 5)];
        cursor += 6;
        slot = ((side * 16) + identity);
        if (kind == 0) {
            watermarks[side] = Math.max(watermarks[side], timestamp);
            if ((timestamp >= (watermarks[side] - lateness)) && (active[slot] == 0)) {
                active[slot] = 1;
                event_keys[slot] = key;
                event_times[slot] = timestamp;
                event_values[slot] = value;
            }
        }
        else {
            if (kind == 1) {
                active[slot] = 0;
            }
            else {
                query_count += 1;
                pair_count = 0;
                for (left = 0; left < 16; left++) {
                    if ((active[left] == 1) && ((timestamp - width) < event_times[left]) && (event_times[left] <= timestamp)) {
                        for (right = 0; right < 16; right++) {
                            right_slot = (16 + right);
                            if ((active[right_slot] == 1) && (event_keys[left] == event_keys[right_slot])) {
                                if (((timestamp - width) < event_times[right_slot]) && (event_times[right_slot] <= timestamp)) {
                                    pair_count += 1;
                                }
                            }
                        }
                    }
                }
                output.push(String("Q"));
                output.push(String(pair_count));
                for (left = 0; left < 16; left++) {
                    if ((active[left] == 1) && ((timestamp - width) < event_times[left]) && (event_times[left] <= timestamp)) {
                        for (right = 0; right < 16; right++) {
                            right_slot = (16 + right);
                            if ((active[right_slot] == 1) && (event_keys[left] == event_keys[right_slot])) {
                                if (((timestamp - width) < event_times[right_slot]) && (event_times[right_slot] <= timestamp)) {
                                    output.push(String(left));
                                    output.push(String(right));
                                    output.push(String((event_values[left] + event_values[right_slot])));
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (query_count == 0) {
        output.push(String("EMPTY"));
    }
    return output.join(" ");
}
