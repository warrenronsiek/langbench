export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let argument = 0;
    let child = 0;
    let conflict = 0;
    let cursor = 0;
    let depth = 0;
    let destination = 0;
    let frame = 0;
    let key = 0;
    let key_count = 0;
    let kind = 0;
    let name = 0;
    let operation_count = 0;
    let operation_index = 0;
    let order = 0;
    let parent = 0;
    let slot = 0;
    let source = 0;
    let value = 0;
    const committed = Array(8).fill(0);
    const versions = Array(8).fill(0);
    const base_versions = Array(8).fill(0);
    const views = Array(32).fill(0);
    const reads = Array(32).fill(0);
    const writes = Array(32).fill(0);
    const saved_values = Array(128).fill(0);
    const saved_reads = Array(128).fill(0);
    const saved_writes = Array(128).fill(0);
    const save_orders = Array(16).fill(0);
    const save_clocks = Array(4).fill(0);
    key_count = tokens[0];
    operation_count = tokens[1];
    for (key = 0; key < key_count; key++) {
        committed[key] = tokens[(2 + key)];
    }
    depth = 0;
    cursor = (2 + key_count);
    for (operation_index = 0; operation_index < operation_count; operation_index++) {
        kind = tokens[cursor];
        argument = tokens[(cursor + 1)];
        value = tokens[(cursor + 2)];
        cursor += 3;
        frame = (depth - 1);
        if (kind == 0) {
            output.push(String("G"));
            if (depth == 0) {
                output.push(String(committed[argument]));
            }
            else {
                reads[((frame * 8) + argument)] = 1;
                output.push(String(views[((frame * 8) + argument)]));
            }
        }
        else {
            if (kind == 1) {
                if (depth == 0) {
                    committed[argument] = value;
                    versions[argument] += 1;
                }
                else {
                    views[((frame * 8) + argument)] = value;
                    writes[((frame * 8) + argument)] = 1;
                }
                output.push(String("W"));
            }
            else {
                if (kind == 2) {
                    if (depth == 4) {
                        output.push(String("LIMIT"));
                    }
                    else {
                        for (key = 0; key < key_count; key++) {
                            destination = ((depth * 8) + key);
                            if (depth == 0) {
                                views[destination] = committed[key];
                                base_versions[key] = versions[key];
                            }
                            else {
                                views[destination] = views[((frame * 8) + key)];
                            }
                            reads[destination] = 0;
                            writes[destination] = 0;
                        }
                        for (name = 0; name < 4; name++) {
                            save_orders[((depth * 4) + name)] = 0;
                        }
                        save_clocks[depth] = 0;
                        depth += 1;
                        output.push(String("B"));
                    }
                }
                else {
                    if (kind == 3) {
                        if (depth == 0) {
                            output.push(String("NONE"));
                        }
                        else {
                            if (depth > 1) {
                                for (key = 0; key < key_count; key++) {
                                    child = ((frame * 8) + key);
                                    parent = (((frame - 1) * 8) + key);
                                    views[parent] = views[child];
                                    reads[parent] = Math.max(reads[parent], reads[child]);
                                    writes[parent] = Math.max(writes[parent], writes[child]);
                                }
                                depth -= 1;
                                output.push(String("C"));
                            }
                            else {
                                conflict = 0;
                                for (key = 0; key < key_count; key++) {
                                    if (((reads[key] + writes[key]) > 0) && (versions[key] != base_versions[key])) {
                                        conflict = 1;
                                    }
                                }
                                if (conflict == 1) {
                                    output.push(String("CONFLICT"));
                                }
                                else {
                                    for (key = 0; key < key_count; key++) {
                                        if (writes[key] == 1) {
                                            committed[key] = views[key];
                                            versions[key] += 1;
                                        }
                                    }
                                    output.push(String("C"));
                                }
                                depth = 0;
                            }
                        }
                    }
                    else {
                        if (kind == 4) {
                            if (depth == 0) {
                                output.push(String("NONE"));
                            }
                            else {
                                depth -= 1;
                                output.push(String("R"));
                            }
                        }
                        else {
                            if (kind == 5) {
                                if (depth == 0) {
                                    output.push(String("NONE"));
                                }
                                else {
                                    slot = ((frame * 4) + argument);
                                    save_clocks[frame] += 1;
                                    save_orders[slot] = save_clocks[frame];
                                    for (key = 0; key < key_count; key++) {
                                        destination = ((slot * 8) + key);
                                        source = ((frame * 8) + key);
                                        saved_values[destination] = views[source];
                                        saved_reads[destination] = reads[source];
                                        saved_writes[destination] = writes[source];
                                    }
                                    output.push(String("S"));
                                }
                            }
                            else {
                                if (kind == 6) {
                                    if (depth == 0) {
                                        output.push(String("NONE"));
                                    }
                                    else {
                                        slot = ((frame * 4) + argument);
                                        if (save_orders[slot] == 0) {
                                            output.push(String("MISS"));
                                        }
                                        else {
                                            order = save_orders[slot];
                                            for (key = 0; key < key_count; key++) {
                                                destination = ((frame * 8) + key);
                                                source = ((slot * 8) + key);
                                                views[destination] = saved_values[source];
                                                reads[destination] = saved_reads[source];
                                                writes[destination] = saved_writes[source];
                                            }
                                            for (name = 0; name < 4; name++) {
                                                if (save_orders[((frame * 4) + name)] > order) {
                                                    save_orders[((frame * 4) + name)] = 0;
                                                }
                                            }
                                            output.push(String("R"));
                                        }
                                    }
                                }
                                else {
                                    if (kind == 7) {
                                        committed[argument] = value;
                                        versions[argument] += 1;
                                        output.push(String("W"));
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    output.push(String("|"));
    for (key = 0; key < key_count; key++) {
        output.push(String(committed[key]));
    }
    return output.join(" ");
}
