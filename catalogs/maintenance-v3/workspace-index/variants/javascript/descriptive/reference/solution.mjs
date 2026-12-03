// Workspace index, legacy command protocol (one independent batch per line).
// First token: command count. Remaining records:
// 0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
// 4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
// The implementation below is the definition of existing behavior and receipts.
// Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
export function solve(line) {
    const output = [];
    const parts = line.trim().split(/\s+/);
    const tokens = parts.map(part => /^-?\d+$/.test(part) ? Number(part) : 0);
    const token_starts = [], token_lengths = [], characters = [];
    for (const part of parts) {
        token_starts.push(characters.length); token_lengths.push(part.length);
        for (let byte = 0; byte < part.length; byte++) characters.push(part.charCodeAt(byte));
    }
    let alias = 0;
    let argument = 0;
    let build_serial = 0;
    let candidate = 0;
    let character = 0;
    let collision = 0;
    let command_count = 0;
    let command_index = 0;
    let common = 0;
    let component_count = 0;
    let component_length = 0;
    let component_start = 0;
    let count = 0;
    let cursor = 0;
    let cycle = 0;
    let dependency = 0;
    let descendant = 0;
    let desired = 0;
    let equal = 0;
    let equal_prefix = 0;
    let expanded_length = 0;
    let file = 0;
    let file_count = 0;
    let generation = 0;
    let hit = 0;
    let identity = 0;
    let inside = 0;
    let kind = 0;
    let less = 0;
    let lookup_serial = 0;
    let move_count = 0;
    let mutation = 0;
    let next_generation = 0;
    let normal_length = 0;
    let oldest = 0;
    let operand = 0;
    let operand_count = 0;
    let order_count = 0;
    let other = 0;
    let owner = 0;
    let propagation = 0;
    let raw_cursor = 0;
    let raw_length = 0;
    let raw_start = 0;
    let ready = 0;
    let same = 0;
    let scan = 0;
    let selected = 0;
    let selected_slot = 0;
    let slot = 0;
    let step = 0;
    let token = 0;
    let too_long = 0;
    let total = 0;
    let valid_paths = 0;
    const active = Array(12).fill(0);
    const paths = Array(960).fill(0);
    const path_lengths = Array(12).fill(0);
    const contents = Array(12).fill(0);
    const own_generations = Array(12).fill(0);
    const dirty_since = Array(12).fill(0);
    const built_at = Array(12).fill(0);
    const cached_totals = Array(12).fill(0);
    const edges = Array(144).fill(0);
    const aliases = Array(320).fill(0);
    const alias_lengths = Array(4).fill(0);
    const cache_paths = Array(320).fill(0);
    const cache_lengths = Array(4).fill(0);
    const cache_ids = Array(4).fill(0);
    const cache_ages = Array(4).fill(0);
    const changed = Array(12).fill(0);
    const operand_tokens = Array(2).fill(0);
    const normalized = Array(160).fill(0);
    const normalized_lengths = Array(2).fill(0);
    const resolved = Array(2).fill(0);
    const expanded = Array(192).fill(0);
    const normal_buffer = Array(192).fill(0);
    const component_starts = Array(96).fill(0);
    const reachable = Array(12).fill(0);
    const completed = Array(12).fill(0);
    const ordering = Array(12).fill(0);
    const visited = Array(12).fill(0);
    const candidate_paths = Array(960).fill(0);
    const candidate_lengths = Array(12).fill(0);
    const moving = Array(12).fill(0);
    const candidate_aliases = Array(320).fill(0);
    const candidate_alias_lengths = Array(4).fill(0);
    command_count = tokens[0];
    cursor = 1;
    generation = 0;
    build_serial = 0;
    file_count = 0;
    lookup_serial = 0;
    for (command_index = 0; command_index < command_count; command_index++) {
        kind = tokens[cursor];
        cursor += 1;
        operand_count = 0;
        argument = 0;
        if (kind == 0) {
            operand_tokens[0] = cursor;
            argument = tokens[(cursor + 1)];
            operand_count = 1;
            cursor += 2;
        } else {
            if ((kind == 1) || (kind == 5) || (kind == 7)) {
                operand_tokens[0] = cursor;
                operand_count = 1;
                cursor += 1;
            } else {
                if ((kind == 2) || (kind == 3) || (kind == 9)) {
                    operand_tokens[0] = cursor;
                    operand_tokens[1] = (cursor + 1);
                    operand_count = 2;
                    cursor += 2;
                } else {
                    if (kind == 4) {
                        argument = tokens[cursor];
                        operand_tokens[0] = (cursor + 1);
                        operand_count = 1;
                        cursor += 2;
                    }
                }
            }
        }
        valid_paths = 1;
        for (operand = 0; operand < operand_count; operand++) {
            token = operand_tokens[operand];
            raw_start = token_starts[token];
            raw_length = token_lengths[token];
            expanded_length = 0;
            raw_cursor = 0;
            if (characters[raw_start] == 64) {
                alias = (characters[(raw_start + 1)] - 48);
                if (alias_lengths[alias] == 0) {
                    valid_paths = 0;
                } else {
                    for (character = 0; character < alias_lengths[alias]; character++) {
                        expanded[expanded_length] = aliases[((alias * 80) + character)];
                        expanded_length += 1;
                    }
                }
                raw_cursor = 2;
            }
            for (character = raw_cursor; character < raw_length; character++) {
                expanded[expanded_length] = characters[(raw_start + character)];
                expanded_length += 1;
            }
            normal_length = 1;
            normal_buffer[0] = 47;
            component_count = 0;
            scan = 0;
            while (scan < expanded_length) {
                if (expanded[scan] == 47) {
                    scan += 1;
                    continue;
                }
                component_start = scan;
                while ((scan < expanded_length) && (expanded[scan] != 47)) {
                    scan += 1;
                }
                component_length = (scan - component_start);
                if ((component_length == 1) && (expanded[component_start] == 46)) {
                    continue;
                }
                if ((component_length == 2) && (expanded[component_start] == 46) && (expanded[(component_start + 1)] == 46)) {
                    if (component_count > 0) {
                        component_count -= 1;
                        normal_length = component_starts[component_count];
                    }
                    continue;
                }
                component_starts[component_count] = normal_length;
                component_count += 1;
                if (normal_length > 1) {
                    normal_buffer[normal_length] = 47;
                    normal_length += 1;
                }
                for (character = component_start; character < (component_start + component_length); character++) {
                    normal_buffer[normal_length] = expanded[character];
                    normal_length += 1;
                }
            }
            if (normal_length > 64) {
                valid_paths = 0;
            } else {
                normalized_lengths[operand] = normal_length;
                for (character = 0; character < normal_length; character++) {
                    normalized[((operand * 80) + character)] = normal_buffer[character];
                }
            }
            resolved[operand] = (-1);
            for (file = 0; file < file_count; file++) {
                equal = 1;
                if ((active[file] == 0) || (path_lengths[file] != normal_length)) {
                    equal = 0;
                } else {
                    for (character = 0; character < normal_length; character++) {
                        if (paths[((file * 80) + character)] != normal_buffer[character]) {
                            equal = 0;
                        }
                    }
                }
                if (equal == 1) {
                    resolved[operand] = file;
                }
            }
        }
        for (file = 0; file < file_count; file++) {
            changed[file] = 0;
        }
        mutation = 0;
        next_generation = (generation + 1);
        if (valid_paths == 0) {
            output.push(String("ERR"));
            continue;
        }
        identity = (-1);
        if (operand_count > 0) {
            identity = resolved[0];
        }
        if (kind == 0) {
            collision = 0;
            if (normalized_lengths[0] == 1) {
                collision = 1;
            }
            if (identity < 0) {
                for (file = 0; file < file_count; file++) {
                    if (active[file] == 1) {
                        common = Math.min(normalized_lengths[0], path_lengths[file]);
                        equal = 1;
                        for (character = 0; character < common; character++) {
                            if (normalized[character] != paths[((file * 80) + character)]) {
                                equal = 0;
                            }
                        }
                        if (equal == 1) {
                            if ((normalized_lengths[0] < path_lengths[file]) && (paths[((file * 80) + common)] == 47)) {
                                collision = 1;
                            }
                            if ((path_lengths[file] < normalized_lengths[0]) && (normalized[common] == 47)) {
                                collision = 1;
                            }
                        }
                    }
                }
            }
            if (collision == 1) {
                output.push(String("COLLISION"));
            } else {
                if ((identity < 0) && (file_count == 12)) {
                    output.push(String("FULL"));
                } else {
                    if ((identity >= 0) && (contents[identity] == argument)) {
                        output.push(String("NOOP"));
                        output.push(String(identity));
                    } else {
                        if (identity < 0) {
                            identity = file_count;
                            file_count += 1;
                            active[identity] = 1;
                            path_lengths[identity] = normalized_lengths[0];
                            for (character = 0; character < normalized_lengths[0]; character++) {
                                paths[((identity * 80) + character)] = normalized[character];
                            }
                        }
                        contents[identity] = argument;
                        own_generations[identity] = next_generation;
                        changed[identity] = 1;
                        mutation = 1;
                        output.push(String("PUT"));
                        output.push(String(identity));
                    }
                }
            }
        } else {
            if (kind == 1) {
                if (identity < 0) {
                    output.push(String("MISS"));
                } else {
                    changed[identity] = 1;
                    for (file = 0; file < file_count; file++) {
                        if (edges[((file * 12) + identity)] == 1) {
                            changed[file] = 1;
                            own_generations[file] = next_generation;
                        }
                        edges[((file * 12) + identity)] = 0;
                        edges[((identity * 12) + file)] = 0;
                    }
                    active[identity] = 0;
                    mutation = 1;
                    output.push(String("REMOVE"));
                    output.push(String(identity));
                }
            } else {
                if ((kind == 2) || (kind == 3)) {
                    dependency = resolved[1];
                    if ((identity < 0) || (dependency < 0)) {
                        output.push(String("MISS"));
                    } else {
                        desired = 0;
                        if (kind == 2) {
                            desired = 1;
                        }
                        if (edges[((identity * 12) + dependency)] == desired) {
                            output.push(String("NOOP"));
                        } else {
                            edges[((identity * 12) + dependency)] = desired;
                            own_generations[identity] = next_generation;
                            changed[identity] = 1;
                            mutation = 1;
                            output.push(String("EDGE"));
                        }
                        output.push(String(identity));
                        output.push(String(dependency));
                    }
                } else {
                    if (kind == 4) {
                        equal = 1;
                        if (alias_lengths[argument] != normalized_lengths[0]) {
                            equal = 0;
                        } else {
                            for (character = 0; character < normalized_lengths[0]; character++) {
                                if (aliases[((argument * 80) + character)] != normalized[character]) {
                                    equal = 0;
                                }
                            }
                        }
                        if (equal == 1) {
                            output.push(String("NOOP"));
                        } else {
                            alias_lengths[argument] = normalized_lengths[0];
                            for (character = 0; character < normalized_lengths[0]; character++) {
                                aliases[((argument * 80) + character)] = normalized[character];
                            }
                            mutation = 1;
                            output.push(String("ALIAS"));
                        }
                        output.push(String(argument));
                    } else {
                        if (kind == 5) {
                            hit = (-1);
                            for (slot = 0; slot < 4; slot++) {
                                equal = 1;
                                if (cache_lengths[slot] != normalized_lengths[0]) {
                                    equal = 0;
                                } else {
                                    for (character = 0; character < normalized_lengths[0]; character++) {
                                        if (cache_paths[((slot * 80) + character)] != normalized[character]) {
                                            equal = 0;
                                        }
                                    }
                                }
                                if (equal == 1) {
                                    hit = slot;
                                }
                            }
                            lookup_serial += 1;
                            output.push(String("LOOK"));
                            if (hit >= 0) {
                                output.push(String(cache_ids[hit]));
                                output.push(String("HIT"));
                            } else {
                                output.push(String(identity));
                                output.push(String("MISS"));
                                for (slot = 0; slot < 4; slot++) {
                                    if ((cache_lengths[slot] == 0) && (hit < 0)) {
                                        hit = slot;
                                    }
                                }
                                if (hit < 0) {
                                    hit = 0;
                                    for (slot = 0; slot < 4; slot++) {
                                        if (cache_ages[slot] < cache_ages[hit]) {
                                            hit = slot;
                                        }
                                    }
                                }
                                cache_lengths[hit] = normalized_lengths[0];
                                cache_ids[hit] = identity;
                                for (character = 0; character < normalized_lengths[0]; character++) {
                                    cache_paths[((hit * 80) + character)] = normalized[character];
                                }
                            }
                            cache_ages[hit] = lookup_serial;
                        } else {
                            if (kind == 6) {
                                count = 0;
                                for (file = 0; file < file_count; file++) {
                                    visited[file] = 0;
                                    if ((active[file] == 1) && (dirty_since[file] > 0)) {
                                        count += 1;
                                    }
                                }
                                output.push(String("DIRTY"));
                                output.push(String(count));
                                for (step = 0; step < count; step++) {
                                    selected = (-1);
                                    for (candidate = 0; candidate < file_count; candidate++) {
                                        if ((active[candidate] == 1) && (dirty_since[candidate] > 0) && (visited[candidate] == 0)) {
                                            if (selected < 0) {
                                                selected = candidate;
                                            } else {
                                                less = 0;
                                                equal_prefix = 1;
                                                common = Math.min(path_lengths[candidate], path_lengths[selected]);
                                                for (character = 0; character < common; character++) {
                                                    if ((equal_prefix == 1) && (paths[((candidate * 80) + character)] != paths[((selected * 80) + character)])) {
                                                        if (paths[((candidate * 80) + character)] < paths[((selected * 80) + character)]) {
                                                            less = 1;
                                                        }
                                                        equal_prefix = 0;
                                                    }
                                                }
                                                if ((equal_prefix == 1) && (path_lengths[candidate] < path_lengths[selected])) {
                                                    less = 1;
                                                }
                                                if ((dirty_since[candidate] < dirty_since[selected]) || ((dirty_since[candidate] == dirty_since[selected]) && (less == 1))) {
                                                    selected = candidate;
                                                }
                                            }
                                        }
                                    }
                                    visited[selected] = 1;
                                    output.push(String(selected));
                                    output.push(String(dirty_since[selected]));
                                    output.push(String(own_generations[selected]));
                                    output.push("");
                                    for (character = 0; character < path_lengths[selected]; character++) {
                                        output[output.length - 1] += String.fromCharCode(paths[((selected * 80) + character)]);
                                    }
                                }
                            } else {
                                if (kind == 7) {
                                    if (identity < 0) {
                                        output.push(String("MISS"));
                                    } else {
                                        for (file = 0; file < file_count; file++) {
                                            reachable[file] = 0;
                                            completed[file] = 0;
                                        }
                                        reachable[identity] = 1;
                                        for (propagation = 0; propagation < file_count; propagation++) {
                                            for (owner = 0; owner < file_count; owner++) {
                                                for (dependency = 0; dependency < file_count; dependency++) {
                                                    if ((reachable[owner] == 1) && (edges[((owner * 12) + dependency)] == 1)) {
                                                        reachable[dependency] = 1;
                                                    }
                                                }
                                            }
                                        }
                                        count = 0;
                                        for (file = 0; file < file_count; file++) {
                                            count += reachable[file];
                                        }
                                        cycle = 0;
                                        order_count = 0;
                                        for (step = 0; step < count; step++) {
                                            selected = (-1);
                                            for (candidate = 0; candidate < file_count; candidate++) {
                                                if ((reachable[candidate] == 1) && (completed[candidate] == 0)) {
                                                    ready = 1;
                                                    for (dependency = 0; dependency < file_count; dependency++) {
                                                        if ((edges[((candidate * 12) + dependency)] == 1) && (completed[dependency] == 0)) {
                                                            ready = 0;
                                                        }
                                                    }
                                                    if (ready == 1) {
                                                        if (selected < 0) {
                                                            selected = candidate;
                                                        } else {
                                                            less = 0;
                                                            equal_prefix = 1;
                                                            common = Math.min(path_lengths[candidate], path_lengths[selected]);
                                                            for (character = 0; character < common; character++) {
                                                                if ((equal_prefix == 1) && (paths[((candidate * 80) + character)] != paths[((selected * 80) + character)])) {
                                                                    if (paths[((candidate * 80) + character)] < paths[((selected * 80) + character)]) {
                                                                        less = 1;
                                                                    }
                                                                    equal_prefix = 0;
                                                                }
                                                            }
                                                            if ((equal_prefix == 1) && (path_lengths[candidate] < path_lengths[selected])) {
                                                                less = 1;
                                                            }
                                                            if (less == 1) {
                                                                selected = candidate;
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                            if (selected < 0) {
                                                cycle = 1;
                                                break;
                                            }
                                            ordering[order_count] = selected;
                                            order_count += 1;
                                            completed[selected] = 1;
                                        }
                                        if (cycle == 1) {
                                            output.push(String("CYCLE"));
                                        } else {
                                            count = 0;
                                            for (step = 0; step < order_count; step++) {
                                                if (dirty_since[ordering[step]] > 0) {
                                                    count += 1;
                                                }
                                            }
                                            output.push(String("BUILD"));
                                            output.push(String(count));
                                            for (step = 0; step < order_count; step++) {
                                                file = ordering[step];
                                                if (dirty_since[file] > 0) {
                                                    for (dependency = 0; dependency < file_count; dependency++) {
                                                        reachable[dependency] = 0;
                                                    }
                                                    reachable[file] = 1;
                                                    for (propagation = 0; propagation < file_count; propagation++) {
                                                        for (owner = 0; owner < file_count; owner++) {
                                                            for (dependency = 0; dependency < file_count; dependency++) {
                                                                if ((reachable[owner] == 1) && (edges[((owner * 12) + dependency)] == 1)) {
                                                                    reachable[dependency] = 1;
                                                                }
                                                            }
                                                        }
                                                    }
                                                    total = 0;
                                                    for (dependency = 0; dependency < file_count; dependency++) {
                                                        if (reachable[dependency] == 1) {
                                                            total += contents[dependency];
                                                        }
                                                    }
                                                    build_serial += 1;
                                                    built_at[file] = build_serial;
                                                    cached_totals[file] = total;
                                                    dirty_since[file] = 0;
                                                    output.push(String(file));
                                                    output.push(String(build_serial));
                                                    output.push(String(total));
                                                }
                                            }
                                            output.push(String("TOTAL"));
                                            output.push(String(cached_totals[identity]));
                                        }
                                    }
                                } else {
                                    if (kind == 8) {
                                        count = 0;
                                        for (file = 0; file < file_count; file++) {
                                            if (active[file] == 1) {
                                                count += 1;
                                            }
                                        }
                                        output.push(String("STATE"));
                                        output.push(String(generation));
                                        output.push(String(build_serial));
                                        output.push(String(count));
                                        for (file = 0; file < file_count; file++) {
                                            if (active[file] == 1) {
                                                output.push(String(file));
                                                output.push("");
                                                for (character = 0; character < path_lengths[file]; character++) {
                                                    output[output.length - 1] += String.fromCharCode(paths[((file * 80) + character)]);
                                                }
                                                output.push(String(contents[file]));
                                                output.push(String(own_generations[file]));
                                                output.push(String(dirty_since[file]));
                                                output.push(String(built_at[file]));
                                                output.push(String(cached_totals[file]));
                                                count = 0;
                                                for (dependency = 0; dependency < file_count; dependency++) {
                                                    count += edges[((file * 12) + dependency)];
                                                }
                                                output.push(String(count));
                                                for (dependency = 0; dependency < file_count; dependency++) {
                                                    if (edges[((file * 12) + dependency)] == 1) {
                                                        output.push(String(dependency));
                                                    }
                                                }
                                            }
                                        }
                                        count = 0;
                                        for (alias = 0; alias < 4; alias++) {
                                            if (alias_lengths[alias] > 0) {
                                                count += 1;
                                            }
                                        }
                                        output.push(String("ALIASES"));
                                        output.push(String(count));
                                        for (alias = 0; alias < 4; alias++) {
                                            if (alias_lengths[alias] > 0) {
                                                output.push(String(alias));
                                                output.push("");
                                                for (character = 0; character < alias_lengths[alias]; character++) {
                                                    output[output.length - 1] += String.fromCharCode(aliases[((alias * 80) + character)]);
                                                }
                                            }
                                        }
                                        count = 0;
                                        for (slot = 0; slot < 4; slot++) {
                                            if (cache_lengths[slot] > 0) {
                                                count += 1;
                                            }
                                        }
                                        output.push(String("CACHE"));
                                        output.push(String(count));
                                        oldest = 0;
                                        for (step = 0; step < count; step++) {
                                            selected_slot = (-1);
                                            for (slot = 0; slot < 4; slot++) {
                                                if ((cache_lengths[slot] > 0) && (cache_ages[slot] > oldest)) {
                                                    if ((selected_slot < 0) || (cache_ages[slot] < cache_ages[selected_slot])) {
                                                        selected_slot = slot;
                                                    }
                                                }
                                            }
                                            oldest = cache_ages[selected_slot];
                                            output.push("");
                                            for (character = 0; character < cache_lengths[selected_slot]; character++) {
                                                output[output.length - 1] += String.fromCharCode(cache_paths[((selected_slot * 80) + character)]);
                                            }
                                            output.push(String(cache_ids[selected_slot]));
                                        }
                                    } else {
                                        if (kind == 9) {
                                            if (identity >= 0) {
                                                same = 1;
                                                if (normalized_lengths[0] != normalized_lengths[1]) {
                                                    same = 0;
                                                } else {
                                                    for (character = 0; character < normalized_lengths[0]; character++) {
                                                        if (normalized[character] != normalized[(80 + character)]) {
                                                            same = 0;
                                                        }
                                                    }
                                                }
                                                collision = 0;
                                                if (normalized_lengths[1] == 1) {
                                                    collision = 1;
                                                }
                                                for (file = 0; file < file_count; file++) {
                                                    if ((active[file] == 1) && (file != identity)) {
                                                        common = Math.min(normalized_lengths[1], path_lengths[file]);
                                                        equal = 1;
                                                        for (character = 0; character < common; character++) {
                                                            if (normalized[(80 + character)] != paths[((file * 80) + character)]) {
                                                                equal = 0;
                                                            }
                                                        }
                                                        if (equal == 1) {
                                                            if (normalized_lengths[1] == path_lengths[file]) {
                                                                collision = 1;
                                                            } else {
                                                                if (normalized_lengths[1] < path_lengths[file]) {
                                                                    if (paths[((file * 80) + common)] == 47) {
                                                                        collision = 1;
                                                                    }
                                                                } else {
                                                                    if (normalized[(80 + common)] == 47) {
                                                                        collision = 1;
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                                if (same == 1) {
                                                    output.push(String("NOOP"));
                                                    output.push(String(identity));
                                                } else {
                                                    if (collision == 1) {
                                                        output.push(String("COLLISION"));
                                                    } else {
                                                        path_lengths[identity] = normalized_lengths[1];
                                                        for (character = 0; character < normalized_lengths[1]; character++) {
                                                            paths[((identity * 80) + character)] = normalized[(80 + character)];
                                                        }
                                                        own_generations[identity] = next_generation;
                                                        changed[identity] = 1;
                                                        mutation = 1;
                                                        output.push(String("RENAMED"));
                                                        output.push(String(identity));
                                                    }
                                                }
                                            } else {
                                                move_count = 0;
                                                for (file = 0; file < file_count; file++) {
                                                    moving[file] = 0;
                                                    if ((active[file] == 1) && (path_lengths[file] > normalized_lengths[0])) {
                                                        inside = 1;
                                                        for (character = 0; character < normalized_lengths[0]; character++) {
                                                            if (paths[((file * 80) + character)] != normalized[character]) {
                                                                inside = 0;
                                                            }
                                                        }
                                                        if (paths[((file * 80) + normalized_lengths[0])] != 47) {
                                                            inside = 0;
                                                        }
                                                        if (inside == 1) {
                                                            moving[file] = 1;
                                                            move_count += 1;
                                                        }
                                                    }
                                                }
                                                same = 1;
                                                descendant = 0;
                                                if (normalized_lengths[0] != normalized_lengths[1]) {
                                                    same = 0;
                                                }
                                                for (character = 0; character < Math.min(normalized_lengths[0], normalized_lengths[1]); character++) {
                                                    if (normalized[character] != normalized[(80 + character)]) {
                                                        same = 0;
                                                    }
                                                }
                                                if (normalized_lengths[1] > normalized_lengths[0]) {
                                                    descendant = 1;
                                                    for (character = 0; character < normalized_lengths[0]; character++) {
                                                        if (normalized[character] != normalized[(80 + character)]) {
                                                            descendant = 0;
                                                        }
                                                    }
                                                    if (normalized[(80 + normalized_lengths[0])] != 47) {
                                                        descendant = 0;
                                                    }
                                                }
                                                if ((normalized_lengths[0] == 1) || (normalized_lengths[1] == 1)) {
                                                    output.push(String("ROOT"));
                                                } else {
                                                    if (move_count == 0) {
                                                        output.push(String("MISS"));
                                                    } else {
                                                        if (same == 1) {
                                                            output.push(String("SAME"));
                                                        } else {
                                                            if (descendant == 1) {
                                                                output.push(String("CYCLE"));
                                                            } else {
                                                                too_long = 0;
                                                                for (file = 0; file < file_count; file++) {
                                                                    candidate_lengths[file] = path_lengths[file];
                                                                    if (moving[file] == 1) {
                                                                        candidate_lengths[file] = ((normalized_lengths[1] + path_lengths[file]) - normalized_lengths[0]);
                                                                    }
                                                                    if (candidate_lengths[file] > 64) {
                                                                        too_long = 1;
                                                                    } else {
                                                                        for (character = 0; character < candidate_lengths[file]; character++) {
                                                                            if (moving[file] == 0) {
                                                                                candidate_paths[((file * 80) + character)] = paths[((file * 80) + character)];
                                                                            } else {
                                                                                if (character < normalized_lengths[1]) {
                                                                                    candidate_paths[((file * 80) + character)] = normalized[(80 + character)];
                                                                                } else {
                                                                                    candidate_paths[((file * 80) + character)] = paths[((((file * 80) + character) - normalized_lengths[1]) + normalized_lengths[0])];
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                for (alias = 0; alias < 4; alias++) {
                                                                    inside = 1;
                                                                    if (alias_lengths[alias] < normalized_lengths[0]) {
                                                                        inside = 0;
                                                                    } else {
                                                                        for (character = 0; character < normalized_lengths[0]; character++) {
                                                                            if (aliases[((alias * 80) + character)] != normalized[character]) {
                                                                                inside = 0;
                                                                            }
                                                                        }
                                                                        if ((alias_lengths[alias] > normalized_lengths[0]) && (aliases[((alias * 80) + normalized_lengths[0])] != 47)) {
                                                                            inside = 0;
                                                                        }
                                                                    }
                                                                    candidate_alias_lengths[alias] = alias_lengths[alias];
                                                                    if (inside == 1) {
                                                                        candidate_alias_lengths[alias] = ((normalized_lengths[1] + alias_lengths[alias]) - normalized_lengths[0]);
                                                                    }
                                                                    if (candidate_alias_lengths[alias] > 64) {
                                                                        too_long = 1;
                                                                    } else {
                                                                        for (character = 0; character < candidate_alias_lengths[alias]; character++) {
                                                                            if (inside == 0) {
                                                                                candidate_aliases[((alias * 80) + character)] = aliases[((alias * 80) + character)];
                                                                            } else {
                                                                                if (character < normalized_lengths[1]) {
                                                                                    candidate_aliases[((alias * 80) + character)] = normalized[(80 + character)];
                                                                                } else {
                                                                                    candidate_aliases[((alias * 80) + character)] = aliases[((((alias * 80) + character) - normalized_lengths[1]) + normalized_lengths[0])];
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                collision = 0;
                                                                if (too_long == 0) {
                                                                    for (file = 0; file < file_count; file++) {
                                                                        if (active[file] == 1) {
                                                                            for (other = (file + 1); other < file_count; other++) {
                                                                                if (active[other] == 1) {
                                                                                    common = Math.min(candidate_lengths[file], candidate_lengths[other]);
                                                                                    equal = 1;
                                                                                    for (character = 0; character < common; character++) {
                                                                                        if (candidate_paths[((file * 80) + character)] != candidate_paths[((other * 80) + character)]) {
                                                                                            equal = 0;
                                                                                        }
                                                                                    }
                                                                                    if (equal == 1) {
                                                                                        if (candidate_lengths[file] == candidate_lengths[other]) {
                                                                                            collision = 1;
                                                                                        } else {
                                                                                            if (candidate_lengths[file] < candidate_lengths[other]) {
                                                                                                if (candidate_paths[((other * 80) + common)] == 47) {
                                                                                                    collision = 1;
                                                                                                }
                                                                                            } else {
                                                                                                if (candidate_paths[((file * 80) + common)] == 47) {
                                                                                                    collision = 1;
                                                                                                }
                                                                                            }
                                                                                        }
                                                                                    }
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                if (too_long == 1) {
                                                                    output.push(String("LONG"));
                                                                } else {
                                                                    if (collision == 1) {
                                                                        output.push(String("COLLISION"));
                                                                    } else {
                                                                        for (file = 0; file < file_count; file++) {
                                                                            if (moving[file] == 1) {
                                                                                path_lengths[file] = candidate_lengths[file];
                                                                                for (character = 0; character < path_lengths[file]; character++) {
                                                                                    paths[((file * 80) + character)] = candidate_paths[((file * 80) + character)];
                                                                                }
                                                                                own_generations[file] = next_generation;
                                                                                changed[file] = 1;
                                                                            }
                                                                        }
                                                                        for (alias = 0; alias < 4; alias++) {
                                                                            alias_lengths[alias] = candidate_alias_lengths[alias];
                                                                            for (character = 0; character < alias_lengths[alias]; character++) {
                                                                                aliases[((alias * 80) + character)] = candidate_aliases[((alias * 80) + character)];
                                                                            }
                                                                        }
                                                                        mutation = 1;
                                                                        output.push(String("MOVED"));
                                                                        output.push(String(move_count));
                                                                        for (file = 0; file < file_count; file++) {
                                                                            if (moving[file] == 1) {
                                                                                output.push(String(file));
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        if (mutation == 1) {
            generation = next_generation;
            for (propagation = 0; propagation < file_count; propagation++) {
                for (owner = 0; owner < file_count; owner++) {
                    for (dependency = 0; dependency < file_count; dependency++) {
                        if ((edges[((owner * 12) + dependency)] == 1) && (changed[dependency] == 1)) {
                            changed[owner] = 1;
                        }
                    }
                }
            }
            for (file = 0; file < file_count; file++) {
                if ((active[file] == 1) && (changed[file] == 1) && (dirty_since[file] == 0)) {
                    dirty_since[file] = generation;
                }
            }
            for (slot = 0; slot < 4; slot++) {
                cache_lengths[slot] = 0;
            }
        }
    }
    return output.join(" ");
}
