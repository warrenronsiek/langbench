# Workspace index, legacy command protocol (one independent batch per line).
# First token: command count. Remaining records:
# 0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
# 4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
# The implementation below is the definition of existing behavior and receipts.
# Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    parts = line.split()
    tokens = [int(part) if part.lstrip("-").isdigit() else 0 for part in parts]
    token_starts = []
    token_lengths = []
    characters = []
    for part in parts:
        token_starts.append(len(characters))
        token_lengths.append(len(part))
        characters.extend(map(ord, part))
    def start_path():
        output.append("")
    def emit_char(value):
        output[-1] += chr(value)
    def quotient(left, right):
        return int(left / right)
    command_count = tokens[0]
    cursor = 1
    generation = 0
    build_serial = 0
    file_count = 0
    lookup_serial = 0
    active = [0] * 12
    paths = [0] * 960
    path_lengths = [0] * 12
    contents = [0] * 12
    own_generations = [0] * 12
    dirty_since = [0] * 12
    built_at = [0] * 12
    cached_totals = [0] * 12
    edges = [0] * 144
    aliases = [0] * 320
    alias_lengths = [0] * 4
    cache_paths = [0] * 320
    cache_lengths = [0] * 4
    cache_ids = [0] * 4
    cache_ages = [0] * 4
    changed = [0] * 12
    operand_tokens = [0] * 2
    normalized = [0] * 160
    normalized_lengths = [0] * 2
    resolved = [0] * 2
    expanded = [0] * 192
    normal_buffer = [0] * 192
    component_starts = [0] * 96
    reachable = [0] * 12
    completed = [0] * 12
    ordering = [0] * 12
    visited = [0] * 12
    candidate_paths = [0] * 960
    candidate_lengths = [0] * 12
    moving = [0] * 12
    candidate_aliases = [0] * 320
    candidate_alias_lengths = [0] * 4
    for command_index in range(command_count):
        kind = tokens[cursor]
        cursor += 1
        operand_count = 0
        argument = 0
        if kind == 0:
            operand_tokens[0] = cursor
            argument = tokens[cursor + 1]
            operand_count = 1
            cursor += 2
        elif kind == 1 or kind == 5 or kind == 7:
            operand_tokens[0] = cursor
            operand_count = 1
            cursor += 1
        elif kind == 2 or kind == 3 or kind == 9:
            operand_tokens[0] = cursor
            operand_tokens[1] = cursor + 1
            operand_count = 2
            cursor += 2
        elif kind == 4:
            argument = tokens[cursor]
            operand_tokens[0] = cursor + 1
            operand_count = 1
            cursor += 2
        valid_paths = 1
        for operand in range(operand_count):
            token = operand_tokens[operand]
            raw_start = token_starts[token]
            raw_length = token_lengths[token]
            expanded_length = 0
            raw_cursor = 0
            if characters[raw_start] == 64:
                alias = characters[raw_start + 1] - 48
                if alias_lengths[alias] == 0:
                    valid_paths = 0
                else:
                    for character in range(alias_lengths[alias]):
                        expanded[expanded_length] = aliases[alias * 80 + character]
                        expanded_length += 1
                raw_cursor = 2
            for character in range(raw_cursor, raw_length):
                expanded[expanded_length] = characters[raw_start + character]
                expanded_length += 1
            normal_length = 1
            normal_buffer[0] = 47
            component_count = 0
            scan = 0
            while scan < expanded_length:
                if expanded[scan] == 47:
                    scan += 1
                    continue
                component_start = scan
                while scan < expanded_length and expanded[scan] != 47:
                    scan += 1
                component_length = scan - component_start
                if component_length == 1 and expanded[component_start] == 46:
                    continue
                if component_length == 2 and expanded[component_start] == 46 and (expanded[component_start + 1] == 46):
                    if component_count > 0:
                        component_count -= 1
                        normal_length = component_starts[component_count]
                    continue
                component_starts[component_count] = normal_length
                component_count += 1
                if normal_length > 1:
                    normal_buffer[normal_length] = 47
                    normal_length += 1
                for character in range(component_start, component_start + component_length):
                    normal_buffer[normal_length] = expanded[character]
                    normal_length += 1
            if normal_length > 64:
                valid_paths = 0
            else:
                normalized_lengths[operand] = normal_length
                for character in range(normal_length):
                    normalized[operand * 80 + character] = normal_buffer[character]
            resolved[operand] = -1
            for file in range(file_count):
                equal = 1
                if active[file] == 0 or path_lengths[file] != normal_length:
                    equal = 0
                else:
                    for character in range(normal_length):
                        if paths[file * 80 + character] != normal_buffer[character]:
                            equal = 0
                if equal == 1:
                    resolved[operand] = file
        for file in range(file_count):
            changed[file] = 0
        mutation = 0
        next_generation = generation + 1
        if valid_paths == 0:
            emit('ERR')
            continue
        identity = -1
        if operand_count > 0:
            identity = resolved[0]
        if kind == 0:
            collision = 0
            if normalized_lengths[0] == 1:
                collision = 1
            if identity < 0:
                for file in range(file_count):
                    if active[file] == 1:
                        common = min(normalized_lengths[0], path_lengths[file])
                        equal = 1
                        for character in range(common):
                            if normalized[character] != paths[file * 80 + character]:
                                equal = 0
                        if equal == 1:
                            if normalized_lengths[0] < path_lengths[file] and paths[file * 80 + common] == 47:
                                collision = 1
                            if path_lengths[file] < normalized_lengths[0] and normalized[common] == 47:
                                collision = 1
            if collision == 1:
                emit('COLLISION')
            elif identity < 0 and file_count == 12:
                emit('FULL')
            elif identity >= 0 and contents[identity] == argument:
                emit('NOOP')
                emit(identity)
            else:
                if identity < 0:
                    identity = file_count
                    file_count += 1
                    active[identity] = 1
                    path_lengths[identity] = normalized_lengths[0]
                    for character in range(normalized_lengths[0]):
                        paths[identity * 80 + character] = normalized[character]
                contents[identity] = argument
                own_generations[identity] = next_generation
                changed[identity] = 1
                mutation = 1
                emit('PUT')
                emit(identity)
        elif kind == 1:
            if identity < 0:
                emit('MISS')
            else:
                changed[identity] = 1
                for file in range(file_count):
                    if edges[file * 12 + identity] == 1:
                        changed[file] = 1
                        own_generations[file] = next_generation
                    edges[file * 12 + identity] = 0
                    edges[identity * 12 + file] = 0
                active[identity] = 0
                mutation = 1
                emit('REMOVE')
                emit(identity)
        elif kind == 2 or kind == 3:
            dependency = resolved[1]
            if identity < 0 or dependency < 0:
                emit('MISS')
            else:
                desired = 0
                if kind == 2:
                    desired = 1
                if edges[identity * 12 + dependency] == desired:
                    emit('NOOP')
                else:
                    edges[identity * 12 + dependency] = desired
                    own_generations[identity] = next_generation
                    changed[identity] = 1
                    mutation = 1
                    emit('EDGE')
                emit(identity)
                emit(dependency)
        elif kind == 4:
            equal = 1
            if alias_lengths[argument] != normalized_lengths[0]:
                equal = 0
            else:
                for character in range(normalized_lengths[0]):
                    if aliases[argument * 80 + character] != normalized[character]:
                        equal = 0
            if equal == 1:
                emit('NOOP')
            else:
                alias_lengths[argument] = normalized_lengths[0]
                for character in range(normalized_lengths[0]):
                    aliases[argument * 80 + character] = normalized[character]
                mutation = 1
                emit('ALIAS')
            emit(argument)
        elif kind == 5:
            hit = -1
            for slot in range(4):
                equal = 1
                if cache_lengths[slot] != normalized_lengths[0]:
                    equal = 0
                else:
                    for character in range(normalized_lengths[0]):
                        if cache_paths[slot * 80 + character] != normalized[character]:
                            equal = 0
                if equal == 1:
                    hit = slot
            lookup_serial += 1
            emit('LOOK')
            if hit >= 0:
                emit(cache_ids[hit])
                emit('HIT')
            else:
                emit(identity)
                emit('MISS')
                for slot in range(4):
                    if cache_lengths[slot] == 0 and hit < 0:
                        hit = slot
                if hit < 0:
                    hit = 0
                    for slot in range(4):
                        if cache_ages[slot] < cache_ages[hit]:
                            hit = slot
                cache_lengths[hit] = normalized_lengths[0]
                cache_ids[hit] = identity
                for character in range(normalized_lengths[0]):
                    cache_paths[hit * 80 + character] = normalized[character]
            cache_ages[hit] = lookup_serial
        elif kind == 6:
            count = 0
            for file in range(file_count):
                visited[file] = 0
                if active[file] == 1 and dirty_since[file] > 0:
                    count += 1
            emit('DIRTY')
            emit(count)
            for step in range(count):
                selected = -1
                for candidate in range(file_count):
                    if active[candidate] == 1 and dirty_since[candidate] > 0 and (visited[candidate] == 0):
                        if selected < 0:
                            selected = candidate
                        else:
                            less = 0
                            equal_prefix = 1
                            common = min(path_lengths[candidate], path_lengths[selected])
                            for character in range(common):
                                if equal_prefix == 1 and paths[candidate * 80 + character] != paths[selected * 80 + character]:
                                    if paths[candidate * 80 + character] < paths[selected * 80 + character]:
                                        less = 1
                                    equal_prefix = 0
                            if equal_prefix == 1 and path_lengths[candidate] < path_lengths[selected]:
                                less = 1
                            if dirty_since[candidate] < dirty_since[selected] or (dirty_since[candidate] == dirty_since[selected] and less == 1):
                                selected = candidate
                visited[selected] = 1
                emit(selected)
                emit(dirty_since[selected])
                emit(own_generations[selected])
                start_path()
                for character in range(path_lengths[selected]):
                    emit_char(paths[selected * 80 + character])
        elif kind == 7:
            if identity < 0:
                emit('MISS')
            else:
                for file in range(file_count):
                    reachable[file] = 0
                    completed[file] = 0
                reachable[identity] = 1
                for propagation in range(file_count):
                    for owner in range(file_count):
                        for dependency in range(file_count):
                            if reachable[owner] == 1 and edges[owner * 12 + dependency] == 1:
                                reachable[dependency] = 1
                count = 0
                for file in range(file_count):
                    count += reachable[file]
                cycle = 0
                order_count = 0
                for step in range(count):
                    selected = -1
                    for candidate in range(file_count):
                        if reachable[candidate] == 1 and completed[candidate] == 0:
                            ready = 1
                            for dependency in range(file_count):
                                if edges[candidate * 12 + dependency] == 1 and completed[dependency] == 0:
                                    ready = 0
                            if ready == 1:
                                if selected < 0:
                                    selected = candidate
                                else:
                                    less = 0
                                    equal_prefix = 1
                                    common = min(path_lengths[candidate], path_lengths[selected])
                                    for character in range(common):
                                        if equal_prefix == 1 and paths[candidate * 80 + character] != paths[selected * 80 + character]:
                                            if paths[candidate * 80 + character] < paths[selected * 80 + character]:
                                                less = 1
                                            equal_prefix = 0
                                    if equal_prefix == 1 and path_lengths[candidate] < path_lengths[selected]:
                                        less = 1
                                    if less == 1:
                                        selected = candidate
                    if selected < 0:
                        cycle = 1
                        break
                    ordering[order_count] = selected
                    order_count += 1
                    completed[selected] = 1
                if cycle == 1:
                    emit('CYCLE')
                else:
                    count = 0
                    for step in range(order_count):
                        if dirty_since[ordering[step]] > 0:
                            count += 1
                    emit('BUILD')
                    emit(count)
                    for step in range(order_count):
                        file = ordering[step]
                        if dirty_since[file] > 0:
                            for dependency in range(file_count):
                                reachable[dependency] = 0
                            reachable[file] = 1
                            for propagation in range(file_count):
                                for owner in range(file_count):
                                    for dependency in range(file_count):
                                        if reachable[owner] == 1 and edges[owner * 12 + dependency] == 1:
                                            reachable[dependency] = 1
                            total = 0
                            for dependency in range(file_count):
                                if reachable[dependency] == 1:
                                    total += contents[dependency]
                            build_serial += 1
                            built_at[file] = build_serial
                            cached_totals[file] = total
                            dirty_since[file] = 0
                            emit(file)
                            emit(build_serial)
                            emit(total)
                    emit('TOTAL')
                    emit(cached_totals[identity])
        elif kind == 8:
            count = 0
            for file in range(file_count):
                if active[file] == 1:
                    count += 1
            emit('STATE')
            emit(generation)
            emit(build_serial)
            emit(count)
            for file in range(file_count):
                if active[file] == 1:
                    emit(file)
                    start_path()
                    for character in range(path_lengths[file]):
                        emit_char(paths[file * 80 + character])
                    emit(contents[file])
                    emit(own_generations[file])
                    emit(dirty_since[file])
                    emit(built_at[file])
                    emit(cached_totals[file])
                    count = 0
                    for dependency in range(file_count):
                        count += edges[file * 12 + dependency]
                    emit(count)
                    for dependency in range(file_count):
                        if edges[file * 12 + dependency] == 1:
                            emit(dependency)
            count = 0
            for alias in range(4):
                if alias_lengths[alias] > 0:
                    count += 1
            emit('ALIASES')
            emit(count)
            for alias in range(4):
                if alias_lengths[alias] > 0:
                    emit(alias)
                    start_path()
                    for character in range(alias_lengths[alias]):
                        emit_char(aliases[alias * 80 + character])
            count = 0
            for slot in range(4):
                if cache_lengths[slot] > 0:
                    count += 1
            emit('CACHE')
            emit(count)
            oldest = 0
            for step in range(count):
                selected_slot = -1
                for slot in range(4):
                    if cache_lengths[slot] > 0 and cache_ages[slot] > oldest:
                        if selected_slot < 0 or cache_ages[slot] < cache_ages[selected_slot]:
                            selected_slot = slot
                oldest = cache_ages[selected_slot]
                start_path()
                for character in range(cache_lengths[selected_slot]):
                    emit_char(cache_paths[selected_slot * 80 + character])
                emit(cache_ids[selected_slot])
        elif kind == 9:
            if identity >= 0:
                same = 1
                if normalized_lengths[0] != normalized_lengths[1]:
                    same = 0
                else:
                    for character in range(normalized_lengths[0]):
                        if normalized[character] != normalized[80 + character]:
                            same = 0
                collision = 0
                if normalized_lengths[1] == 1:
                    collision = 1
                for file in range(file_count):
                    if active[file] == 1 and file != identity:
                        common = min(normalized_lengths[1], path_lengths[file])
                        equal = 1
                        for character in range(common):
                            if normalized[80 + character] != paths[file * 80 + character]:
                                equal = 0
                        if equal == 1:
                            if normalized_lengths[1] == path_lengths[file]:
                                collision = 1
                            elif normalized_lengths[1] < path_lengths[file]:
                                if paths[file * 80 + common] == 47:
                                    collision = 1
                            elif normalized[80 + common] == 47:
                                collision = 1
                if same == 1:
                    emit('NOOP')
                    emit(identity)
                elif collision == 1:
                    emit('COLLISION')
                else:
                    path_lengths[identity] = normalized_lengths[1]
                    for character in range(normalized_lengths[1]):
                        paths[identity * 80 + character] = normalized[80 + character]
                    own_generations[identity] = next_generation
                    changed[identity] = 1
                    mutation = 1
                    emit('RENAMED')
                    emit(identity)
            else:
                move_count = 0
                for file in range(file_count):
                    moving[file] = 0
                    if active[file] == 1 and path_lengths[file] > normalized_lengths[0]:
                        inside = 1
                        for character in range(normalized_lengths[0]):
                            if paths[file * 80 + character] != normalized[character]:
                                inside = 0
                        if paths[file * 80 + normalized_lengths[0]] != 47:
                            inside = 0
                        if inside == 1:
                            moving[file] = 1
                            move_count += 1
                same = 1
                descendant = 0
                if normalized_lengths[0] != normalized_lengths[1]:
                    same = 0
                for character in range(min(normalized_lengths[0], normalized_lengths[1])):
                    if normalized[character] != normalized[80 + character]:
                        same = 0
                if normalized_lengths[1] > normalized_lengths[0]:
                    descendant = 1
                    for character in range(normalized_lengths[0]):
                        if normalized[character] != normalized[80 + character]:
                            descendant = 0
                    if normalized[80 + normalized_lengths[0]] != 47:
                        descendant = 0
                if normalized_lengths[0] == 1 or normalized_lengths[1] == 1:
                    emit('ROOT')
                elif move_count == 0:
                    emit('MISS')
                elif same == 1:
                    emit('SAME')
                elif descendant == 1:
                    emit('CYCLE')
                else:
                    too_long = 0
                    for file in range(file_count):
                        candidate_lengths[file] = path_lengths[file]
                        if moving[file] == 1:
                            candidate_lengths[file] = normalized_lengths[1] + path_lengths[file] - normalized_lengths[0]
                        if candidate_lengths[file] > 64:
                            too_long = 1
                        else:
                            for character in range(candidate_lengths[file]):
                                if moving[file] == 0:
                                    candidate_paths[file * 80 + character] = paths[file * 80 + character]
                                elif character < normalized_lengths[1]:
                                    candidate_paths[file * 80 + character] = normalized[80 + character]
                                else:
                                    candidate_paths[file * 80 + character] = paths[file * 80 + character - normalized_lengths[1] + normalized_lengths[0]]
                    for alias in range(4):
                        inside = 1
                        if alias_lengths[alias] < normalized_lengths[0]:
                            inside = 0
                        else:
                            for character in range(normalized_lengths[0]):
                                if aliases[alias * 80 + character] != normalized[character]:
                                    inside = 0
                            if alias_lengths[alias] > normalized_lengths[0] and aliases[alias * 80 + normalized_lengths[0]] != 47:
                                inside = 0
                        candidate_alias_lengths[alias] = alias_lengths[alias]
                        if inside == 1:
                            candidate_alias_lengths[alias] = normalized_lengths[1] + alias_lengths[alias] - normalized_lengths[0]
                        if candidate_alias_lengths[alias] > 64:
                            too_long = 1
                        else:
                            for character in range(candidate_alias_lengths[alias]):
                                if inside == 0:
                                    candidate_aliases[alias * 80 + character] = aliases[alias * 80 + character]
                                elif character < normalized_lengths[1]:
                                    candidate_aliases[alias * 80 + character] = normalized[80 + character]
                                else:
                                    candidate_aliases[alias * 80 + character] = aliases[alias * 80 + character - normalized_lengths[1] + normalized_lengths[0]]
                    collision = 0
                    if too_long == 0:
                        for file in range(file_count):
                            if active[file] == 1:
                                for other in range(file + 1, file_count):
                                    if active[other] == 1:
                                        common = min(candidate_lengths[file], candidate_lengths[other])
                                        equal = 1
                                        for character in range(common):
                                            if candidate_paths[file * 80 + character] != candidate_paths[other * 80 + character]:
                                                equal = 0
                                        if equal == 1:
                                            if candidate_lengths[file] == candidate_lengths[other]:
                                                collision = 1
                                            elif candidate_lengths[file] < candidate_lengths[other]:
                                                if candidate_paths[other * 80 + common] == 47:
                                                    collision = 1
                                            elif candidate_paths[file * 80 + common] == 47:
                                                collision = 1
                    if too_long == 1:
                        emit('LONG')
                    elif collision == 1:
                        emit('COLLISION')
                    else:
                        for file in range(file_count):
                            if moving[file] == 1:
                                path_lengths[file] = candidate_lengths[file]
                                for character in range(path_lengths[file]):
                                    paths[file * 80 + character] = candidate_paths[file * 80 + character]
                                own_generations[file] = next_generation
                                changed[file] = 1
                        for alias in range(4):
                            alias_lengths[alias] = candidate_alias_lengths[alias]
                            for character in range(alias_lengths[alias]):
                                aliases[alias * 80 + character] = candidate_aliases[alias * 80 + character]
                        mutation = 1
                        emit('MOVED')
                        emit(move_count)
                        for file in range(file_count):
                            if moving[file] == 1:
                                emit(file)
        if mutation == 1:
            generation = next_generation
            for propagation in range(file_count):
                for owner in range(file_count):
                    for dependency in range(file_count):
                        if edges[owner * 12 + dependency] == 1 and changed[dependency] == 1:
                            changed[owner] = 1
            for file in range(file_count):
                if active[file] == 1 and changed[file] == 1 and (dirty_since[file] == 0):
                    dirty_since[file] = generation
            for slot in range(4):
                cache_lengths[slot] = 0
    return " ".join(output)
