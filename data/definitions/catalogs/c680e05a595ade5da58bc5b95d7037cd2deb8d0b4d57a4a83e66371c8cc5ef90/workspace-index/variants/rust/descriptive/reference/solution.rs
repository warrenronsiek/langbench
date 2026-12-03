// Workspace index, legacy command protocol (one independent batch per line).
// First token: command count. Remaining records:
// 0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
// 4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
// The implementation below is the definition of existing behavior and receipts.
// Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let mut tokens: Vec<i64> = Vec::new();
    let mut token_starts: Vec<i64> = Vec::new();
    let mut token_lengths: Vec<i64> = Vec::new();
    let mut characters: Vec<i64> = Vec::new();
    for part in line.split_whitespace() {
        tokens.push(part.parse::<i64>().unwrap_or(0));
        token_starts.push(characters.len() as i64); token_lengths.push(part.len() as i64);
        characters.extend(part.bytes().map(|byte| byte as i64));
    }
    let mut alias: i64 = 0;
    let mut argument: i64 = 0;
    let mut build_serial: i64 = 0;
    let mut candidate: i64 = 0;
    let mut character: i64 = 0;
    let mut collision: i64 = 0;
    let mut command_count: i64 = 0;
    let mut command_index: i64 = 0;
    let mut common: i64 = 0;
    let mut component_count: i64 = 0;
    let mut component_length: i64 = 0;
    let mut component_start: i64 = 0;
    let mut count: i64 = 0;
    let mut cursor: i64 = 0;
    let mut cycle: i64 = 0;
    let mut dependency: i64 = 0;
    let mut descendant: i64 = 0;
    let mut desired: i64 = 0;
    let mut equal: i64 = 0;
    let mut equal_prefix: i64 = 0;
    let mut expanded_length: i64 = 0;
    let mut file: i64 = 0;
    let mut file_count: i64 = 0;
    let mut generation: i64 = 0;
    let mut hit: i64 = 0;
    let mut identity: i64 = 0;
    let mut inside: i64 = 0;
    let mut kind: i64 = 0;
    let mut less: i64 = 0;
    let mut lookup_serial: i64 = 0;
    let mut move_count: i64 = 0;
    let mut mutation: i64 = 0;
    let mut next_generation: i64 = 0;
    let mut normal_length: i64 = 0;
    let mut oldest: i64 = 0;
    let mut operand: i64 = 0;
    let mut operand_count: i64 = 0;
    let mut order_count: i64 = 0;
    let mut other: i64 = 0;
    let mut owner: i64 = 0;
    let mut propagation: i64 = 0;
    let mut raw_cursor: i64 = 0;
    let mut raw_length: i64 = 0;
    let mut raw_start: i64 = 0;
    let mut ready: i64 = 0;
    let mut same: i64 = 0;
    let mut scan: i64 = 0;
    let mut selected: i64 = 0;
    let mut selected_slot: i64 = 0;
    let mut slot: i64 = 0;
    let mut step: i64 = 0;
    let mut token: i64 = 0;
    let mut too_long: i64 = 0;
    let mut total: i64 = 0;
    let mut valid_paths: i64 = 0;
    let mut active: Vec<i64> = vec![0; 12];
    let mut paths: Vec<i64> = vec![0; 960];
    let mut path_lengths: Vec<i64> = vec![0; 12];
    let mut contents: Vec<i64> = vec![0; 12];
    let mut own_generations: Vec<i64> = vec![0; 12];
    let mut dirty_since: Vec<i64> = vec![0; 12];
    let mut built_at: Vec<i64> = vec![0; 12];
    let mut cached_totals: Vec<i64> = vec![0; 12];
    let mut edges: Vec<i64> = vec![0; 144];
    let mut aliases: Vec<i64> = vec![0; 320];
    let mut alias_lengths: Vec<i64> = vec![0; 4];
    let mut cache_paths: Vec<i64> = vec![0; 320];
    let mut cache_lengths: Vec<i64> = vec![0; 4];
    let mut cache_ids: Vec<i64> = vec![0; 4];
    let mut cache_ages: Vec<i64> = vec![0; 4];
    let mut changed: Vec<i64> = vec![0; 12];
    let mut operand_tokens: Vec<i64> = vec![0; 2];
    let mut normalized: Vec<i64> = vec![0; 160];
    let mut normalized_lengths: Vec<i64> = vec![0; 2];
    let mut resolved: Vec<i64> = vec![0; 2];
    let mut expanded: Vec<i64> = vec![0; 192];
    let mut normal_buffer: Vec<i64> = vec![0; 192];
    let mut component_starts: Vec<i64> = vec![0; 96];
    let mut reachable: Vec<i64> = vec![0; 12];
    let mut completed: Vec<i64> = vec![0; 12];
    let mut ordering: Vec<i64> = vec![0; 12];
    let mut visited: Vec<i64> = vec![0; 12];
    let mut candidate_paths: Vec<i64> = vec![0; 960];
    let mut candidate_lengths: Vec<i64> = vec![0; 12];
    let mut moving: Vec<i64> = vec![0; 12];
    let mut candidate_aliases: Vec<i64> = vec![0; 320];
    let mut candidate_alias_lengths: Vec<i64> = vec![0; 4];
    command_count = tokens[(0) as usize];
    cursor = 1;
    generation = 0;
    build_serial = 0;
    file_count = 0;
    lookup_serial = 0;
    for command_index in 0..command_count {
        kind = tokens[(cursor) as usize];
        cursor += 1;
        operand_count = 0;
        argument = 0;
        if (kind == 0) {
            operand_tokens[(0) as usize] = cursor;
            argument = tokens[((cursor + 1)) as usize];
            operand_count = 1;
            cursor += 2;
        } else {
            if ((kind == 1) || (kind == 5) || (kind == 7)) {
                operand_tokens[(0) as usize] = cursor;
                operand_count = 1;
                cursor += 1;
            } else {
                if ((kind == 2) || (kind == 3) || (kind == 9)) {
                    operand_tokens[(0) as usize] = cursor;
                    operand_tokens[(1) as usize] = (cursor + 1);
                    operand_count = 2;
                    cursor += 2;
                } else {
                    if (kind == 4) {
                        argument = tokens[(cursor) as usize];
                        operand_tokens[(0) as usize] = (cursor + 1);
                        operand_count = 1;
                        cursor += 2;
                    }
                }
            }
        }
        valid_paths = 1;
        for operand in 0..operand_count {
            token = operand_tokens[(operand) as usize];
            raw_start = token_starts[(token) as usize];
            raw_length = token_lengths[(token) as usize];
            expanded_length = 0;
            raw_cursor = 0;
            if (characters[(raw_start) as usize] == 64) {
                alias = (characters[((raw_start + 1)) as usize] - 48);
                if (alias_lengths[(alias) as usize] == 0) {
                    valid_paths = 0;
                } else {
                    for character in 0..alias_lengths[(alias) as usize] {
                        expanded[(expanded_length) as usize] = aliases[(((alias * 80) + character)) as usize];
                        expanded_length += 1;
                    }
                }
                raw_cursor = 2;
            }
            for character in raw_cursor..raw_length {
                expanded[(expanded_length) as usize] = characters[((raw_start + character)) as usize];
                expanded_length += 1;
            }
            normal_length = 1;
            normal_buffer[(0) as usize] = 47;
            component_count = 0;
            scan = 0;
            while (scan < expanded_length) {
                if (expanded[(scan) as usize] == 47) {
                    scan += 1;
                    continue;
                }
                component_start = scan;
                while ((scan < expanded_length) && (expanded[(scan) as usize] != 47)) {
                    scan += 1;
                }
                component_length = (scan - component_start);
                if ((component_length == 1) && (expanded[(component_start) as usize] == 46)) {
                    continue;
                }
                if ((component_length == 2) && (expanded[(component_start) as usize] == 46) && (expanded[((component_start + 1)) as usize] == 46)) {
                    if (component_count > 0) {
                        component_count -= 1;
                        normal_length = component_starts[(component_count) as usize];
                    }
                    continue;
                }
                component_starts[(component_count) as usize] = normal_length;
                component_count += 1;
                if (normal_length > 1) {
                    normal_buffer[(normal_length) as usize] = 47;
                    normal_length += 1;
                }
                for character in component_start..(component_start + component_length) {
                    normal_buffer[(normal_length) as usize] = expanded[(character) as usize];
                    normal_length += 1;
                }
            }
            if (normal_length > 64) {
                valid_paths = 0;
            } else {
                normalized_lengths[(operand) as usize] = normal_length;
                for character in 0..normal_length {
                    normalized[(((operand * 80) + character)) as usize] = normal_buffer[(character) as usize];
                }
            }
            resolved[(operand) as usize] = (-1);
            for file in 0..file_count {
                equal = 1;
                if ((active[(file) as usize] == 0) || (path_lengths[(file) as usize] != normal_length)) {
                    equal = 0;
                } else {
                    for character in 0..normal_length {
                        if (paths[(((file * 80) + character)) as usize] != normal_buffer[(character) as usize]) {
                            equal = 0;
                        }
                    }
                }
                if (equal == 1) {
                    resolved[(operand) as usize] = file;
                }
            }
        }
        for file in 0..file_count {
            changed[(file) as usize] = 0;
        }
        mutation = 0;
        next_generation = (generation + 1);
        if (valid_paths == 0) {
            output.push(("ERR").to_string());
            continue;
        }
        identity = (-1);
        if (operand_count > 0) {
            identity = resolved[(0) as usize];
        }
        if (kind == 0) {
            collision = 0;
            if (normalized_lengths[(0) as usize] == 1) {
                collision = 1;
            }
            if (identity < 0) {
                for file in 0..file_count {
                    if (active[(file) as usize] == 1) {
                        common = (normalized_lengths[(0) as usize]).min(path_lengths[(file) as usize]);
                        equal = 1;
                        for character in 0..common {
                            if (normalized[(character) as usize] != paths[(((file * 80) + character)) as usize]) {
                                equal = 0;
                            }
                        }
                        if (equal == 1) {
                            if ((normalized_lengths[(0) as usize] < path_lengths[(file) as usize]) && (paths[(((file * 80) + common)) as usize] == 47)) {
                                collision = 1;
                            }
                            if ((path_lengths[(file) as usize] < normalized_lengths[(0) as usize]) && (normalized[(common) as usize] == 47)) {
                                collision = 1;
                            }
                        }
                    }
                }
            }
            if (collision == 1) {
                output.push(("COLLISION").to_string());
            } else {
                if ((identity < 0) && (file_count == 12)) {
                    output.push(("FULL").to_string());
                } else {
                    if ((identity >= 0) && (contents[(identity) as usize] == argument)) {
                        output.push(("NOOP").to_string());
                        output.push((identity).to_string());
                    } else {
                        if (identity < 0) {
                            identity = file_count;
                            file_count += 1;
                            active[(identity) as usize] = 1;
                            path_lengths[(identity) as usize] = normalized_lengths[(0) as usize];
                            for character in 0..normalized_lengths[(0) as usize] {
                                paths[(((identity * 80) + character)) as usize] = normalized[(character) as usize];
                            }
                        }
                        contents[(identity) as usize] = argument;
                        own_generations[(identity) as usize] = next_generation;
                        changed[(identity) as usize] = 1;
                        mutation = 1;
                        output.push(("PUT").to_string());
                        output.push((identity).to_string());
                    }
                }
            }
        } else {
            if (kind == 1) {
                if (identity < 0) {
                    output.push(("MISS").to_string());
                } else {
                    changed[(identity) as usize] = 1;
                    for file in 0..file_count {
                        if (edges[(((file * 12) + identity)) as usize] == 1) {
                            changed[(file) as usize] = 1;
                            own_generations[(file) as usize] = next_generation;
                        }
                        edges[(((file * 12) + identity)) as usize] = 0;
                        edges[(((identity * 12) + file)) as usize] = 0;
                    }
                    active[(identity) as usize] = 0;
                    mutation = 1;
                    output.push(("REMOVE").to_string());
                    output.push((identity).to_string());
                }
            } else {
                if ((kind == 2) || (kind == 3)) {
                    dependency = resolved[(1) as usize];
                    if ((identity < 0) || (dependency < 0)) {
                        output.push(("MISS").to_string());
                    } else {
                        desired = 0;
                        if (kind == 2) {
                            desired = 1;
                        }
                        if (edges[(((identity * 12) + dependency)) as usize] == desired) {
                            output.push(("NOOP").to_string());
                        } else {
                            edges[(((identity * 12) + dependency)) as usize] = desired;
                            own_generations[(identity) as usize] = next_generation;
                            changed[(identity) as usize] = 1;
                            mutation = 1;
                            output.push(("EDGE").to_string());
                        }
                        output.push((identity).to_string());
                        output.push((dependency).to_string());
                    }
                } else {
                    if (kind == 4) {
                        equal = 1;
                        if (alias_lengths[(argument) as usize] != normalized_lengths[(0) as usize]) {
                            equal = 0;
                        } else {
                            for character in 0..normalized_lengths[(0) as usize] {
                                if (aliases[(((argument * 80) + character)) as usize] != normalized[(character) as usize]) {
                                    equal = 0;
                                }
                            }
                        }
                        if (equal == 1) {
                            output.push(("NOOP").to_string());
                        } else {
                            alias_lengths[(argument) as usize] = normalized_lengths[(0) as usize];
                            for character in 0..normalized_lengths[(0) as usize] {
                                aliases[(((argument * 80) + character)) as usize] = normalized[(character) as usize];
                            }
                            mutation = 1;
                            output.push(("ALIAS").to_string());
                        }
                        output.push((argument).to_string());
                    } else {
                        if (kind == 5) {
                            hit = (-1);
                            for slot in 0..4 {
                                equal = 1;
                                if (cache_lengths[(slot) as usize] != normalized_lengths[(0) as usize]) {
                                    equal = 0;
                                } else {
                                    for character in 0..normalized_lengths[(0) as usize] {
                                        if (cache_paths[(((slot * 80) + character)) as usize] != normalized[(character) as usize]) {
                                            equal = 0;
                                        }
                                    }
                                }
                                if (equal == 1) {
                                    hit = slot;
                                }
                            }
                            lookup_serial += 1;
                            output.push(("LOOK").to_string());
                            if (hit >= 0) {
                                output.push((cache_ids[(hit) as usize]).to_string());
                                output.push(("HIT").to_string());
                            } else {
                                output.push((identity).to_string());
                                output.push(("MISS").to_string());
                                for slot in 0..4 {
                                    if ((cache_lengths[(slot) as usize] == 0) && (hit < 0)) {
                                        hit = slot;
                                    }
                                }
                                if (hit < 0) {
                                    hit = 0;
                                    for slot in 0..4 {
                                        if (cache_ages[(slot) as usize] < cache_ages[(hit) as usize]) {
                                            hit = slot;
                                        }
                                    }
                                }
                                cache_lengths[(hit) as usize] = normalized_lengths[(0) as usize];
                                cache_ids[(hit) as usize] = identity;
                                for character in 0..normalized_lengths[(0) as usize] {
                                    cache_paths[(((hit * 80) + character)) as usize] = normalized[(character) as usize];
                                }
                            }
                            cache_ages[(hit) as usize] = lookup_serial;
                        } else {
                            if (kind == 6) {
                                count = 0;
                                for file in 0..file_count {
                                    visited[(file) as usize] = 0;
                                    if ((active[(file) as usize] == 1) && (dirty_since[(file) as usize] > 0)) {
                                        count += 1;
                                    }
                                }
                                output.push(("DIRTY").to_string());
                                output.push((count).to_string());
                                for step in 0..count {
                                    selected = (-1);
                                    for candidate in 0..file_count {
                                        if ((active[(candidate) as usize] == 1) && (dirty_since[(candidate) as usize] > 0) && (visited[(candidate) as usize] == 0)) {
                                            if (selected < 0) {
                                                selected = candidate;
                                            } else {
                                                less = 0;
                                                equal_prefix = 1;
                                                common = (path_lengths[(candidate) as usize]).min(path_lengths[(selected) as usize]);
                                                for character in 0..common {
                                                    if ((equal_prefix == 1) && (paths[(((candidate * 80) + character)) as usize] != paths[(((selected * 80) + character)) as usize])) {
                                                        if (paths[(((candidate * 80) + character)) as usize] < paths[(((selected * 80) + character)) as usize]) {
                                                            less = 1;
                                                        }
                                                        equal_prefix = 0;
                                                    }
                                                }
                                                if ((equal_prefix == 1) && (path_lengths[(candidate) as usize] < path_lengths[(selected) as usize])) {
                                                    less = 1;
                                                }
                                                if ((dirty_since[(candidate) as usize] < dirty_since[(selected) as usize]) || ((dirty_since[(candidate) as usize] == dirty_since[(selected) as usize]) && (less == 1))) {
                                                    selected = candidate;
                                                }
                                            }
                                        }
                                    }
                                    visited[(selected) as usize] = 1;
                                    output.push((selected).to_string());
                                    output.push((dirty_since[(selected) as usize]).to_string());
                                    output.push((own_generations[(selected) as usize]).to_string());
                                    output.push(String::new());
                                    for character in 0..path_lengths[(selected) as usize] {
                                        output.last_mut().unwrap().push(char::from_u32((paths[(((selected * 80) + character)) as usize]) as u32).unwrap());
                                    }
                                }
                            } else {
                                if (kind == 7) {
                                    if (identity < 0) {
                                        output.push(("MISS").to_string());
                                    } else {
                                        for file in 0..file_count {
                                            reachable[(file) as usize] = 0;
                                            completed[(file) as usize] = 0;
                                        }
                                        reachable[(identity) as usize] = 1;
                                        for propagation in 0..file_count {
                                            for owner in 0..file_count {
                                                for dependency in 0..file_count {
                                                    if ((reachable[(owner) as usize] == 1) && (edges[(((owner * 12) + dependency)) as usize] == 1)) {
                                                        reachable[(dependency) as usize] = 1;
                                                    }
                                                }
                                            }
                                        }
                                        count = 0;
                                        for file in 0..file_count {
                                            count += reachable[(file) as usize];
                                        }
                                        cycle = 0;
                                        order_count = 0;
                                        for step in 0..count {
                                            selected = (-1);
                                            for candidate in 0..file_count {
                                                if ((reachable[(candidate) as usize] == 1) && (completed[(candidate) as usize] == 0)) {
                                                    ready = 1;
                                                    for dependency in 0..file_count {
                                                        if ((edges[(((candidate * 12) + dependency)) as usize] == 1) && (completed[(dependency) as usize] == 0)) {
                                                            ready = 0;
                                                        }
                                                    }
                                                    if (ready == 1) {
                                                        if (selected < 0) {
                                                            selected = candidate;
                                                        } else {
                                                            less = 0;
                                                            equal_prefix = 1;
                                                            common = (path_lengths[(candidate) as usize]).min(path_lengths[(selected) as usize]);
                                                            for character in 0..common {
                                                                if ((equal_prefix == 1) && (paths[(((candidate * 80) + character)) as usize] != paths[(((selected * 80) + character)) as usize])) {
                                                                    if (paths[(((candidate * 80) + character)) as usize] < paths[(((selected * 80) + character)) as usize]) {
                                                                        less = 1;
                                                                    }
                                                                    equal_prefix = 0;
                                                                }
                                                            }
                                                            if ((equal_prefix == 1) && (path_lengths[(candidate) as usize] < path_lengths[(selected) as usize])) {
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
                                            ordering[(order_count) as usize] = selected;
                                            order_count += 1;
                                            completed[(selected) as usize] = 1;
                                        }
                                        if (cycle == 1) {
                                            output.push(("CYCLE").to_string());
                                        } else {
                                            count = 0;
                                            for step in 0..order_count {
                                                if (dirty_since[(ordering[(step) as usize]) as usize] > 0) {
                                                    count += 1;
                                                }
                                            }
                                            output.push(("BUILD").to_string());
                                            output.push((count).to_string());
                                            for step in 0..order_count {
                                                file = ordering[(step) as usize];
                                                if (dirty_since[(file) as usize] > 0) {
                                                    for dependency in 0..file_count {
                                                        reachable[(dependency) as usize] = 0;
                                                    }
                                                    reachable[(file) as usize] = 1;
                                                    for propagation in 0..file_count {
                                                        for owner in 0..file_count {
                                                            for dependency in 0..file_count {
                                                                if ((reachable[(owner) as usize] == 1) && (edges[(((owner * 12) + dependency)) as usize] == 1)) {
                                                                    reachable[(dependency) as usize] = 1;
                                                                }
                                                            }
                                                        }
                                                    }
                                                    total = 0;
                                                    for dependency in 0..file_count {
                                                        if (reachable[(dependency) as usize] == 1) {
                                                            total += contents[(dependency) as usize];
                                                        }
                                                    }
                                                    build_serial += 1;
                                                    built_at[(file) as usize] = build_serial;
                                                    cached_totals[(file) as usize] = total;
                                                    dirty_since[(file) as usize] = 0;
                                                    output.push((file).to_string());
                                                    output.push((build_serial).to_string());
                                                    output.push((total).to_string());
                                                }
                                            }
                                            output.push(("TOTAL").to_string());
                                            output.push((cached_totals[(identity) as usize]).to_string());
                                        }
                                    }
                                } else {
                                    if (kind == 8) {
                                        count = 0;
                                        for file in 0..file_count {
                                            if (active[(file) as usize] == 1) {
                                                count += 1;
                                            }
                                        }
                                        output.push(("STATE").to_string());
                                        output.push((generation).to_string());
                                        output.push((build_serial).to_string());
                                        output.push((count).to_string());
                                        for file in 0..file_count {
                                            if (active[(file) as usize] == 1) {
                                                output.push((file).to_string());
                                                output.push(String::new());
                                                for character in 0..path_lengths[(file) as usize] {
                                                    output.last_mut().unwrap().push(char::from_u32((paths[(((file * 80) + character)) as usize]) as u32).unwrap());
                                                }
                                                output.push((contents[(file) as usize]).to_string());
                                                output.push((own_generations[(file) as usize]).to_string());
                                                output.push((dirty_since[(file) as usize]).to_string());
                                                output.push((built_at[(file) as usize]).to_string());
                                                output.push((cached_totals[(file) as usize]).to_string());
                                                count = 0;
                                                for dependency in 0..file_count {
                                                    count += edges[(((file * 12) + dependency)) as usize];
                                                }
                                                output.push((count).to_string());
                                                for dependency in 0..file_count {
                                                    if (edges[(((file * 12) + dependency)) as usize] == 1) {
                                                        output.push((dependency).to_string());
                                                    }
                                                }
                                            }
                                        }
                                        count = 0;
                                        for alias in 0..4 {
                                            if (alias_lengths[(alias) as usize] > 0) {
                                                count += 1;
                                            }
                                        }
                                        output.push(("ALIASES").to_string());
                                        output.push((count).to_string());
                                        for alias in 0..4 {
                                            if (alias_lengths[(alias) as usize] > 0) {
                                                output.push((alias).to_string());
                                                output.push(String::new());
                                                for character in 0..alias_lengths[(alias) as usize] {
                                                    output.last_mut().unwrap().push(char::from_u32((aliases[(((alias * 80) + character)) as usize]) as u32).unwrap());
                                                }
                                            }
                                        }
                                        count = 0;
                                        for slot in 0..4 {
                                            if (cache_lengths[(slot) as usize] > 0) {
                                                count += 1;
                                            }
                                        }
                                        output.push(("CACHE").to_string());
                                        output.push((count).to_string());
                                        oldest = 0;
                                        for step in 0..count {
                                            selected_slot = (-1);
                                            for slot in 0..4 {
                                                if ((cache_lengths[(slot) as usize] > 0) && (cache_ages[(slot) as usize] > oldest)) {
                                                    if ((selected_slot < 0) || (cache_ages[(slot) as usize] < cache_ages[(selected_slot) as usize])) {
                                                        selected_slot = slot;
                                                    }
                                                }
                                            }
                                            oldest = cache_ages[(selected_slot) as usize];
                                            output.push(String::new());
                                            for character in 0..cache_lengths[(selected_slot) as usize] {
                                                output.last_mut().unwrap().push(char::from_u32((cache_paths[(((selected_slot * 80) + character)) as usize]) as u32).unwrap());
                                            }
                                            output.push((cache_ids[(selected_slot) as usize]).to_string());
                                        }
                                    } else {
                                        if (kind == 9) {
                                            if (identity >= 0) {
                                                same = 1;
                                                if (normalized_lengths[(0) as usize] != normalized_lengths[(1) as usize]) {
                                                    same = 0;
                                                } else {
                                                    for character in 0..normalized_lengths[(0) as usize] {
                                                        if (normalized[(character) as usize] != normalized[((80 + character)) as usize]) {
                                                            same = 0;
                                                        }
                                                    }
                                                }
                                                collision = 0;
                                                if (normalized_lengths[(1) as usize] == 1) {
                                                    collision = 1;
                                                }
                                                for file in 0..file_count {
                                                    if ((active[(file) as usize] == 1) && (file != identity)) {
                                                        common = (normalized_lengths[(1) as usize]).min(path_lengths[(file) as usize]);
                                                        equal = 1;
                                                        for character in 0..common {
                                                            if (normalized[((80 + character)) as usize] != paths[(((file * 80) + character)) as usize]) {
                                                                equal = 0;
                                                            }
                                                        }
                                                        if (equal == 1) {
                                                            if (normalized_lengths[(1) as usize] == path_lengths[(file) as usize]) {
                                                                collision = 1;
                                                            } else {
                                                                if (normalized_lengths[(1) as usize] < path_lengths[(file) as usize]) {
                                                                    if (paths[(((file * 80) + common)) as usize] == 47) {
                                                                        collision = 1;
                                                                    }
                                                                } else {
                                                                    if (normalized[((80 + common)) as usize] == 47) {
                                                                        collision = 1;
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                                if (same == 1) {
                                                    output.push(("NOOP").to_string());
                                                    output.push((identity).to_string());
                                                } else {
                                                    if (collision == 1) {
                                                        output.push(("COLLISION").to_string());
                                                    } else {
                                                        path_lengths[(identity) as usize] = normalized_lengths[(1) as usize];
                                                        for character in 0..normalized_lengths[(1) as usize] {
                                                            paths[(((identity * 80) + character)) as usize] = normalized[((80 + character)) as usize];
                                                        }
                                                        own_generations[(identity) as usize] = next_generation;
                                                        changed[(identity) as usize] = 1;
                                                        mutation = 1;
                                                        output.push(("RENAMED").to_string());
                                                        output.push((identity).to_string());
                                                    }
                                                }
                                            } else {
                                                move_count = 0;
                                                for file in 0..file_count {
                                                    moving[(file) as usize] = 0;
                                                    if ((active[(file) as usize] == 1) && (path_lengths[(file) as usize] > normalized_lengths[(0) as usize])) {
                                                        inside = 1;
                                                        for character in 0..normalized_lengths[(0) as usize] {
                                                            if (paths[(((file * 80) + character)) as usize] != normalized[(character) as usize]) {
                                                                inside = 0;
                                                            }
                                                        }
                                                        if (paths[(((file * 80) + normalized_lengths[(0) as usize])) as usize] != 47) {
                                                            inside = 0;
                                                        }
                                                        if (inside == 1) {
                                                            moving[(file) as usize] = 1;
                                                            move_count += 1;
                                                        }
                                                    }
                                                }
                                                same = 1;
                                                descendant = 0;
                                                if (normalized_lengths[(0) as usize] != normalized_lengths[(1) as usize]) {
                                                    same = 0;
                                                }
                                                for character in 0..(normalized_lengths[(0) as usize]).min(normalized_lengths[(1) as usize]) {
                                                    if (normalized[(character) as usize] != normalized[((80 + character)) as usize]) {
                                                        same = 0;
                                                    }
                                                }
                                                if (normalized_lengths[(1) as usize] > normalized_lengths[(0) as usize]) {
                                                    descendant = 1;
                                                    for character in 0..normalized_lengths[(0) as usize] {
                                                        if (normalized[(character) as usize] != normalized[((80 + character)) as usize]) {
                                                            descendant = 0;
                                                        }
                                                    }
                                                    if (normalized[((80 + normalized_lengths[(0) as usize])) as usize] != 47) {
                                                        descendant = 0;
                                                    }
                                                }
                                                if ((normalized_lengths[(0) as usize] == 1) || (normalized_lengths[(1) as usize] == 1)) {
                                                    output.push(("ROOT").to_string());
                                                } else {
                                                    if (move_count == 0) {
                                                        output.push(("MISS").to_string());
                                                    } else {
                                                        if (same == 1) {
                                                            output.push(("SAME").to_string());
                                                        } else {
                                                            if (descendant == 1) {
                                                                output.push(("CYCLE").to_string());
                                                            } else {
                                                                too_long = 0;
                                                                for file in 0..file_count {
                                                                    candidate_lengths[(file) as usize] = path_lengths[(file) as usize];
                                                                    if (moving[(file) as usize] == 1) {
                                                                        candidate_lengths[(file) as usize] = ((normalized_lengths[(1) as usize] + path_lengths[(file) as usize]) - normalized_lengths[(0) as usize]);
                                                                    }
                                                                    if (candidate_lengths[(file) as usize] > 64) {
                                                                        too_long = 1;
                                                                    } else {
                                                                        for character in 0..candidate_lengths[(file) as usize] {
                                                                            if (moving[(file) as usize] == 0) {
                                                                                candidate_paths[(((file * 80) + character)) as usize] = paths[(((file * 80) + character)) as usize];
                                                                            } else {
                                                                                if (character < normalized_lengths[(1) as usize]) {
                                                                                    candidate_paths[(((file * 80) + character)) as usize] = normalized[((80 + character)) as usize];
                                                                                } else {
                                                                                    candidate_paths[(((file * 80) + character)) as usize] = paths[(((((file * 80) + character) - normalized_lengths[(1) as usize]) + normalized_lengths[(0) as usize])) as usize];
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                for alias in 0..4 {
                                                                    inside = 1;
                                                                    if (alias_lengths[(alias) as usize] < normalized_lengths[(0) as usize]) {
                                                                        inside = 0;
                                                                    } else {
                                                                        for character in 0..normalized_lengths[(0) as usize] {
                                                                            if (aliases[(((alias * 80) + character)) as usize] != normalized[(character) as usize]) {
                                                                                inside = 0;
                                                                            }
                                                                        }
                                                                        if ((alias_lengths[(alias) as usize] > normalized_lengths[(0) as usize]) && (aliases[(((alias * 80) + normalized_lengths[(0) as usize])) as usize] != 47)) {
                                                                            inside = 0;
                                                                        }
                                                                    }
                                                                    candidate_alias_lengths[(alias) as usize] = alias_lengths[(alias) as usize];
                                                                    if (inside == 1) {
                                                                        candidate_alias_lengths[(alias) as usize] = ((normalized_lengths[(1) as usize] + alias_lengths[(alias) as usize]) - normalized_lengths[(0) as usize]);
                                                                    }
                                                                    if (candidate_alias_lengths[(alias) as usize] > 64) {
                                                                        too_long = 1;
                                                                    } else {
                                                                        for character in 0..candidate_alias_lengths[(alias) as usize] {
                                                                            if (inside == 0) {
                                                                                candidate_aliases[(((alias * 80) + character)) as usize] = aliases[(((alias * 80) + character)) as usize];
                                                                            } else {
                                                                                if (character < normalized_lengths[(1) as usize]) {
                                                                                    candidate_aliases[(((alias * 80) + character)) as usize] = normalized[((80 + character)) as usize];
                                                                                } else {
                                                                                    candidate_aliases[(((alias * 80) + character)) as usize] = aliases[(((((alias * 80) + character) - normalized_lengths[(1) as usize]) + normalized_lengths[(0) as usize])) as usize];
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                collision = 0;
                                                                if (too_long == 0) {
                                                                    for file in 0..file_count {
                                                                        if (active[(file) as usize] == 1) {
                                                                            for other in (file + 1)..file_count {
                                                                                if (active[(other) as usize] == 1) {
                                                                                    common = (candidate_lengths[(file) as usize]).min(candidate_lengths[(other) as usize]);
                                                                                    equal = 1;
                                                                                    for character in 0..common {
                                                                                        if (candidate_paths[(((file * 80) + character)) as usize] != candidate_paths[(((other * 80) + character)) as usize]) {
                                                                                            equal = 0;
                                                                                        }
                                                                                    }
                                                                                    if (equal == 1) {
                                                                                        if (candidate_lengths[(file) as usize] == candidate_lengths[(other) as usize]) {
                                                                                            collision = 1;
                                                                                        } else {
                                                                                            if (candidate_lengths[(file) as usize] < candidate_lengths[(other) as usize]) {
                                                                                                if (candidate_paths[(((other * 80) + common)) as usize] == 47) {
                                                                                                    collision = 1;
                                                                                                }
                                                                                            } else {
                                                                                                if (candidate_paths[(((file * 80) + common)) as usize] == 47) {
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
                                                                    output.push(("LONG").to_string());
                                                                } else {
                                                                    if (collision == 1) {
                                                                        output.push(("COLLISION").to_string());
                                                                    } else {
                                                                        for file in 0..file_count {
                                                                            if (moving[(file) as usize] == 1) {
                                                                                path_lengths[(file) as usize] = candidate_lengths[(file) as usize];
                                                                                for character in 0..path_lengths[(file) as usize] {
                                                                                    paths[(((file * 80) + character)) as usize] = candidate_paths[(((file * 80) + character)) as usize];
                                                                                }
                                                                                own_generations[(file) as usize] = next_generation;
                                                                                changed[(file) as usize] = 1;
                                                                            }
                                                                        }
                                                                        for alias in 0..4 {
                                                                            alias_lengths[(alias) as usize] = candidate_alias_lengths[(alias) as usize];
                                                                            for character in 0..alias_lengths[(alias) as usize] {
                                                                                aliases[(((alias * 80) + character)) as usize] = candidate_aliases[(((alias * 80) + character)) as usize];
                                                                            }
                                                                        }
                                                                        mutation = 1;
                                                                        output.push(("MOVED").to_string());
                                                                        output.push((move_count).to_string());
                                                                        for file in 0..file_count {
                                                                            if (moving[(file) as usize] == 1) {
                                                                                output.push((file).to_string());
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
            for propagation in 0..file_count {
                for owner in 0..file_count {
                    for dependency in 0..file_count {
                        if ((edges[(((owner * 12) + dependency)) as usize] == 1) && (changed[(dependency) as usize] == 1)) {
                            changed[(owner) as usize] = 1;
                        }
                    }
                }
            }
            for file in 0..file_count {
                if ((active[(file) as usize] == 1) && (changed[(file) as usize] == 1) && (dirty_since[(file) as usize] == 0)) {
                    dirty_since[(file) as usize] = generation;
                }
            }
            for slot in 0..4 {
                cache_lengths[(slot) as usize] = 0;
            }
        }
    }
    output.join(" ")
}
