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
        if kind == 6 or kind == 7 or kind == 8:
            code_op[base] = 12
            write_position = 1
        code_size[node_index] = write_position
        code_op[base + write_position] = 0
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
                saved_pc[slot] = branch
                saved_cursor[slot] = cursor
                for capture_index in range(6):
                    saved_caps[slot * 6 + capture_index] = frame_caps[frame * 6 + capture_index]
                frame_stack[frame] += 1
                frame_pc[frame] = argument
            elif operation == 4:
                frame_pc[frame] = argument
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
            if succeeded == 1:
                found = 1
                match_start = search_start
                match_end = cursor
                for capture_index in range(6):
                    answer_caps[capture_index] = frame_caps[capture_index]
                outcome = 1
            if failed == 1:
                if frame_stack[frame] > 0:
                    frame_stack[frame] -= 1
                    slot = 256 * frame + frame_stack[frame]
                    frame_pc[frame] = saved_pc[slot]
                    frame_cursor[frame] = saved_cursor[slot]
                    for capture_index in range(6):
                        frame_caps[frame * 6 + capture_index] = saved_caps[slot * 6 + capture_index]
                else:
                    outcome = 2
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
        for history_group in range(3):
            emit(0)
    return " ".join(output)
