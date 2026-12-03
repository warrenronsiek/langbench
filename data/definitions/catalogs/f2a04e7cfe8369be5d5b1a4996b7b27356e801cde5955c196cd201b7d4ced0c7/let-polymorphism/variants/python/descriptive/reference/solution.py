def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    node_count = tokens[0]
    node_kinds = [0] * 48
    node_names = [0] * 48
    node_left = [0] * 48
    node_right = [0] * 48
    node_extra = [0] * 48
    node_values = [0] * 48
    node_types = [0] * 48
    for node_index in range(node_count):
        node_kinds[node_index] = tokens[1 + node_index * 5]
        node_names[node_index] = tokens[2 + node_index * 5]
        node_left[node_index] = tokens[3 + node_index * 5]
        node_right[node_index] = tokens[4 + node_index * 5]
        node_extra[node_index] = tokens[5 + node_index * 5]
        node_values[node_index] = 0
        if node_kinds[node_index] < 5 or node_kinds[node_index] == 18:
            node_values[node_index] = 1
        elif node_kinds[node_index] == 6 or node_kinds[node_index] == 19:
            if node_values[node_left[node_index]] == 1 and node_values[node_right[node_index]] == 1:
                node_values[node_index] = 1
    type_kind = [0] * 131072
    type_left = [0] * 131072
    type_right = [0] * 131072
    type_parent = [0] * 131072
    type_level = [0] * 131072
    visit_mark = [0] * 131072
    copy_map = [0] * 131072
    work_left = [0] * 131072
    work_right = [0] * 131072
    scan_nodes = [0] * 131072
    copy_nodes = [0] * 131072
    copy_phase = [0] * 131072
    for type_index in range(3):
        type_kind[type_index] = type_index + 1
        type_parent[type_index] = type_index
    type_count = 3
    mark_serial = 0
    frame_nodes = [0] * 64
    frame_phases = [0] * 64
    frame_levels = [0] * 64
    frame_saved_env = [0] * 64
    frame_first = [0] * 64
    frame_second = [0] * 64
    env_names = [0] * 128
    env_types = [0] * 128
    env_count = 0
    frame_count = 1
    frame_nodes[0] = node_count - 1
    failed = 0
    while frame_count > 0 and failed == 0:
        frame_slot = frame_count - 1
        current_node = frame_nodes[frame_slot]
        current_kind = node_kinds[current_node]
        current_level = frame_levels[frame_slot]
        phase = frame_phases[frame_slot]
        result_type = 0
        finished = 0
        child_node = -1
        child_level = current_level
        work_count = 0
        if phase == 0:
            frame_saved_env[frame_slot] = env_count
            if current_kind < 3:
                result_type = current_kind
                finished = 1
            elif current_kind == 3:
                source_type = -1
                for env_slot in range(env_count):
                    if env_names[env_slot] == node_names[current_node]:
                        source_type = env_types[env_slot]
                if source_type == -1:
                    failed = 1
                else:
                    mark_serial += 1
                    copy_count = 1
                    copy_nodes[0] = source_type
                    copy_phase[0] = 0
                    while copy_count > 0:
                        copy_slot = copy_count - 1
                        copied = copy_nodes[copy_slot]
                        while type_parent[copied] != copied:
                            copied = type_parent[copied]
                        copy_nodes[copy_slot] = copied
                        if visit_mark[copied] == mark_serial:
                            copy_count -= 1
                            continue
                        copied_kind = type_kind[copied]
                        if copied_kind <= 3:
                            replacement = copied
                            if copied_kind == 0 and type_level[copied] == -1:
                                replacement = type_count
                                type_count += 1
                                type_parent[replacement] = replacement
                                type_level[replacement] = current_level
                            copy_map[copied] = replacement
                            visit_mark[copied] = mark_serial
                            copy_count -= 1
                        elif copy_phase[copy_slot] == 0:
                            copy_phase[copy_slot] = 1
                            child_type = type_left[copied]
                            while type_parent[child_type] != child_type:
                                child_type = type_parent[child_type]
                            copy_nodes[copy_count] = child_type
                            copy_phase[copy_count] = 0
                            copy_count += 1
                        elif copy_phase[copy_slot] == 1 and (copied_kind == 4 or copied_kind == 5):
                            copy_phase[copy_slot] = 2
                            child_type = type_right[copied]
                            while type_parent[child_type] != child_type:
                                child_type = type_parent[child_type]
                            copy_nodes[copy_count] = child_type
                            copy_phase[copy_count] = 0
                            copy_count += 1
                        else:
                            replacement = type_count
                            type_count += 1
                            type_kind[replacement] = copied_kind
                            type_parent[replacement] = replacement
                            child_type = type_left[copied]
                            while type_parent[child_type] != child_type:
                                child_type = type_parent[child_type]
                            type_left[replacement] = copy_map[child_type]
                            if copied_kind == 4 or copied_kind == 5:
                                child_type = type_right[copied]
                                while type_parent[child_type] != child_type:
                                    child_type = type_parent[child_type]
                                type_right[replacement] = copy_map[child_type]
                            copy_map[copied] = replacement
                            visit_mark[copied] = mark_serial
                            copy_count -= 1
                    while type_parent[source_type] != source_type:
                        source_type = type_parent[source_type]
                    result_type = copy_map[source_type]
                finished = 1
            elif current_kind == 18:
                element_type = type_count
                type_count += 1
                type_parent[element_type] = element_type
                type_level[element_type] = current_level
                result_type = type_count
                type_count += 1
                type_parent[result_type] = result_type
                type_kind[result_type] = 7
                type_left[result_type] = element_type
                finished = 1
            elif current_kind == 14 or current_kind == 15:
                frame_phases[frame_slot] = 1
                child_node = node_left[current_node]
                child_level = current_level + 1
                if current_kind == 15:
                    first_placeholder = type_count
                    type_count += 1
                    type_parent[first_placeholder] = first_placeholder
                    type_level[first_placeholder] = child_level
                    second_placeholder = type_count
                    type_count += 1
                    type_parent[second_placeholder] = second_placeholder
                    type_level[second_placeholder] = child_level
                    frame_first[frame_slot] = first_placeholder
                    frame_second[frame_slot] = second_placeholder
                    env_names[env_count] = node_names[current_node] % 8
                    env_types[env_count] = first_placeholder
                    env_count += 1
                    env_names[env_count] = quotient(node_names[current_node], 8)
                    env_types[env_count] = second_placeholder
                    env_count += 1
            else:
                frame_phases[frame_slot] = 1
                child_node = node_left[current_node]
                if current_kind == 4:
                    parameter_type = type_count
                    type_count += 1
                    type_parent[parameter_type] = parameter_type
                    type_level[parameter_type] = current_level
                    frame_first[frame_slot] = parameter_type
                    env_names[env_count] = node_names[current_node]
                    env_types[env_count] = parameter_type
                    env_count += 1
        elif phase == 1:
            left_type = node_types[node_left[current_node]]
            if current_kind == 4:
                result_type = type_count
                type_count += 1
                type_parent[result_type] = result_type
                type_kind[result_type] = 4
                type_left[result_type] = frame_first[frame_slot]
                type_right[result_type] = left_type
                env_count = frame_saved_env[frame_slot]
                finished = 1
            elif current_kind == 13 or current_kind == 14:
                if current_kind == 14:
                    source_type = left_type
                    allow_generalization = node_values[node_left[current_node]]
                    scan_count = 1
                    scan_nodes[0] = source_type
                    mark_serial += 1
                    while scan_count > 0:
                        scan_count -= 1
                        inspected = scan_nodes[scan_count]
                        while type_parent[inspected] != inspected:
                            inspected = type_parent[inspected]
                        if visit_mark[inspected] == mark_serial:
                            continue
                        visit_mark[inspected] = mark_serial
                        if type_kind[inspected] == 0:
                            if type_level[inspected] > current_level:
                                if allow_generalization == 1:
                                    type_level[inspected] = -1
                                else:
                                    type_level[inspected] = current_level
                        elif type_kind[inspected] >= 4:
                            scan_nodes[scan_count] = type_left[inspected]
                            scan_count += 1
                            if type_kind[inspected] == 4 or type_kind[inspected] == 5:
                                scan_nodes[scan_count] = type_right[inspected]
                                scan_count += 1
                env_names[env_count] = node_names[current_node]
                env_types[env_count] = left_type
                env_count += 1
                frame_phases[frame_slot] = 2
                child_node = node_right[current_node]
            elif current_kind == 15:
                work_left[0] = frame_first[frame_slot]
                work_right[0] = left_type
                work_count = 1
                frame_phases[frame_slot] = 2
                child_node = node_right[current_node]
                child_level = current_level + 1
            elif current_kind == 7 or current_kind == 8:
                first_part = type_count
                type_count += 1
                type_parent[first_part] = first_part
                type_level[first_part] = current_level
                second_part = type_count
                type_count += 1
                type_parent[second_part] = second_part
                type_level[second_part] = current_level
                pair_type = type_count
                type_count += 1
                type_parent[pair_type] = pair_type
                type_kind[pair_type] = 5
                type_left[pair_type] = first_part
                type_right[pair_type] = second_part
                work_left[0] = left_type
                work_right[0] = pair_type
                work_count = 1
                result_type = first_part
                if current_kind == 8:
                    result_type = second_part
                finished = 1
            elif current_kind == 10:
                result_type = type_count
                type_count += 1
                type_parent[result_type] = result_type
                type_kind[result_type] = 6
                type_left[result_type] = left_type
                finished = 1
            elif current_kind == 11 or current_kind == 20:
                result_type = type_count
                type_count += 1
                type_parent[result_type] = result_type
                type_level[result_type] = current_level
                container_type = type_count
                type_count += 1
                type_parent[container_type] = container_type
                type_kind[container_type] = 6
                if current_kind == 20:
                    type_kind[container_type] = 7
                type_left[container_type] = result_type
                work_left[0] = left_type
                work_right[0] = container_type
                work_count = 1
                finished = 1
            else:
                frame_first[frame_slot] = left_type
                frame_phases[frame_slot] = 2
                child_node = node_right[current_node]
                if current_kind == 9:
                    work_left[0] = left_type
                    work_right[0] = 1
                    work_count = 1
        elif phase == 2:
            left_type = frame_first[frame_slot]
            right_type = node_types[node_right[current_node]]
            if current_kind == 13 or current_kind == 14:
                result_type = right_type
                env_count = frame_saved_env[frame_slot]
                finished = 1
            elif current_kind == 15:
                work_left[0] = frame_second[frame_slot]
                work_right[0] = right_type
                work_count = 1
                frame_phases[frame_slot] = 3
            elif current_kind == 9:
                frame_second[frame_slot] = right_type
                frame_phases[frame_slot] = 3
                child_node = node_extra[current_node]
            elif current_kind == 5:
                result_type = type_count
                type_count += 1
                type_parent[result_type] = result_type
                type_level[result_type] = current_level
                function_type = type_count
                type_count += 1
                type_parent[function_type] = function_type
                type_kind[function_type] = 4
                type_left[function_type] = right_type
                type_right[function_type] = result_type
                work_left[0] = left_type
                work_right[0] = function_type
                work_count = 1
                finished = 1
            elif current_kind == 6:
                result_type = type_count
                type_count += 1
                type_parent[result_type] = result_type
                type_kind[result_type] = 5
                type_left[result_type] = left_type
                type_right[result_type] = right_type
                finished = 1
            elif current_kind == 12:
                reference_type = type_count
                type_count += 1
                type_parent[reference_type] = reference_type
                type_kind[reference_type] = 6
                type_left[reference_type] = right_type
                work_left[0] = left_type
                work_right[0] = reference_type
                work_count = 1
                result_type = 2
                finished = 1
            elif current_kind == 16 or current_kind == 17:
                work_left[0] = left_type
                work_right[0] = 0
                work_left[1] = right_type
                work_right[1] = 0
                work_count = 2
                result_type = 0
                if current_kind == 17:
                    result_type = 1
                finished = 1
            elif current_kind == 19:
                list_type = type_count
                type_count += 1
                type_parent[list_type] = list_type
                type_kind[list_type] = 7
                type_left[list_type] = left_type
                work_left[0] = right_type
                work_right[0] = list_type
                work_count = 1
                result_type = right_type
                finished = 1
        elif phase == 3:
            if current_kind == 15:
                allow_generalization = 1
                source_type = frame_first[frame_slot]
                scan_count = 1
                scan_nodes[0] = source_type
                mark_serial += 1
                while scan_count > 0:
                    scan_count -= 1
                    inspected = scan_nodes[scan_count]
                    while type_parent[inspected] != inspected:
                        inspected = type_parent[inspected]
                    if visit_mark[inspected] == mark_serial:
                        continue
                    visit_mark[inspected] = mark_serial
                    if type_kind[inspected] == 0:
                        if type_level[inspected] > current_level:
                            if allow_generalization == 1:
                                type_level[inspected] = -1
                            else:
                                type_level[inspected] = current_level
                    elif type_kind[inspected] >= 4:
                        scan_nodes[scan_count] = type_left[inspected]
                        scan_count += 1
                        if type_kind[inspected] == 4 or type_kind[inspected] == 5:
                            scan_nodes[scan_count] = type_right[inspected]
                            scan_count += 1
                source_type = frame_second[frame_slot]
                scan_count = 1
                scan_nodes[0] = source_type
                mark_serial += 1
                while scan_count > 0:
                    scan_count -= 1
                    inspected = scan_nodes[scan_count]
                    while type_parent[inspected] != inspected:
                        inspected = type_parent[inspected]
                    if visit_mark[inspected] == mark_serial:
                        continue
                    visit_mark[inspected] = mark_serial
                    if type_kind[inspected] == 0:
                        if type_level[inspected] > current_level:
                            if allow_generalization == 1:
                                type_level[inspected] = -1
                            else:
                                type_level[inspected] = current_level
                    elif type_kind[inspected] >= 4:
                        scan_nodes[scan_count] = type_left[inspected]
                        scan_count += 1
                        if type_kind[inspected] == 4 or type_kind[inspected] == 5:
                            scan_nodes[scan_count] = type_right[inspected]
                            scan_count += 1
                child_node = node_extra[current_node]
                frame_phases[frame_slot] = 4
            else:
                result_type = node_types[node_extra[current_node]]
                work_left[0] = frame_second[frame_slot]
                work_right[0] = result_type
                work_count = 1
                finished = 1
        elif phase == 4:
            result_type = node_types[node_extra[current_node]]
            env_count = frame_saved_env[frame_slot]
            finished = 1
        while work_count > 0 and failed == 0:
            work_count -= 1
            first_type = work_left[work_count]
            second_type = work_right[work_count]
            while type_parent[first_type] != first_type:
                first_type = type_parent[first_type]
            while type_parent[second_type] != second_type:
                second_type = type_parent[second_type]
            if first_type == second_type:
                continue
            if type_kind[first_type] != 0 and type_kind[second_type] == 0:
                swap_type = first_type
                first_type = second_type
                second_type = swap_type
            if type_kind[first_type] == 0:
                scan_count = 1
                scan_nodes[0] = second_type
                mark_serial += 1
                while scan_count > 0 and failed == 0:
                    scan_count -= 1
                    inspected = scan_nodes[scan_count]
                    while type_parent[inspected] != inspected:
                        inspected = type_parent[inspected]
                    if inspected == first_type:
                        failed = 1
                    elif visit_mark[inspected] != mark_serial:
                        visit_mark[inspected] = mark_serial
                        if type_kind[inspected] == 0:
                            type_level[inspected] = min(type_level[inspected], type_level[first_type])
                        elif type_kind[inspected] >= 4:
                            scan_nodes[scan_count] = type_left[inspected]
                            scan_count += 1
                            if type_kind[inspected] == 4 or type_kind[inspected] == 5:
                                scan_nodes[scan_count] = type_right[inspected]
                                scan_count += 1
                if failed == 0:
                    type_parent[first_type] = second_type
            elif type_kind[first_type] != type_kind[second_type]:
                failed = 1
            elif type_kind[first_type] >= 4:
                work_left[work_count] = type_left[first_type]
                work_right[work_count] = type_left[second_type]
                work_count += 1
                if type_kind[first_type] == 4 or type_kind[first_type] == 5:
                    work_left[work_count] = type_right[first_type]
                    work_right[work_count] = type_right[second_type]
                    work_count += 1
        if finished == 1:
            node_types[current_node] = result_type
            frame_count -= 1
        elif child_node != -1:
            frame_nodes[frame_count] = child_node
            frame_phases[frame_count] = 0
            frame_levels[frame_count] = child_level
            frame_count += 1
    if failed == 1:
        emit('E')
    else:
        canonical_kind = [0] * 131072
        canonical_left = [0] * 131072
        canonical_right = [0] * 131072
        canonical_next = [0] * 131072
        canonical_buckets = [0] * 32768
        canonical_count = 0
        variable_count = 0
        mark_serial += 1
        copy_count = 1
        copy_nodes[0] = node_types[node_count - 1]
        copy_phase[0] = 0
        while copy_count > 0:
            copy_slot = copy_count - 1
            copied = copy_nodes[copy_slot]
            while type_parent[copied] != copied:
                copied = type_parent[copied]
            copy_nodes[copy_slot] = copied
            copied_kind = type_kind[copied]
            if visit_mark[copied] == mark_serial:
                copy_count -= 1
                continue
            if copied_kind >= 4 and copy_phase[copy_slot] == 0:
                copy_phase[copy_slot] = 1
                copy_nodes[copy_count] = type_left[copied]
                copy_phase[copy_count] = 0
                copy_count += 1
            elif (copied_kind == 4 or copied_kind == 5) and copy_phase[copy_slot] == 1:
                copy_phase[copy_slot] = 2
                copy_nodes[copy_count] = type_right[copied]
                copy_phase[copy_count] = 0
                copy_count += 1
            else:
                canonical_first = -1
                canonical_second = -1
                if copied_kind == 0:
                    canonical_first = variable_count
                    variable_count += 1
                elif copied_kind >= 4:
                    child_type = type_left[copied]
                    while type_parent[child_type] != child_type:
                        child_type = type_parent[child_type]
                    canonical_first = copy_map[child_type]
                    if copied_kind == 4 or copied_kind == 5:
                        child_type = type_right[copied]
                        while type_parent[child_type] != child_type:
                            child_type = type_parent[child_type]
                        canonical_second = copy_map[child_type]
                canonical_bucket = (copied_kind * 1000003 + (canonical_first + 2) * 9176 + (canonical_second + 2) * 131) % 32768
                canonical_id = canonical_buckets[canonical_bucket] - 1
                while canonical_id != -1:
                    if canonical_kind[canonical_id] == copied_kind and canonical_left[canonical_id] == canonical_first and (canonical_right[canonical_id] == canonical_second):
                        break
                    canonical_id = canonical_next[canonical_id] - 1
                if canonical_id == -1:
                    canonical_id = canonical_count
                    canonical_count += 1
                    canonical_kind[canonical_id] = copied_kind
                    canonical_left[canonical_id] = canonical_first
                    canonical_right[canonical_id] = canonical_second
                    canonical_next[canonical_id] = canonical_buckets[canonical_bucket]
                    canonical_buckets[canonical_bucket] = canonical_id + 1
                copy_map[copied] = canonical_id
                visit_mark[copied] = mark_serial
                copy_count -= 1
        root_type = node_types[node_count - 1]
        while type_parent[root_type] != root_type:
            root_type = type_parent[root_type]
        emit('T')
        emit(canonical_count)
        emit(copy_map[root_type])
        for canonical_id in range(canonical_count):
            emit(canonical_kind[canonical_id])
            emit(canonical_left[canonical_id])
            emit(canonical_right[canonical_id])
    return " ".join(output)
