# Public legacy regex engine. One input line encodes independent match input.
# Legacy AST kinds are EMPTY0, LITERAL1, ANY2, CONCAT3, ALT4, GREEDY-REPEAT5,
# BEGIN9 and END10. Existing code compiles child-first AST nodes to relative
# bytecode and uses ordered backtracking. Search tries starts left to right;
# mode1 accepts only a full-string match. Existing match spans are observable.
# The new request adds capture kinds6/7/8 and repeat's lazy priority0; legacy
# unknown operators fail. No external regular-expression package is used.
def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    mode = tokens[0]
    text_length = tokens[1]
    text_values = [0] * 16
    for text_index in range(text_length):
        text_values[text_index] = tokens[2 + text_index]
    node_count = tokens[2 + text_length]
    node_kind = [0] * 32
    node_left = [0] * 32
    node_right = [0] * 32
    node_high = [0] * 32
    node_greedy = [0] * 32
    code_op = [0] * 16416
    code_x = [0] * 16416
    code_y = [0] * 16416
    code_size = [0] * 32
    for node_index in range(node_count):
        input_offset = 3 + text_length + 5 * node_index
        node_kind[node_index] = tokens[input_offset]
        node_left[node_index] = tokens[input_offset + 1]
        node_right[node_index] = tokens[input_offset + 2]
        node_high[node_index] = tokens[input_offset + 3]
        node_greedy[node_index] = tokens[input_offset + 4]
        kind = node_kind[node_index]
        left = node_left[node_index]
        right = node_right[node_index]
        high = node_high[node_index]
        base = 513 * node_index
        write_position = 0
        copy_node = -1
        copies = 0
        if kind == 3:
            copies = 2
        if kind == 4:
            code_op[base] = 3
            code_x[base] = 1
            code_y[base] = code_size[left] + 2
            write_position = 1
            copies = 2
        if kind == 5:
            copies = high
        if kind == 6:
            code_op[base] = 5
            code_x[base] = right
            write_position = 1
            copies = 1
        for copy_index in range(copies):
            copy_node = left
            if kind == 3 or kind == 4:
                if copy_index == 1:
                    copy_node = right
            if kind == 5:
                if copy_index >= right:
                    code_op[base + write_position] = 3
                    code_x[base + write_position] = write_position + 1
                    code_y[base + write_position] = code_size[left] * high + high - right
                    if node_greedy[node_index] == 0:
                        swap_target = code_x[base + write_position]
                        code_x[base + write_position] = code_y[base + write_position]
                        code_y[base + write_position] = swap_target
                    write_position += 1
            source_base = 513 * copy_node
            copy_start = write_position
            for instruction_index in range(code_size[copy_node]):
                source = source_base + instruction_index
                destination = base + write_position
                code_op[destination] = code_op[source]
                code_x[destination] = code_x[source]
                code_y[destination] = code_y[source]
                if code_op[source] == 3 or code_op[source] == 4:
                    code_x[destination] += copy_start
                if code_op[source] == 3:
                    code_y[destination] += copy_start
                write_position += 1
            if kind == 4:
                if copy_index == 0:
                    code_op[base + write_position] = 4
                    code_x[base + write_position] = code_size[left] + code_size[right] + 2
                    write_position += 1
        if kind == 1 or kind == 2 or kind == 9 or (kind == 10):
            code_op[base] = kind
            code_x[base] = left
            write_position = 1
        if kind == 6:
            code_op[base + write_position] = 6
            code_x[base + write_position] = right
            write_position += 1
        if kind == 7 or kind == 8:
            code_op[base] = kind
            code_x[base] = left
            code_y[base] = right
            write_position = 1
        code_size[node_index] = write_position
        code_op[base + write_position] = 0
    frame_positive = [0] * 3
    frame_history = [0] * 3
    saved_history = [0] * 768
    history_parent = [0] * 140000
    history_group_id = [0] * 140000
    history_start = [0] * 140000
    history_end = [0] * 140000
    history_reverse = [0] * 8192
    history_count = 0
    answer_history = 0
    frame_node = [0] * 3
    frame_pc = [0] * 3
    frame_cursor = [0] * 3
    frame_caps = [0] * 18
    frame_stack = [0] * 3
    saved_pc = [0] * 768
    saved_cursor = [0] * 768
    saved_caps = [0] * 4608
    found = 0
    match_start = -1
    match_end = -1
    answer_caps = [0] * 6
    for search_start in range(text_length + 1):
        if mode == 1 and search_start > 0:
            break
        frame = 0
        frame_node[0] = node_count - 1
        frame_pc[0] = 0
        frame_cursor[0] = search_start
        frame_stack[0] = 0
        frame_history[0] = 0
        for capture_index in range(6):
            frame_caps[capture_index] = -1
        outcome = 0
        while outcome == 0:
            active_node = frame_node[frame]
            pc = frame_pc[frame]
            cursor = frame_cursor[frame]
            location = 513 * active_node + pc
            operation = code_op[location]
            argument = code_x[location]
            branch = code_y[location]
            failed = 0
            succeeded = 0
            if operation == 0:
                if frame == 0 and mode == 1 and (cursor != text_length):
                    failed = 1
                else:
                    succeeded = 1
            elif operation == 1:
                if cursor >= text_length:
                    failed = 1
                elif text_values[cursor] != argument:
                    failed = 1
                else:
                    frame_cursor[frame] += 1
                    frame_pc[frame] += 1
            elif operation == 2:
                if cursor >= text_length:
                    failed = 1
                else:
                    frame_cursor[frame] += 1
                    frame_pc[frame] += 1
            elif operation == 3:
                slot = 256 * frame + frame_stack[frame]
                saved_history[slot] = frame_history[frame]
                saved_pc[slot] = branch
                saved_cursor[slot] = cursor
                for capture_index in range(6):
                    saved_caps[slot * 6 + capture_index] = frame_caps[frame * 6 + capture_index]
                frame_stack[frame] += 1
                frame_pc[frame] = argument
            elif operation == 4:
                frame_pc[frame] = argument
            elif operation == 5:
                frame_caps[frame * 6 + 2 * argument] = cursor
                frame_caps[frame * 6 + 2 * argument + 1] = -1
                frame_pc[frame] += 1
            elif operation == 6:
                frame_caps[frame * 6 + 2 * argument + 1] = cursor
                history_count += 1
                history_parent[history_count] = frame_history[frame]
                history_group_id[history_count] = argument
                history_start[history_count] = frame_caps[frame * 6 + 2 * argument]
                history_end[history_count] = cursor
                frame_history[frame] = history_count
                frame_pc[frame] += 1
            elif operation == 7:
                capture_start = frame_caps[frame * 6 + 2 * argument]
                capture_end = frame_caps[frame * 6 + 2 * argument + 1]
                if capture_start < 0 or capture_end < capture_start:
                    failed = 1
                elif cursor + capture_end - capture_start > text_length:
                    failed = 1
                else:
                    for compare_index in range(capture_end - capture_start):
                        if text_values[cursor + compare_index] != text_values[capture_start + compare_index]:
                            failed = 1
                    if failed == 0:
                        frame_cursor[frame] += capture_end - capture_start
                        frame_pc[frame] += 1
            elif operation == 8:
                frame_pc[frame] += 1
                frame += 1
                frame_node[frame] = argument
                frame_pc[frame] = 0
                frame_cursor[frame] = cursor
                frame_stack[frame] = 0
                frame_positive[frame] = branch
                frame_history[frame] = frame_history[frame - 1]
                for capture_index in range(6):
                    frame_caps[frame * 6 + capture_index] = frame_caps[(frame - 1) * 6 + capture_index]
                continue
            elif operation == 9:
                if cursor == 0:
                    frame_pc[frame] += 1
                else:
                    failed = 1
            elif operation == 10:
                if cursor == text_length:
                    frame_pc[frame] += 1
                else:
                    failed = 1
            else:
                failed = 1
            terminal = 0
            if succeeded == 1:
                terminal = 1
            if failed == 1:
                terminal = 2
            while terminal != 0:
                if terminal == 2 and frame_stack[frame] > 0:
                    frame_stack[frame] -= 1
                    slot = 256 * frame + frame_stack[frame]
                    frame_pc[frame] = saved_pc[slot]
                    frame_cursor[frame] = saved_cursor[slot]
                    frame_history[frame] = saved_history[slot]
                    for capture_index in range(6):
                        frame_caps[frame * 6 + capture_index] = saved_caps[slot * 6 + capture_index]
                    terminal = 0
                elif frame == 0:
                    outcome = terminal
                    if terminal == 1:
                        found = 1
                        match_start = search_start
                        match_end = frame_cursor[0]
                        answer_history = frame_history[0]
                        for capture_index in range(6):
                            answer_caps[capture_index] = frame_caps[capture_index]
                    terminal = 0
                else:
                    positive = frame_positive[frame]
                    if terminal == 1 and positive == 1:
                        frame_history[frame - 1] = frame_history[frame]
                        for capture_index in range(6):
                            frame_caps[(frame - 1) * 6 + capture_index] = frame_caps[frame * 6 + capture_index]
                    frame -= 1
                    if terminal == 1 and positive == 1:
                        terminal = 0
                    elif terminal == 2 and positive == 0:
                        terminal = 0
                    else:
                        terminal = 2
        if found == 1:
            break
    if found == 0:
        emit(0)
    else:
        emit(1)
        emit(match_start)
        emit(match_end)
        for capture_index in range(6):
            emit(answer_caps[capture_index])
        history_length = 0
        history_cursor = answer_history
        while history_cursor != 0:
            history_reverse[history_length] = history_cursor
            history_length += 1
            history_cursor = history_parent[history_cursor]
        for history_group in range(3):
            group_count = 0
            for history_index in range(history_length):
                entry = history_reverse[history_index]
                if history_group_id[entry] == history_group:
                    group_count += 1
            emit(group_count)
            for history_index in range(history_length):
                entry = history_reverse[history_length - history_index - 1]
                if history_group_id[entry] == history_group:
                    emit(history_start[entry])
                    emit(history_end[entry])
    return " ".join(output)
