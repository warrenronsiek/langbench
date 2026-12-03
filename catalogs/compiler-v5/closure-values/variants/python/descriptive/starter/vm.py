def run_ir(line):
    output = []
    def emit(value):
        output.append(str(value))
    if not isinstance(line,str):
        return "IR_ERROR TOKEN"
    try:
        encoded_length = len(line.encode("utf-8"))
    except UnicodeEncodeError:
        return "IR_ERROR TOKEN"
    if encoded_length > 16384:
        return "IR_ERROR SIZE"
    if any(character not in "0123456789- \t\r\n" for character in line):
        return "IR_ERROR TOKEN"
    parts = line.split()
    if len(parts) > 8192:
        return "IR_ERROR SIZE"
    tokens = []
    for part in parts:
        digits = part[1:] if part.startswith("-") else part
        if not digits or len(digits) > 10 or not digits.isdecimal():
            return "IR_ERROR TOKEN"
        number = int(part)
        if number < -1000000000 or number > 1000000000:
            return "IR_ERROR TOKEN"
        tokens.append(number)
    input_count = len(tokens)
    ir_error = 0
    node_count = 0
    fuel = 0
    binder_count = 0
    function_count = 0
    if input_count < 5:
        ir_error = 4
    else:
        node_count = tokens[1]
        fuel = tokens[2]
        binder_count = tokens[3]
        function_count = tokens[4]
        if tokens[0] != 1 or node_count < 1 or node_count > 48 or (fuel < 0) or (fuel > 300) or (binder_count < 0) or (binder_count > 3 * node_count) or (function_count < 1) or (function_count > node_count + 1):
            ir_error = 3
    if ir_error != 0:
        binder_count = 0
        function_count = 0
    binder_ids = [0] * 144
    binder_owners = [0] * 144
    binder_boxed = [0] * 144
    binder_lookup = [0] * 144
    for binder_index in range(144):
        binder_lookup[binder_index] = -1
    cursor = 5
    previous_binder = -1
    for binder_index in range(binder_count):
        if ir_error == 0:
            if cursor + 3 > input_count:
                ir_error = 4
            else:
                binder_id = tokens[cursor]
                owner = tokens[cursor + 1]
                boxed = tokens[cursor + 2]
                cursor += 3
                if binder_id <= previous_binder or binder_id >= 3 * node_count or owner < 0 or (owner >= function_count) or (boxed < 0) or (boxed > 1):
                    ir_error = 5
                else:
                    binder_ids[binder_index] = binder_id
                    binder_owners[binder_index] = owner
                    binder_boxed[binder_index] = boxed
                    binder_lookup[binder_id] = binder_index
                    previous_binder = binder_id
    function_sources = [0] * 49
    function_parameters = [0] * 49
    function_local_starts = [0] * 49
    function_local_counts = [0] * 49
    function_capture_starts = [0] * 49
    function_capture_counts = [0] * 49
    function_code_starts = [0] * 49
    function_code_counts = [0] * 49
    local_binders = [0] * 8192
    capture_binders = [0] * 8192
    code_opcodes = [0] * 4096
    code_operands = [0] * 4096
    local_total = 0
    capture_total = 0
    code_total = 0
    previous_source = -1
    for function_index in range(function_count):
        if ir_error == 0:
            if cursor + 3 > input_count:
                ir_error = 4
            else:
                source = tokens[cursor]
                parameter = tokens[cursor + 1]
                local_count = tokens[cursor + 2]
                cursor += 3
                if function_index == 0:
                    if source != -1 or parameter != -1:
                        ir_error = 6
                else:
                    if source < 0 or source >= node_count or source <= previous_source or (parameter != 3 * source):
                        ir_error = 6
                    previous_source = source
                if local_count < 0 or local_count > binder_count or local_total + local_count > 8192:
                    ir_error = 6
                if ir_error == 0 and cursor + local_count + 1 > input_count:
                    ir_error = 4
                if ir_error == 0:
                    function_sources[function_index] = source
                    function_parameters[function_index] = -1
                    function_local_starts[function_index] = local_total
                    function_local_counts[function_index] = local_count
                    expected_locals = 0
                    for binder_index in range(binder_count):
                        if binder_owners[binder_index] == function_index:
                            expected_locals += 1
                    if expected_locals != local_count:
                        ir_error = 6
                    previous_binder = -1
                    for slot in range(local_count):
                        binder_id = tokens[cursor]
                        cursor += 1
                        if binder_id < 0 or binder_id <= previous_binder or binder_id >= 3 * node_count:
                            ir_error = 5
                        elif binder_lookup[binder_id] < 0:
                            ir_error = 5
                        else:
                            binder_index = binder_lookup[binder_id]
                            if binder_owners[binder_index] != function_index:
                                ir_error = 6
                            local_binders[local_total + slot] = binder_index
                            if binder_id == parameter:
                                function_parameters[function_index] = slot
                        previous_binder = binder_id
                    local_total += local_count
                    if function_index > 0 and function_parameters[function_index] < 0:
                        ir_error = 6
                    capture_count = tokens[cursor]
                    cursor += 1
                    if capture_count < 0 or capture_count > binder_count or capture_total + capture_count > 8192 or (function_index == 0 and capture_count != 0):
                        ir_error = 6
                    if ir_error == 0 and cursor + capture_count + 1 > input_count:
                        ir_error = 4
                    if ir_error == 0:
                        function_capture_starts[function_index] = capture_total
                        function_capture_counts[function_index] = capture_count
                        previous_binder = -1
                        for slot in range(capture_count):
                            binder_id = tokens[cursor]
                            cursor += 1
                            if binder_id < 0 or binder_id <= previous_binder or binder_id >= 3 * node_count:
                                ir_error = 5
                            elif binder_lookup[binder_id] < 0:
                                ir_error = 5
                            else:
                                binder_index = binder_lookup[binder_id]
                                if binder_owners[binder_index] == function_index:
                                    ir_error = 6
                                capture_binders[capture_total + slot] = binder_index
                            previous_binder = binder_id
                        capture_total += capture_count
                        code_count = tokens[cursor]
                        cursor += 1
                        if code_count < 1 or code_count > 4096 or code_total + code_count > 4096:
                            ir_error = 6
                        if ir_error == 0 and cursor + 2 * code_count > input_count:
                            ir_error = 4
                        if ir_error == 0:
                            function_code_starts[function_index] = code_total
                            function_code_counts[function_index] = code_count
                            for instruction in range(code_count):
                                code_opcodes[code_total + instruction] = tokens[cursor]
                                code_operands[code_total + instruction] = tokens[cursor + 1]
                                cursor += 2
                            code_total += code_count
                            if code_opcodes[code_total - 1] != 30 or code_operands[code_total - 1] != 0:
                                ir_error = 6
    if ir_error == 0 and cursor != input_count:
        ir_error = 4
    for function_index in range(function_count):
        if ir_error == 0:
            for instruction in range(function_code_counts[function_index]):
                opcode = code_opcodes[function_code_starts[function_index] + instruction]
                operand = code_operands[function_code_starts[function_index] + instruction]
                if opcode < 0 or opcode > 31:
                    ir_error = 7
                elif opcode == 0:
                    if operand < 0 or operand >= node_count:
                        ir_error = 8
                elif opcode == 1:
                    if operand < -1000 or operand > 1000:
                        ir_error = 8
                elif opcode == 2:
                    if operand < 0 or operand > 1:
                        ir_error = 8
                elif opcode == 4 or opcode == 8 or opcode == 9 or (opcode == 31):
                    if operand < 0 or operand >= function_local_counts[function_index]:
                        ir_error = 8
                    elif opcode == 9 or opcode == 31:
                        if binder_boxed[local_binders[function_local_starts[function_index] + operand]] != 1:
                            ir_error = 8
                elif opcode == 5 or opcode == 10:
                    if operand < 0 or operand >= function_capture_counts[function_index]:
                        ir_error = 8
                    elif opcode == 10:
                        if binder_boxed[capture_binders[function_capture_starts[function_index] + operand]] != 1:
                            ir_error = 8
                elif opcode == 12:
                    if operand < 1 or operand >= function_count:
                        ir_error = 8
                elif opcode == 20 or opcode == 21:
                    if operand < 0 or operand >= function_code_counts[function_index]:
                        ir_error = 8
                elif operand != 0:
                    ir_error = 8
    value_kinds = [0] * 4096
    value_first = [0] * 4096
    value_second = [0] * 4096
    value_sizes = [0] * 4096
    value_environments = [0] * 4096
    value_kinds[0] = 2
    value_sizes[0] = 1
    value_count = 1
    closure_captures = [0] * 8192
    closure_capture_count = 0
    local_values = [0] * 16384
    local_value_count = 0
    stack_values = [0] * 4096
    stack_count = 0
    frame_functions = [0] * 512
    frame_pcs = [0] * 512
    frame_bases = [0] * 512
    frame_locals = [0] * 512
    frame_captures = [0] * 512
    frame_count = 1
    if ir_error == 0:
        local_value_count = function_local_counts[0]
        for slot in range(local_value_count):
            local_values[slot] = -1
    heap_values = [0] * 32
    heap_count = 0
    trace_values = [0] * 300
    trace_count = 0
    language_error = 0
    dispatches = 0
    finished = 0
    result = 0
    while ir_error == 0 and language_error == 0 and (finished == 0):
        if dispatches >= 100000:
            ir_error = 12
        else:
            dispatches += 1
            frame_index = frame_count - 1
            function_index = frame_functions[frame_index]
            pc = frame_pcs[frame_index]
            if pc < 0 or pc >= function_code_counts[function_index]:
                ir_error = 6
            else:
                opcode = code_opcodes[function_code_starts[function_index] + pc]
                operand = code_operands[function_code_starts[function_index] + pc]
                frame_pcs[frame_index] = pc + 1
                needed = 0
                if opcode == 6 or opcode == 7 or opcode == 8 or (opcode == 9) or (opcode == 10) or (opcode == 15) or (opcode == 16) or (opcode == 17) or (opcode == 18) or (opcode == 20) or (opcode == 22) or (opcode == 23) or (opcode == 29) or (opcode == 30):
                    needed = 1
                elif opcode == 13 or opcode == 14 or opcode == 19 or (opcode >= 24 and opcode <= 28):
                    needed = 2
                elif opcode == 12:
                    needed = function_capture_counts[operand]
                if stack_count - frame_bases[frame_index] < needed:
                    ir_error = 9
                new_kind = -1
                new_first = 0
                new_second = 0
                new_size = 1
                new_environment = 0
                push_result = 0
                if ir_error == 0:
                    if needed == 1:
                        left_value = stack_values[stack_count - 1]
                    elif needed == 2:
                        left_value = stack_values[stack_count - 2]
                        right_value = stack_values[stack_count - 1]
                    if opcode == 0:
                        if fuel == 0:
                            language_error = 1
                        else:
                            fuel -= 1
                    elif opcode == 1 or opcode == 2:
                        new_kind = opcode - 1
                        new_first = operand
                        push_result = 1
                    elif opcode == 3:
                        result = 0
                        push_result = 1
                    elif opcode == 4 or opcode == 5:
                        if opcode == 4:
                            result = local_values[frame_locals[frame_index] + operand]
                        else:
                            result = closure_captures[frame_captures[frame_index] + operand]
                        if result < 0:
                            ir_error = 10
                        else:
                            push_result = 1
                    elif opcode == 6:
                        stack_count -= 1
                        if value_kinds[left_value] != 6 or value_first[left_value] < 0:
                            ir_error = 10
                        else:
                            result = value_first[left_value]
                            push_result = 1
                    elif opcode == 7:
                        stack_count -= 1
                        if value_kinds[left_value] == 6:
                            ir_error = 10
                        else:
                            new_kind = 6
                            new_first = left_value
                            push_result = 1
                    elif opcode == 8:
                        stack_count -= 1
                        binder_index = local_binders[function_local_starts[function_index] + operand]
                        if binder_boxed[binder_index] == 1 and value_kinds[left_value] != 6 or (binder_boxed[binder_index] == 0 and value_kinds[left_value] == 6):
                            ir_error = 10
                        else:
                            local_values[frame_locals[frame_index] + operand] = left_value
                    elif opcode == 9 or opcode == 10:
                        stack_count -= 1
                        if opcode == 9:
                            box_value = local_values[frame_locals[frame_index] + operand]
                        else:
                            box_value = closure_captures[frame_captures[frame_index] + operand]
                        if box_value < 0:
                            ir_error = 10
                        elif value_kinds[box_value] != 6 or value_kinds[left_value] == 6:
                            ir_error = 10
                        else:
                            value_first[box_value] = left_value
                    elif opcode == 11:
                        language_error = 2
                    elif opcode == 12:
                        capture_count = function_capture_counts[operand]
                        if closure_capture_count + capture_count > 8192:
                            ir_error = 11
                        else:
                            for slot in range(capture_count):
                                capture_value = stack_values[stack_count - capture_count + slot]
                                binder_index = capture_binders[function_capture_starts[operand] + slot]
                                if binder_boxed[binder_index] == 1 and value_kinds[capture_value] != 6 or (binder_boxed[binder_index] == 0 and value_kinds[capture_value] == 6):
                                    ir_error = 10
                                closure_captures[closure_capture_count + slot] = capture_value
                            stack_count -= capture_count
                            new_kind = 3
                            new_first = operand
                            new_environment = closure_capture_count
                            closure_capture_count += capture_count
                            push_result = 1
                    elif opcode == 13:
                        stack_count -= 2
                        if value_kinds[left_value] == 6 or value_kinds[right_value] == 6:
                            ir_error = 10
                        elif value_kinds[left_value] != 3:
                            language_error = 3
                        else:
                            callee_function = value_first[left_value]
                            callee_locals = function_local_counts[callee_function]
                            if frame_count >= 512 or local_value_count + callee_locals > 16384:
                                ir_error = 11
                            else:
                                frame_functions[frame_count] = callee_function
                                frame_pcs[frame_count] = 0
                                frame_bases[frame_count] = stack_count
                                frame_locals[frame_count] = local_value_count
                                frame_captures[frame_count] = value_environments[left_value]
                                for slot in range(callee_locals):
                                    local_values[local_value_count + slot] = -1
                                parameter_slot = function_parameters[callee_function]
                                parameter_binder = local_binders[function_local_starts[callee_function] + parameter_slot]
                                if binder_boxed[parameter_binder] == 1:
                                    if value_count >= 4096:
                                        ir_error = 11
                                    else:
                                        value_kinds[value_count] = 6
                                        value_first[value_count] = right_value
                                        value_sizes[value_count] = 1
                                        local_values[local_value_count + parameter_slot] = value_count
                                        value_count += 1
                                else:
                                    local_values[local_value_count + parameter_slot] = right_value
                                local_value_count += callee_locals
                                frame_count += 1
                    elif opcode == 14:
                        stack_count -= 2
                        if value_kinds[left_value] == 6 or value_kinds[right_value] == 6:
                            ir_error = 10
                        else:
                            new_size = 1 + value_sizes[left_value] + value_sizes[right_value]
                            if new_size > 63:
                                language_error = 5
                            else:
                                new_kind = 5
                                new_first = left_value
                                new_second = right_value
                                push_result = 1
                    elif opcode == 15 or opcode == 16:
                        stack_count -= 1
                        if value_kinds[left_value] == 6:
                            ir_error = 10
                        elif value_kinds[left_value] != 5:
                            language_error = 3
                        else:
                            result = value_first[left_value]
                            if opcode == 16:
                                result = value_second[left_value]
                            push_result = 1
                    elif opcode == 17:
                        stack_count -= 1
                        if value_kinds[left_value] == 6:
                            ir_error = 10
                        elif heap_count == 32:
                            language_error = 4
                        else:
                            heap_values[heap_count] = left_value
                            new_kind = 4
                            new_first = heap_count
                            heap_count += 1
                            push_result = 1
                    elif opcode == 18:
                        stack_count -= 1
                        if value_kinds[left_value] == 6:
                            ir_error = 10
                        elif value_kinds[left_value] != 4:
                            language_error = 3
                        else:
                            result = heap_values[value_first[left_value]]
                            push_result = 1
                    elif opcode == 19:
                        stack_count -= 2
                        if value_kinds[left_value] == 6 or value_kinds[right_value] == 6:
                            ir_error = 10
                        elif value_kinds[left_value] != 4:
                            language_error = 3
                        else:
                            heap_values[value_first[left_value]] = right_value
                            result = 0
                            push_result = 1
                    elif opcode == 20:
                        stack_count -= 1
                        if value_kinds[left_value] == 6:
                            ir_error = 10
                        elif value_kinds[left_value] != 1:
                            language_error = 3
                        elif value_first[left_value] == 0:
                            frame_pcs[frame_index] = operand
                    elif opcode == 21:
                        frame_pcs[frame_index] = operand
                    elif opcode == 22:
                        stack_count -= 1
                    elif opcode == 23:
                        if value_kinds[left_value] == 6:
                            ir_error = 10
                        elif trace_count >= 300:
                            ir_error = 11
                        else:
                            trace_values[trace_count] = left_value
                            trace_count += 1
                    elif opcode >= 24 and opcode <= 28:
                        stack_count -= 2
                        if value_kinds[left_value] == 6 or value_kinds[right_value] == 6:
                            ir_error = 10
                        elif value_kinds[left_value] != 0 or value_kinds[right_value] != 0:
                            language_error = 3
                        else:
                            a = value_first[left_value]
                            b = value_first[right_value]
                            new_kind = 0
                            if opcode == 24:
                                new_first = max(-1000, min(1000, a + b))
                            elif opcode == 25:
                                new_first = max(-1000, min(1000, a - b))
                            elif opcode == 26:
                                new_first = max(-1000, min(1000, a * b))
                            elif opcode == 27:
                                new_kind = 1
                                if a < b:
                                    new_first = 1
                            else:
                                new_kind = 1
                                if a == b:
                                    new_first = 1
                            push_result = 1
                    elif opcode == 29:
                        stack_count -= 1
                        if value_kinds[left_value] == 6:
                            ir_error = 10
                        elif value_kinds[left_value] != 1:
                            language_error = 3
                        else:
                            new_kind = 1
                            new_first = 1 - value_first[left_value]
                            push_result = 1
                    elif opcode == 30:
                        if stack_count != frame_bases[frame_index] + 1:
                            ir_error = 9
                        elif value_kinds[left_value] == 6:
                            ir_error = 10
                        else:
                            result = left_value
                            stack_count -= 1
                            local_value_count = frame_locals[frame_index]
                            frame_count -= 1
                            if frame_count == 0:
                                finished = 1
                            else:
                                push_result = 1
                    elif opcode == 31:
                        if value_count >= 4096:
                            ir_error = 11
                        else:
                            value_kinds[value_count] = 6
                            value_first[value_count] = -1
                            value_sizes[value_count] = 1
                            local_values[frame_locals[frame_index] + operand] = value_count
                            value_count += 1
                    if ir_error == 0 and language_error == 0:
                        if new_kind >= 0:
                            if value_count >= 4096:
                                ir_error = 11
                            else:
                                value_kinds[value_count] = new_kind
                                value_first[value_count] = new_first
                                value_second[value_count] = new_second
                                value_sizes[value_count] = new_size
                                value_environments[value_count] = new_environment
                                result = value_count
                                value_count += 1
                        if push_result == 1 and ir_error == 0:
                            if stack_count >= 4096:
                                ir_error = 11
                            else:
                                stack_values[stack_count] = result
                                stack_count += 1
    if ir_error != 0:
        emit('IR_ERROR')
        if ir_error == 3:
            emit('HEADER')
        elif ir_error == 4:
            emit('LENGTH')
        elif ir_error == 5:
            emit('BINDER')
        elif ir_error == 6:
            emit('FUNCTION')
        elif ir_error == 7:
            emit('OPCODE')
        elif ir_error == 8:
            emit('OPERAND')
        elif ir_error == 9:
            emit('STACK')
        elif ir_error == 10:
            emit('STORAGE')
        elif ir_error == 11:
            emit('RESOURCE')
        else:
            emit('GUARD')
        return " ".join(output)
    emit('IR')
    for token_index in range(input_count):
        emit(tokens[token_index])
    emit('RUN')
    if language_error == 0:
        emit('OK')
    else:
        emit('ERROR')
        if language_error == 1:
            emit('FUEL')
        elif language_error == 2:
            emit('UNBOUND')
        elif language_error == 3:
            emit('TYPE')
        elif language_error == 4:
            emit('HEAP')
        else:
            emit('VALUE')
    print_stack = [0] * 64
    print_count = 0
    if language_error == 0:
        print_stack[0] = result
        print_count = 1
    section = 0
    trace_index = 0
    heap_index = 0
    while section < 3:
        while print_count > 0:
            print_count -= 1
            print_value = print_stack[print_count]
            print_kind = value_kinds[print_value]
            if print_kind == 0:
                emit('I')
                emit(value_first[print_value])
            elif print_kind == 1:
                emit('B')
                emit(value_first[print_value])
            elif print_kind == 2:
                emit('U')
            elif print_kind == 3:
                emit('C')
                emit(function_sources[value_first[print_value]])
            elif print_kind == 4:
                emit('R')
                emit(value_first[print_value])
            else:
                emit('P')
                print_stack[print_count] = value_second[print_value]
                print_count += 1
                print_stack[print_count] = value_first[print_value]
                print_count += 1
        if section == 0:
            emit('F')
            emit(fuel)
            emit('T')
            emit(trace_count)
            section = 1
        elif section == 1:
            if trace_index < trace_count:
                print_stack[0] = trace_values[trace_index]
                print_count = 1
                trace_index += 1
            else:
                emit('H')
                emit(heap_count)
                section = 2
        elif heap_index < heap_count:
            emit(heap_index)
            print_stack[0] = heap_values[heap_index]
            print_count = 1
            heap_index += 1
        else:
            section = 3
    return " ".join(output)
