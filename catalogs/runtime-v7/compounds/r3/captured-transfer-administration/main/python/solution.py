def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    node_count = tokens[0]
    fuel = tokens[1]
    node_kinds = [0] * 48
    node_payloads = [0] * 48
    node_left = [0] * 48
    node_right = [0] * 48
    node_extra = [0] * 48
    for node_index in range(node_count):
        node_kinds[node_index] = tokens[2 + 5 * node_index]
        node_payloads[node_index] = tokens[3 + 5 * node_index]
        node_left[node_index] = tokens[4 + 5 * node_index]
        node_right[node_index] = tokens[5 + 5 * node_index]
        node_extra[node_index] = tokens[6 + 5 * node_index]
    value_kinds = [0] * 1024
    value_first = [0] * 1024
    value_second = [0] * 1024
    value_environments = [0] * 1024
    value_sizes = [0] * 1024
    value_kinds[0] = 2
    value_sizes[0] = 1
    value_count = 1
    binding_names = [0] * 1024
    binding_values = [0] * 1024
    binding_parents = [0] * 1024
    binding_count = 0
    heap_values = [0] * 32
    heap_count = 0
    trace_values = [0] * 300
    trace_count = 0
    frame_nodes = [0] * 512
    frame_environments = [0] * 512
    frame_phases = [0] * 512
    frame_saved_values = [0] * 512
    frame_local_environments = [0] * 512
    frame_nodes[0] = node_count - 1
    frame_environments[0] = -1
    frame_count = 1
    result = 0
    error = 0
    while frame_count > 0 and error == 0:
        frame_index = frame_count - 1
        node_index = frame_nodes[frame_index]
        kind = node_kinds[node_index]
        payload = node_payloads[node_index]
        environment = frame_environments[frame_index]
        phase = frame_phases[frame_index]
        finished = 0
        pending = 0
        next_node = 0
        next_environment = environment
        new_kind = -1
        new_first = 0
        new_second = 0
        new_environment = -1
        new_size = 1
        if phase == 0:
            if fuel == 0:
                error = 1
            else:
                fuel -= 1
                if kind == 0 or kind == 1:
                    new_kind = kind
                    new_first = payload
                    finished = 1
                elif kind == 2:
                    result = 0
                    finished = 1
                elif kind == 3:
                    binding = environment
                    while binding >= 0 and binding_names[binding] != payload:
                        binding = binding_parents[binding]
                    if binding < 0:
                        error = 2
                    else:
                        result = binding_values[binding]
                    finished = 1
                elif kind == 4:
                    new_kind = 3
                    new_first = node_index
                    new_environment = environment
                    finished = 1
                else:
                    frame_phases[frame_index] = 1
                    next_node = node_left[node_index]
                    pending = 1
                    if kind == 8:
                        binding_names[binding_count] = payload % 8
                        binding_values[binding_count] = 0
                        binding_parents[binding_count] = environment
                        binding_count += 1
                        binding_names[binding_count] = quotient(payload, 8)
                        binding_values[binding_count] = 0
                        binding_parents[binding_count] = binding_count - 1
                        binding_count += 1
                        next_environment = binding_count - 1
                        frame_local_environments[frame_index] = next_environment
        elif phase == 1:
            frame_phases[frame_index] = 2
            if kind == 6:
                binding_names[binding_count] = payload
                binding_values[binding_count] = result
                binding_parents[binding_count] = environment
                next_environment = binding_count
                binding_count += 1
                next_node = node_right[node_index]
                pending = 1
            elif kind == 7:
                binding = environment
                while binding >= 0 and binding_names[binding] != payload:
                    binding = binding_parents[binding]
                if binding < 0:
                    error = 2
                else:
                    binding_values[binding] = result
                    result = 0
                finished = 1
            elif kind == 8:
                local_environment = frame_local_environments[frame_index]
                binding_values[local_environment - 1] = result
                next_environment = local_environment
                next_node = node_right[node_index]
                pending = 1
            elif kind == 10 or kind == 11:
                if value_kinds[result] != 5:
                    error = 3
                elif kind == 10:
                    result = value_first[result]
                else:
                    result = value_second[result]
                finished = 1
            elif kind == 12:
                if heap_count == 32:
                    error = 4
                else:
                    heap_values[heap_count] = result
                    new_kind = 4
                    new_first = heap_count
                    heap_count += 1
                finished = 1
            elif kind == 13:
                if value_kinds[result] != 4:
                    error = 3
                else:
                    result = heap_values[value_first[result]]
                finished = 1
            elif kind == 15:
                if value_kinds[result] != 1:
                    error = 3
                else:
                    next_node = node_extra[node_index]
                    if value_first[result] == 1:
                        next_node = node_right[node_index]
                    pending = 1
            elif kind == 17:
                trace_values[trace_count] = result
                trace_count += 1
                finished = 1
            elif kind == 23:
                if value_kinds[result] != 1:
                    error = 3
                else:
                    new_kind = 1
                    new_first = 1 - value_first[result]
                finished = 1
            else:
                frame_saved_values[frame_index] = result
                next_node = node_right[node_index]
                pending = 1
        elif phase == 2:
            frame_phases[frame_index] = 3
            left_value = frame_saved_values[frame_index]
            right_value = result
            if kind == 6 or kind == 15 or kind == 16:
                finished = 1
            elif kind == 8:
                local_environment = frame_local_environments[frame_index]
                binding_values[local_environment] = result
                next_environment = local_environment
                next_node = node_extra[node_index]
                pending = 1
            elif kind == 5:
                if value_kinds[left_value] != 3:
                    error = 3
                else:
                    lambda_node = value_first[left_value]
                    binding_names[binding_count] = node_payloads[lambda_node]
                    binding_values[binding_count] = right_value
                    binding_parents[binding_count] = value_environments[left_value]
                    next_environment = binding_count
                    binding_count += 1
                    next_node = node_left[lambda_node]
                    pending = 1
            elif kind == 9:
                new_size = 1 + value_sizes[left_value] + value_sizes[right_value]
                if new_size > 63:
                    error = 5
                else:
                    new_kind = 5
                    new_first = left_value
                    new_second = right_value
                finished = 1
            elif kind == 14:
                if value_kinds[left_value] != 4:
                    error = 3
                else:
                    heap_values[value_first[left_value]] = right_value
                    result = 0
                finished = 1
            else:
                if value_kinds[left_value] != 0 or value_kinds[right_value] != 0:
                    error = 3
                else:
                    left_number = value_first[left_value]
                    right_number = value_first[right_value]
                    new_kind = 0
                    if kind == 18:
                        new_first = max(-1000, min(1000, left_number + right_number))
                    elif kind == 19:
                        new_first = max(-1000, min(1000, left_number - right_number))
                    elif kind == 20:
                        new_first = max(-1000, min(1000, left_number * right_number))
                    elif kind == 21:
                        new_kind = 1
                        if left_number < right_number:
                            new_first = 1
                    elif kind == 22:
                        new_kind = 1
                        if left_number == right_number:
                            new_first = 1
                finished = 1
        else:
            finished = 1
        if new_kind >= 0:
            value_kinds[value_count] = new_kind
            value_first[value_count] = new_first
            value_second[value_count] = new_second
            value_environments[value_count] = new_environment
            value_sizes[value_count] = new_size
            result = value_count
            value_count += 1
        if finished == 1:
            frame_count -= 1
        if pending == 1 and error == 0:
            frame_nodes[frame_count] = next_node
            frame_environments[frame_count] = next_environment
            frame_phases[frame_count] = 0
            frame_saved_values[frame_count] = 0
            frame_local_environments[frame_count] = 0
            frame_count += 1
    if error == 0:
        emit('OK')
    else:
        emit('ERROR')
        if error == 1:
            emit('FUEL')
        elif error == 2:
            emit('UNBOUND')
        elif error == 3:
            emit('TYPE')
        elif error == 4:
            emit('HEAP')
        else:
            emit('VALUE')
    print_stack = [0] * 64
    print_count = 0
    if error == 0:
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
                emit(value_first[print_value])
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

def compile_program(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    node_count = tokens[0]
    fuel = tokens[1]
    node_kind = [0] * 48
    node_name = [0] * 48
    node_left = [0] * 48
    node_right = [0] * 48
    node_extra = [0] * 48
    node_parent = [0] * 48
    node_owner = [0] * 48
    node_function = [0] * 48
    node_binding = [0] * 48
    binding_exists = [0] * 144
    binding_owner = [0] * 144
    binding_assigned = [0] * 144
    binding_captured = [0] * 144
    binding_boxed = [0] * 144
    function_source = [0] * 49
    function_parent = [0] * 49
    function_parameter = [0] * 49
    function_locals = [0] * 49
    function_captures = [0] * 49
    function_start = [0] * 49
    function_length = [0] * 49
    local_slot = [0] * 7056
    capture_slot = [0] * 7056
    capture_flag = [0] * 7056
    code_op = [0] * 1024
    code_arg = [0] * 1024
    frame_node = [0] * 64
    frame_phase = [0] * 64
    frame_jump = [0] * 64
    frame_end_jump = [0] * 64
    for node in range(node_count):
        node_kind[node] = tokens[2 + 5 * node]
        node_name[node] = tokens[3 + 5 * node]
        node_left[node] = tokens[4 + 5 * node]
        node_right[node] = tokens[5 + 5 * node]
        node_extra[node] = tokens[6 + 5 * node]
        node_parent[node] = -1
        node_function[node] = -1
        node_binding[node] = -1
    for node in range(node_count):
        if node_left[node] >= 0:
            node_parent[node_left[node]] = node
        if node_right[node] >= 0:
            node_parent[node_right[node]] = node
        if node_extra[node] >= 0:
            node_parent[node_extra[node]] = node
    function_count = 1
    function_source[0] = -1
    function_parameter[0] = -1
    function_parent[0] = -1
    for node in range(node_count):
        if node_kind[node] == 4:
            node_function[node] = function_count
            function_source[function_count] = node
            function_parameter[function_count] = 3 * node
            function_count += 1
    for node in range(node_count):
        ancestor = node_parent[node]
        owner = 0
        while ancestor >= 0:
            if node_kind[ancestor] == 4:
                owner = node_function[ancestor]
                break
            ancestor = node_parent[ancestor]
        node_owner[node] = owner
        if node_kind[node] == 4:
            binding = 3 * node
            binding_exists[binding] = 1
            binding_owner[binding] = node_function[node]
            function_parent[node_function[node]] = owner
        elif node_kind[node] == 6:
            binding = 3 * node
            binding_exists[binding] = 1
            binding_owner[binding] = owner
        elif node_kind[node] == 8:
            binding = 3 * node + 1
            binding_exists[binding] = 1
            binding_exists[binding + 1] = 1
            binding_owner[binding] = owner
            binding_owner[binding + 1] = owner
            binding_boxed[binding] = 1
            binding_boxed[binding + 1] = 1
    for node in range(node_count):
        if node_kind[node] != 3 and node_kind[node] != 7:
            continue
        descendant = node
        ancestor = node_parent[node]
        binding = -1
        while ancestor >= 0 and binding == -1:
            if node_kind[ancestor] == 4:
                if node_name[ancestor] == node_name[node]:
                    binding = 3 * ancestor
            elif node_kind[ancestor] == 6:
                if descendant == node_right[ancestor] and node_name[ancestor] == node_name[node]:
                    binding = 3 * ancestor
            elif node_kind[ancestor] == 8:
                if node_name[ancestor] % 8 == node_name[node]:
                    binding = 3 * ancestor + 1
                elif quotient(node_name[ancestor], 8) == node_name[node]:
                    binding = 3 * ancestor + 2
            descendant = ancestor
            ancestor = node_parent[ancestor]
        node_binding[node] = binding
        if binding >= 0:
            if node_kind[node] == 7:
                binding_assigned[binding] = 1
            owner = node_owner[node]
            while owner != binding_owner[binding]:
                capture_flag[owner * 144 + binding] = 1
                binding_captured[binding] = 1
                owner = function_parent[owner]
    binding_count = 0
    for binding in range(144):
        if binding_exists[binding] == 1:
            binding_count += 1
            if binding_assigned[binding] == 1 and binding_captured[binding] == 1:
                binding_boxed[binding] = 1
    for function_index in range(function_count):
        for binding in range(144):
            if binding_exists[binding] == 1 and binding_owner[binding] == function_index:
                local_slot[function_index * 144 + binding] = function_locals[function_index]
                function_locals[function_index] += 1
            if capture_flag[function_index * 144 + binding] == 1:
                capture_slot[function_index * 144 + binding] = function_captures[function_index]
                function_captures[function_index] += 1
    code_count = 0
    for function_index in range(function_count):
        function_start[function_index] = code_count
        root_node = node_count - 1
        if function_index > 0:
            root_node = node_left[function_source[function_index]]
        frame_count = 1
        frame_node[0] = root_node
        frame_phase[0] = 0
        while frame_count > 0:
            frame = frame_count - 1
            node = frame_node[frame]
            kind = node_kind[node]
            phase = frame_phase[frame]
            child = -1
            finished = 0
            if phase == 0:
                code_op[code_count] = 0
                code_arg[code_count] = node
                code_count += 1
                if kind == 0 or kind == 1 or kind == 2:
                    code_op[code_count] = kind + 1
                    code_arg[code_count] = node_name[node]
                    code_count += 1
                    finished = 1
                elif kind == 3:
                    binding = node_binding[node]
                    if binding == -1:
                        code_op[code_count] = 11
                        code_arg[code_count] = 0
                        code_count += 1
                    else:
                        code_op[code_count] = 4
                        code_arg[code_count] = local_slot[function_index * 144 + binding]
                        if binding_owner[binding] != function_index:
                            code_op[code_count] = 5
                            code_arg[code_count] = capture_slot[function_index * 144 + binding]
                        code_count += 1
                        if binding_boxed[binding] == 1:
                            code_op[code_count] = 6
                            code_arg[code_count] = 0
                            code_count += 1
                    finished = 1
                elif kind == 4:
                    created_function = node_function[node]
                    for binding in range(144):
                        if capture_flag[created_function * 144 + binding] == 1:
                            code_op[code_count] = 4
                            code_arg[code_count] = local_slot[function_index * 144 + binding]
                            if binding_owner[binding] != function_index:
                                code_op[code_count] = 5
                                code_arg[code_count] = capture_slot[function_index * 144 + binding]
                            code_count += 1
                    code_op[code_count] = 12
                    code_arg[code_count] = created_function
                    code_count += 1
                    finished = 1
                else:
                    frame_phase[frame] = 1
                    child = node_left[node]
                    if kind == 8:
                        binding = 3 * node + 1
                        code_op[code_count] = 31
                        code_arg[code_count] = local_slot[function_index * 144 + binding]
                        code_count += 1
                        code_op[code_count] = 31
                        code_arg[code_count] = local_slot[function_index * 144 + binding + 1]
                        code_count += 1
            elif phase == 1:
                if kind == 6:
                    binding = 3 * node
                    if binding_boxed[binding] == 1:
                        code_op[code_count] = 7
                        code_arg[code_count] = 0
                        code_count += 1
                    code_op[code_count] = 8
                    code_arg[code_count] = local_slot[function_index * 144 + binding]
                    code_count += 1
                    frame_phase[frame] = 2
                    child = node_right[node]
                elif kind == 7:
                    binding = node_binding[node]
                    if binding == -1:
                        code_op[code_count] = 11
                        code_arg[code_count] = 0
                        code_count += 1
                    else:
                        code_op[code_count] = 8
                        code_arg[code_count] = local_slot[function_index * 144 + binding]
                        if binding_boxed[binding] == 1:
                            if binding_owner[binding] == function_index:
                                code_op[code_count] = 9
                            else:
                                code_op[code_count] = 10
                                code_arg[code_count] = capture_slot[function_index * 144 + binding]
                        code_count += 1
                        code_op[code_count] = 3
                        code_arg[code_count] = 0
                        code_count += 1
                    finished = 1
                elif kind == 8:
                    code_op[code_count] = 9
                    code_arg[code_count] = local_slot[function_index * 144 + 3 * node + 1]
                    code_count += 1
                    frame_phase[frame] = 2
                    child = node_right[node]
                elif kind == 15:
                    frame_jump[frame] = code_count
                    code_op[code_count] = 20
                    code_arg[code_count] = 0
                    code_count += 1
                    frame_phase[frame] = 2
                    child = node_right[node]
                elif kind == 16:
                    code_op[code_count] = 22
                    code_arg[code_count] = 0
                    code_count += 1
                    frame_phase[frame] = 2
                    child = node_right[node]
                elif kind == 5 or kind == 9 or kind == 14 or (kind >= 18 and kind <= 22):
                    frame_phase[frame] = 2
                    child = node_right[node]
                else:
                    operation = 15
                    if kind == 11:
                        operation = 16
                    elif kind == 12:
                        operation = 17
                    elif kind == 13:
                        operation = 18
                    elif kind == 17:
                        operation = 23
                    elif kind == 23:
                        operation = 29
                    code_op[code_count] = operation
                    code_arg[code_count] = 0
                    code_count += 1
                    finished = 1
            elif phase == 2:
                if kind == 6 or kind == 16:
                    finished = 1
                elif kind == 8:
                    code_op[code_count] = 9
                    code_arg[code_count] = local_slot[function_index * 144 + 3 * node + 2]
                    code_count += 1
                    frame_phase[frame] = 3
                    child = node_extra[node]
                elif kind == 15:
                    frame_end_jump[frame] = code_count
                    code_op[code_count] = 21
                    code_arg[code_count] = 0
                    code_count += 1
                    code_arg[frame_jump[frame]] = code_count - function_start[function_index]
                    frame_phase[frame] = 3
                    child = node_extra[node]
                else:
                    operation = 13
                    if kind == 9:
                        operation = 14
                    elif kind == 14:
                        operation = 19
                    elif kind >= 18 and kind <= 22:
                        operation = kind + 6
                    code_op[code_count] = operation
                    code_arg[code_count] = 0
                    code_count += 1
                    finished = 1
            else:
                if kind == 15:
                    code_arg[frame_end_jump[frame]] = code_count - function_start[function_index]
                finished = 1
            if finished == 1:
                frame_count -= 1
            elif child >= 0:
                frame_node[frame_count] = child
                frame_phase[frame_count] = 0
                frame_count += 1
        code_op[code_count] = 30
        code_arg[code_count] = 0
        code_count += 1
        function_length[function_index] = code_count - function_start[function_index]
    emit(1)
    emit(node_count)
    emit(fuel)
    emit(binding_count)
    emit(function_count)
    for binding in range(144):
        if binding_exists[binding] == 1:
            emit(binding)
            emit(binding_owner[binding])
            emit(binding_boxed[binding])
    for function_index in range(function_count):
        emit(function_source[function_index])
        emit(function_parameter[function_index])
        emit(function_locals[function_index])
        for binding in range(144):
            if binding_exists[binding] == 1 and binding_owner[binding] == function_index:
                emit(binding)
        emit(function_captures[function_index])
        for binding in range(144):
            if capture_flag[function_index * 144 + binding] == 1:
                emit(binding)
        emit(function_length[function_index])
        for instruction in range(function_length[function_index]):
            emit(code_op[function_start[function_index] + instruction])
            emit(code_arg[function_start[function_index] + instruction])
    return " ".join(output)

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

def compile_control(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    node_count = tokens[0]
    fuel = tokens[1]
    node_kind = [0] * 48
    node_name = [0] * 48
    node_left = [0] * 48
    node_right = [0] * 48
    node_extra = [0] * 48
    node_parent = [0] * 48
    node_owner = [0] * 48
    node_function = [0] * 48
    node_binding = [0] * 48
    binding_exists = [0] * 144
    binding_owner = [0] * 144
    binding_assigned = [0] * 144
    binding_captured = [0] * 144
    binding_boxed = [0] * 144
    function_source = [0] * 49
    function_parent = [0] * 49
    function_parameter = [0] * 49
    function_locals = [0] * 49
    function_captures = [0] * 49
    function_start = [0] * 49
    function_length = [0] * 49
    local_slot = [0] * 7056
    capture_slot = [0] * 7056
    capture_flag = [0] * 7056
    code_op = [0] * 1024
    code_arg = [0] * 1024
    frame_node = [0] * 64
    frame_phase = [0] * 64
    frame_jump = [0] * 64
    frame_end_jump = [0] * 64
    for node in range(node_count):
        node_kind[node] = tokens[2 + 5 * node]
        node_name[node] = tokens[3 + 5 * node]
        node_left[node] = tokens[4 + 5 * node]
        node_right[node] = tokens[5 + 5 * node]
        node_extra[node] = tokens[6 + 5 * node]
        node_parent[node] = -1
        node_function[node] = -1
        node_binding[node] = -1
    for node in range(node_count):
        if node_left[node] >= 0:
            node_parent[node_left[node]] = node
        if node_right[node] >= 0:
            node_parent[node_right[node]] = node
        if node_extra[node] >= 0:
            node_parent[node_extra[node]] = node
    function_count = 1
    function_source[0] = -1
    function_parameter[0] = -1
    function_parent[0] = -1
    for node in range(node_count):
        if node_kind[node] == 4:
            node_function[node] = function_count
            function_source[function_count] = node
            function_parameter[function_count] = 3 * node
            function_count += 1
    for node in range(node_count):
        ancestor = node_parent[node]
        owner = 0
        while ancestor >= 0:
            if node_kind[ancestor] == 4:
                owner = node_function[ancestor]
                break
            ancestor = node_parent[ancestor]
        node_owner[node] = owner
        if node_kind[node] == 4:
            binding = 3 * node
            binding_exists[binding] = 1
            binding_owner[binding] = node_function[node]
            function_parent[node_function[node]] = owner
        elif node_kind[node] == 6:
            binding = 3 * node
            binding_exists[binding] = 1
            binding_owner[binding] = owner
        elif node_kind[node] == 8:
            binding = 3 * node + 1
            binding_exists[binding] = 1
            binding_exists[binding + 1] = 1
            binding_owner[binding] = owner
            binding_owner[binding + 1] = owner
            binding_boxed[binding] = 1
            binding_boxed[binding + 1] = 1
    for node in range(node_count):
        if node_kind[node] != 3 and node_kind[node] != 7:
            continue
        descendant = node
        ancestor = node_parent[node]
        binding = -1
        while ancestor >= 0 and binding == -1:
            if node_kind[ancestor] == 4:
                if node_name[ancestor] == node_name[node]:
                    binding = 3 * ancestor
            elif node_kind[ancestor] == 6:
                if descendant == node_right[ancestor] and node_name[ancestor] == node_name[node]:
                    binding = 3 * ancestor
            elif node_kind[ancestor] == 8:
                if node_name[ancestor] % 8 == node_name[node]:
                    binding = 3 * ancestor + 1
                elif quotient(node_name[ancestor], 8) == node_name[node]:
                    binding = 3 * ancestor + 2
            descendant = ancestor
            ancestor = node_parent[ancestor]
        node_binding[node] = binding
        if binding >= 0:
            if node_kind[node] == 7:
                binding_assigned[binding] = 1
            owner = node_owner[node]
            while owner != binding_owner[binding]:
                capture_flag[owner * 144 + binding] = 1
                binding_captured[binding] = 1
                owner = function_parent[owner]
    binding_count = 0
    for binding in range(144):
        if binding_exists[binding] == 1:
            binding_count += 1
            if binding_assigned[binding] == 1:
                binding_boxed[binding] = 1
    for function_index in range(function_count):
        for binding in range(144):
            if binding_exists[binding] == 1 and binding_owner[binding] == function_index:
                local_slot[function_index * 144 + binding] = function_locals[function_index]
                function_locals[function_index] += 1
            if capture_flag[function_index * 144 + binding] == 1:
                capture_slot[function_index * 144 + binding] = function_captures[function_index]
                function_captures[function_index] += 1
    code_count = 0
    for function_index in range(function_count):
        function_start[function_index] = code_count
        root_node = node_count - 1
        if function_index > 0:
            root_node = node_left[function_source[function_index]]
        frame_count = 1
        frame_node[0] = root_node
        frame_phase[0] = 0
        while frame_count > 0:
            frame = frame_count - 1
            node = frame_node[frame]
            kind = node_kind[node]
            phase = frame_phase[frame]
            child = -1
            finished = 0
            if phase == 0:
                code_op[code_count] = 0
                code_arg[code_count] = node
                code_count += 1
                if kind == 26:
                    code_op[code_count] = 34
                    code_arg[code_count] = node_name[node]
                    code_count += 1
                    finished = 1
                elif kind == 0 or kind == 1 or kind == 2:
                    code_op[code_count] = kind + 1
                    code_arg[code_count] = node_name[node]
                    code_count += 1
                    finished = 1
                elif kind == 3:
                    binding = node_binding[node]
                    if binding == -1:
                        code_op[code_count] = 11
                        code_arg[code_count] = 0
                        code_count += 1
                    else:
                        code_op[code_count] = 4
                        code_arg[code_count] = local_slot[function_index * 144 + binding]
                        if binding_owner[binding] != function_index:
                            code_op[code_count] = 5
                            code_arg[code_count] = capture_slot[function_index * 144 + binding]
                        code_count += 1
                        if binding_boxed[binding] == 1:
                            code_op[code_count] = 6
                            code_arg[code_count] = 0
                            code_count += 1
                    finished = 1
                elif kind == 4:
                    created_function = node_function[node]
                    for binding in range(144):
                        if capture_flag[created_function * 144 + binding] == 1:
                            code_op[code_count] = 4
                            code_arg[code_count] = local_slot[function_index * 144 + binding]
                            if binding_owner[binding] != function_index:
                                code_op[code_count] = 5
                                code_arg[code_count] = capture_slot[function_index * 144 + binding]
                            code_count += 1
                    code_op[code_count] = 12
                    code_arg[code_count] = created_function
                    code_count += 1
                    finished = 1
                else:
                    frame_phase[frame] = 1
                    child = node_left[node]
                    if kind == 8:
                        binding = 3 * node + 1
                        code_op[code_count] = 31
                        code_arg[code_count] = local_slot[function_index * 144 + binding]
                        code_count += 1
                        code_op[code_count] = 31
                        code_arg[code_count] = local_slot[function_index * 144 + binding + 1]
                        code_count += 1
            elif phase == 1:
                if kind == 6:
                    code_op[code_count] = 35
                    code_arg[code_count] = 0
                    code_count += 1
                    binding = 3 * node
                    if binding_boxed[binding] == 1:
                        code_op[code_count] = 7
                        code_arg[code_count] = 0
                        code_count += 1
                    code_op[code_count] = 8
                    code_arg[code_count] = local_slot[function_index * 144 + binding]
                    code_count += 1
                    frame_phase[frame] = 2
                    child = node_right[node]
                elif kind == 7:
                    binding = node_binding[node]
                    if binding == -1:
                        code_op[code_count] = 11
                        code_arg[code_count] = 0
                        code_count += 1
                    else:
                        code_op[code_count] = 8
                        code_arg[code_count] = local_slot[function_index * 144 + binding]
                        if binding_boxed[binding] == 1:
                            if binding_owner[binding] == function_index:
                                code_op[code_count] = 9
                            else:
                                code_op[code_count] = 10
                                code_arg[code_count] = capture_slot[function_index * 144 + binding]
                        code_count += 1
                        code_op[code_count] = 3
                        code_arg[code_count] = 0
                        code_count += 1
                    finished = 1
                elif kind == 8:
                    code_op[code_count] = 9
                    code_arg[code_count] = local_slot[function_index * 144 + 3 * node + 1]
                    code_count += 1
                    frame_phase[frame] = 2
                    child = node_right[node]
                elif kind == 15:
                    frame_jump[frame] = code_count
                    code_op[code_count] = 20
                    code_arg[code_count] = 0
                    code_count += 1
                    frame_phase[frame] = 2
                    child = node_right[node]
                elif kind == 16:
                    code_op[code_count] = 22
                    code_arg[code_count] = 0
                    code_count += 1
                    frame_phase[frame] = 2
                    child = node_right[node]
                elif kind == 25:
                    frame_phase[frame] = 2
                    child = node_right[node]
                elif kind == 5 or kind == 9 or kind == 14 or (kind >= 18 and kind <= 22):
                    frame_phase[frame] = 2
                    child = node_right[node]
                else:
                    operation = 15
                    if kind == 11:
                        operation = 16
                    elif kind == 12:
                        operation = 17
                    elif kind == 13:
                        operation = 18
                    elif kind == 17:
                        operation = 23
                    elif kind == 23:
                        operation = 29
                    elif kind == 24:
                        operation = 32
                    code_op[code_count] = operation
                    code_arg[code_count] = 0
                    code_count += 1
                    finished = 1
            elif phase == 2:
                if kind == 6 or kind == 16:
                    finished = 1
                elif kind == 25:
                    frame_phase[frame] = 3
                    child = node_extra[node]
                elif kind == 8:
                    code_op[code_count] = 9
                    code_arg[code_count] = local_slot[function_index * 144 + 3 * node + 2]
                    code_count += 1
                    frame_phase[frame] = 3
                    child = node_extra[node]
                elif kind == 15:
                    frame_end_jump[frame] = code_count
                    code_op[code_count] = 21
                    code_arg[code_count] = 0
                    code_count += 1
                    code_arg[frame_jump[frame]] = code_count - function_start[function_index]
                    frame_phase[frame] = 3
                    child = node_extra[node]
                else:
                    operation = 13
                    if kind == 9:
                        operation = 14
                    elif kind == 14:
                        operation = 19
                    elif kind >= 18 and kind <= 22:
                        operation = kind + 6
                    code_op[code_count] = operation
                    code_arg[code_count] = 0
                    code_count += 1
                    finished = 1
            else:
                if kind == 25:
                    code_op[code_count] = 33
                    code_arg[code_count] = 0
                    code_count += 1
                if kind == 15:
                    code_arg[frame_end_jump[frame]] = code_count - function_start[function_index]
                finished = 1
            if finished == 1:
                frame_count -= 1
            elif child >= 0:
                frame_node[frame_count] = child
                frame_phase[frame_count] = 0
                frame_count += 1
        code_op[code_count] = 30
        code_arg[code_count] = 0
        code_count += 1
        function_length[function_index] = code_count - function_start[function_index]
    emit(2)
    emit(node_count)
    emit(fuel)
    emit(binding_count)
    emit(function_count)
    for binding in range(144):
        if binding_exists[binding] == 1:
            emit(binding)
            emit(binding_owner[binding])
            emit(binding_boxed[binding])
    for function_index in range(function_count):
        emit(function_source[function_index])
        emit(function_parameter[function_index])
        emit(function_locals[function_index])
        for binding in range(144):
            if binding_exists[binding] == 1 and binding_owner[binding] == function_index:
                emit(binding)
        emit(function_captures[function_index])
        for binding in range(144):
            if capture_flag[function_index * 144 + binding] == 1:
                emit(binding)
        emit(function_length[function_index])
        for instruction in range(function_length[function_index]):
            emit(code_op[function_start[function_index] + instruction])
            emit(code_arg[function_start[function_index] + instruction])
    return " ".join(output)

def control_engine(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    execution_mode = tokens[0]
    input_count = tokens[1]
    total_input_count = len(tokens) - 2
    for index in range(total_input_count):
        tokens[index] = tokens[index + 2]
    input_values = [0] * 8
    input_value_count = tokens[input_count]
    for index in range(input_value_count):
        input_values[index] = tokens[input_count + 1 + index]
    node_kind = [0] * 48
    node_name = [0] * 48
    node_left = [0] * 48
    node_right = [0] * 48
    node_extra = [0] * 48
    if execution_mode == 1:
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
            if tokens[0] != 2 or node_count < 1 or node_count > 48 or (fuel < 0) or (fuel > 300) or (binder_count < 0) or (binder_count > 3 * node_count) or (function_count < 1) or (function_count > node_count + 1):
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
                    if opcode < 0 or opcode > 35:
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
                    elif opcode == 34:
                        if operand < 0 or operand > 7:
                            ir_error = 8
                    elif operand != 0:
                        ir_error = 8
    else:
        node_count = tokens[0]
        fuel = tokens[1]
        ir_error = 0
        for index in range(node_count):
            node_kind[index] = tokens[2 + 5 * index]
            node_name[index] = tokens[3 + 5 * index]
            node_left[index] = tokens[4 + 5 * index]
            node_right[index] = tokens[5 + 5 * index]
            node_extra[index] = tokens[6 + 5 * index]
    value_kinds = [0] * 131072
    value_first = [0] * 131072
    value_second = [0] * 131072
    value_env = [0] * 131072
    value_sizes = [0] * 131072
    value_kinds[0] = 2
    value_sizes[0] = 1
    value_count = 1
    bindings_name = [0] * 131072
    bindings_value = [0] * 131072
    bindings_parent = [0] * 131072
    bindings_count = 0
    closure_captures = [0] * 8192
    closure_capture_count = 0
    local_values = [0] * 65536
    local_count = 0
    operand_values = [0] * 8192
    operand_count = 0
    task_kind = [0] * 1024
    task_a = [0] * 1024
    task_b = [0] * 1024
    task_c = [0] * 1024
    task_d = [0] * 1024
    task_e = [0] * 1024
    task_f = [0] * 1024
    task_g = [0] * 1024
    task_count = 0
    snapshot_kind = [0] * 131072
    snapshot_a = [0] * 131072
    snapshot_b = [0] * 131072
    snapshot_c = [0] * 131072
    snapshot_d = [0] * 131072
    snapshot_e = [0] * 131072
    snapshot_f = [0] * 131072
    snapshot_g = [0] * 131072
    snapshot_task_count = 0
    snapshot_operands = [0] * 2097152
    snapshot_operand_count = 0
    snapshot_locals = [0] * 8388608
    snapshot_local_count = 0
    snapshot_winds = [0] * 131072
    snapshot_wind_count = 0
    k_task_start = [0] * 1024
    k_task_count = [0] * 1024
    k_operand_start = [0] * 1024
    k_operand_count = [0] * 1024
    k_local_start = [0] * 1024
    k_local_count = [0] * 1024
    k_wind_start = [0] * 1024
    k_wind_count = [0] * 1024
    k_count = 0
    wind_before = [0] * 1024
    wind_body = [0] * 1024
    wind_after = [0] * 1024
    wind_count = 0
    active_winds = [0] * 1024
    active_count = 0
    heap_values = [0] * 32
    heap_count = 0
    trace_values = [0] * 300
    trace_count = 0
    language_error = 0
    dispatches = 0
    if ir_error == 0:
        if execution_mode == 0:
            if task_count >= 1024:
                ir_error = 11
            else:
                task_kind[task_count] = 0
                task_a[task_count] = node_count - 1
                task_b[task_count] = -1
                task_c[task_count] = 0
                task_d[task_count] = 0
                task_e[task_count] = 0
                task_f[task_count] = 0
                task_g[task_count] = 0
                task_count += 1
        else:
            local_count = function_local_counts[0]
            for index in range(local_count):
                local_values[index] = -1
            if task_count >= 1024:
                ir_error = 11
            else:
                task_kind[task_count] = 1
                task_a[task_count] = 0
                task_b[task_count] = 0
                task_c[task_count] = 0
                task_d[task_count] = 0
                task_e[task_count] = 0
                task_f[task_count] = 0
                task_g[task_count] = 0
                task_count += 1
    while task_count > 0 and ir_error == 0 and (language_error == 0):
        task_count -= 1
        task = task_kind[task_count]
        a = task_a[task_count]
        b = task_b[task_count]
        c = task_c[task_count]
        d = task_d[task_count]
        e = task_e[task_count]
        f = task_f[task_count]
        g = task_g[task_count]
        new_kind = -1
        new_first = 0
        new_second = 0
        new_environment = 0
        new_size = 1
        push_result = 0
        result = 0
        primitive = -1
        left_value = 0
        right_value = 0
        capture_procedure = -1
        make_wind = 0
        before_value = 0
        body_value = 0
        after_value = 0
        if task == 0:
            node = a
            environment = b
            kind = node_kind[node]
            name = node_name[node]
            if fuel == 0:
                language_error = 1
            else:
                fuel -= 1
                if kind == 0 or kind == 1:
                    new_kind = kind
                    new_first = name
                    push_result = 1
                elif kind == 2:
                    push_result = 1
                elif kind == 3:
                    binding = environment
                    while binding >= 0 and bindings_name[binding] != name:
                        binding = bindings_parent[binding]
                    if binding < 0:
                        language_error = 2
                    else:
                        result = bindings_value[binding]
                        push_result = 1
                elif kind == 4:
                    new_kind = 3
                    new_first = node
                    new_environment = environment
                    push_result = 1
                elif kind == 26:
                    if name >= input_value_count:
                        language_error = 6
                    else:
                        new_kind = 0
                        new_first = input_values[name]
                        push_result = 1
                elif kind == 8:
                    local_environment = environment
                    for index in range(2):
                        if language_error == 0:
                            if fuel == 0:
                                language_error = 1
                            elif bindings_count >= 131072:
                                ir_error = 11
                            else:
                                fuel -= 1
                                bindings_name[bindings_count] = name % 8
                                if index == 1:
                                    bindings_name[bindings_count] = quotient(name, 8)
                                bindings_value[bindings_count] = 0
                                bindings_parent[bindings_count] = local_environment
                                local_environment = bindings_count
                                bindings_count += 1
                    if language_error == 0 and ir_error == 0:
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 2
                            task_a[task_count] = node
                            task_b[task_count] = environment
                            task_c[task_count] = 0
                            task_d[task_count] = 0
                            task_e[task_count] = 0
                            task_f[task_count] = local_environment
                            task_g[task_count] = 0
                            task_count += 1
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 0
                            task_a[task_count] = node_left[node]
                            task_b[task_count] = local_environment
                            task_c[task_count] = 0
                            task_d[task_count] = 0
                            task_e[task_count] = 0
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                else:
                    if task_count >= 1024:
                        ir_error = 11
                    else:
                        task_kind[task_count] = 2
                        task_a[task_count] = node
                        task_b[task_count] = environment
                        task_c[task_count] = 0
                        task_d[task_count] = 0
                        task_e[task_count] = 0
                        task_f[task_count] = 0
                        task_g[task_count] = 0
                        task_count += 1
                    if task_count >= 1024:
                        ir_error = 11
                    else:
                        task_kind[task_count] = 0
                        task_a[task_count] = node_left[node]
                        task_b[task_count] = environment
                        task_c[task_count] = 0
                        task_d[task_count] = 0
                        task_e[task_count] = 0
                        task_f[task_count] = 0
                        task_g[task_count] = 0
                        task_count += 1
        elif task == 2:
            node = a
            environment = b
            phase = c
            kind = node_kind[node]
            name = node_name[node]
            if operand_count < 1:
                ir_error = 9
            else:
                operand_count -= 1
                result = operand_values[operand_count]
                if kind == 6:
                    if fuel == 0:
                        language_error = 1
                    elif bindings_count >= 131072:
                        ir_error = 11
                    else:
                        fuel -= 1
                        bindings_name[bindings_count] = name
                        bindings_value[bindings_count] = result
                        bindings_parent[bindings_count] = environment
                        binding = bindings_count
                        bindings_count += 1
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 0
                            task_a[task_count] = node_right[node]
                            task_b[task_count] = binding
                            task_c[task_count] = 0
                            task_d[task_count] = 0
                            task_e[task_count] = 0
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                elif kind == 7:
                    binding = environment
                    while binding >= 0 and bindings_name[binding] != name:
                        binding = bindings_parent[binding]
                    if binding < 0:
                        language_error = 2
                    else:
                        bindings_value[binding] = result
                        result = 0
                        push_result = 1
                elif kind == 8:
                    if phase == 0:
                        bindings_value[f - 1] = result
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 2
                            task_a[task_count] = node
                            task_b[task_count] = environment
                            task_c[task_count] = 1
                            task_d[task_count] = 0
                            task_e[task_count] = 0
                            task_f[task_count] = f
                            task_g[task_count] = 0
                            task_count += 1
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 0
                            task_a[task_count] = node_right[node]
                            task_b[task_count] = f
                            task_c[task_count] = 0
                            task_d[task_count] = 0
                            task_e[task_count] = 0
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                    else:
                        bindings_value[f] = result
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 0
                            task_a[task_count] = node_extra[node]
                            task_b[task_count] = f
                            task_c[task_count] = 0
                            task_d[task_count] = 0
                            task_e[task_count] = 0
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                elif kind == 15:
                    if value_kinds[result] != 1:
                        language_error = 3
                    elif value_first[result] == 1:
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 0
                            task_a[task_count] = node_right[node]
                            task_b[task_count] = environment
                            task_c[task_count] = 0
                            task_d[task_count] = 0
                            task_e[task_count] = 0
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                    elif task_count >= 1024:
                        ir_error = 11
                    else:
                        task_kind[task_count] = 0
                        task_a[task_count] = node_extra[node]
                        task_b[task_count] = environment
                        task_c[task_count] = 0
                        task_d[task_count] = 0
                        task_e[task_count] = 0
                        task_f[task_count] = 0
                        task_g[task_count] = 0
                        task_count += 1
                elif kind == 16:
                    if task_count >= 1024:
                        ir_error = 11
                    else:
                        task_kind[task_count] = 0
                        task_a[task_count] = node_right[node]
                        task_b[task_count] = environment
                        task_c[task_count] = 0
                        task_d[task_count] = 0
                        task_e[task_count] = 0
                        task_f[task_count] = 0
                        task_g[task_count] = 0
                        task_count += 1
                elif kind == 24:
                    capture_procedure = result
                elif kind == 25:
                    if phase == 0:
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 2
                            task_a[task_count] = node
                            task_b[task_count] = environment
                            task_c[task_count] = 1
                            task_d[task_count] = result
                            task_e[task_count] = 0
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 0
                            task_a[task_count] = node_right[node]
                            task_b[task_count] = environment
                            task_c[task_count] = 0
                            task_d[task_count] = 0
                            task_e[task_count] = 0
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                    elif phase == 1:
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 2
                            task_a[task_count] = node
                            task_b[task_count] = environment
                            task_c[task_count] = 2
                            task_d[task_count] = d
                            task_e[task_count] = result
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 0
                            task_a[task_count] = node_extra[node]
                            task_b[task_count] = environment
                            task_c[task_count] = 0
                            task_d[task_count] = 0
                            task_e[task_count] = 0
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                    else:
                        make_wind = 1
                        before_value = d
                        body_value = e
                        after_value = result
                elif kind == 5 or kind == 9 or kind == 14 or (kind >= 18 and kind <= 22):
                    if phase == 0:
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 2
                            task_a[task_count] = node
                            task_b[task_count] = environment
                            task_c[task_count] = 1
                            task_d[task_count] = result
                            task_e[task_count] = 0
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 0
                            task_a[task_count] = node_right[node]
                            task_b[task_count] = environment
                            task_c[task_count] = 0
                            task_d[task_count] = 0
                            task_e[task_count] = 0
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                    else:
                        left_value = d
                        right_value = result
                        if kind == 5:
                            if task_count >= 1024:
                                ir_error = 11
                            else:
                                task_kind[task_count] = 3
                                task_a[task_count] = left_value
                                task_b[task_count] = right_value
                                task_c[task_count] = 0
                                task_d[task_count] = 0
                                task_e[task_count] = 0
                                task_f[task_count] = 0
                                task_g[task_count] = 0
                                task_count += 1
                        else:
                            primitive = kind
                else:
                    primitive = kind
                    left_value = result
        elif task == 1:
            dispatches += 1
            if dispatches > 4000000:
                ir_error = 12
            elif b < 0 or b >= function_code_counts[a]:
                ir_error = 6
            else:
                opcode = code_opcodes[function_code_starts[a] + b]
                operand = code_operands[function_code_starts[a] + b]
                needed = 0
                if opcode == 6 or opcode == 7 or opcode == 8 or (opcode == 9) or (opcode == 10) or (opcode == 15) or (opcode == 16) or (opcode == 17) or (opcode == 18) or (opcode == 20) or (opcode == 22) or (opcode == 23) or (opcode == 29) or (opcode == 30) or (opcode == 32):
                    needed = 1
                elif opcode == 13 or opcode == 14 or opcode == 19 or (opcode >= 24 and opcode <= 28):
                    needed = 2
                elif opcode == 33:
                    needed = 3
                elif opcode == 12:
                    needed = function_capture_counts[operand]
                if operand_count - e < needed:
                    ir_error = 9
                else:
                    if opcode != 30:
                        next_pc = b + 1
                        if opcode == 21:
                            next_pc = operand
                        if opcode == 20:
                            result = operand_values[operand_count - 1]
                            if value_kinds[result] == 1 and value_first[result] == 0:
                                next_pc = operand
                        if task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 1
                            task_a[task_count] = a
                            task_b[task_count] = next_pc
                            task_c[task_count] = c
                            task_d[task_count] = d
                            task_e[task_count] = e
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                    if needed >= 1:
                        left_value = operand_values[operand_count - needed]
                    if needed == 2:
                        right_value = operand_values[operand_count - 1]
                    if opcode == 0 or opcode == 35:
                        if fuel == 0:
                            language_error = 1
                        else:
                            fuel -= 1
                    elif opcode == 1 or opcode == 2:
                        new_kind = opcode - 1
                        new_first = operand
                        push_result = 1
                    elif opcode == 3:
                        push_result = 1
                    elif opcode == 4:
                        result = local_values[d + operand]
                        if result < 0:
                            ir_error = 10
                        else:
                            push_result = 1
                    elif opcode == 5:
                        result = closure_captures[c + operand]
                        push_result = 1
                    elif opcode == 6:
                        operand_count -= 1
                        if value_kinds[left_value] != 6 or value_first[left_value] < 0:
                            ir_error = 10
                        else:
                            result = value_first[left_value]
                            push_result = 1
                    elif opcode == 7:
                        operand_count -= 1
                        if value_kinds[left_value] == 6:
                            ir_error = 10
                        else:
                            new_kind = 6
                            new_first = left_value
                            push_result = 1
                    elif opcode == 8:
                        operand_count -= 1
                        binder = local_binders[function_local_starts[a] + operand]
                        if binder_boxed[binder] == 1 and value_kinds[left_value] != 6 or (binder_boxed[binder] == 0 and value_kinds[left_value] == 6):
                            ir_error = 10
                        else:
                            local_values[d + operand] = left_value
                    elif opcode == 9 or opcode == 10:
                        operand_count -= 1
                        if opcode == 9:
                            cell = local_values[d + operand]
                        else:
                            cell = closure_captures[c + operand]
                        if cell < 0 or value_kinds[cell] != 6 or value_kinds[left_value] == 6:
                            ir_error = 10
                        else:
                            value_first[cell] = left_value
                    elif opcode == 11:
                        language_error = 2
                    elif opcode == 12:
                        if closure_capture_count + needed > 8192:
                            ir_error = 11
                        else:
                            new_kind = 3
                            new_first = operand
                            new_environment = closure_capture_count
                            operand_count -= needed
                            for index in range(needed):
                                capture = operand_values[operand_count + index]
                                binder = capture_binders[function_capture_starts[operand] + index]
                                if binder_boxed[binder] == 1 and value_kinds[capture] != 6 or (binder_boxed[binder] == 0 and value_kinds[capture] == 6):
                                    ir_error = 10
                                closure_captures[closure_capture_count + index] = capture
                            closure_capture_count += needed
                            push_result = 1
                    elif opcode == 13:
                        operand_count -= 2
                        if value_kinds[left_value] == 6 or value_kinds[right_value] == 6:
                            ir_error = 10
                        elif task_count >= 1024:
                            ir_error = 11
                        else:
                            task_kind[task_count] = 3
                            task_a[task_count] = left_value
                            task_b[task_count] = right_value
                            task_c[task_count] = 0
                            task_d[task_count] = 0
                            task_e[task_count] = 0
                            task_f[task_count] = 0
                            task_g[task_count] = 0
                            task_count += 1
                    elif opcode == 20:
                        operand_count -= 1
                        if value_kinds[left_value] == 6:
                            ir_error = 10
                        elif value_kinds[left_value] != 1:
                            language_error = 3
                    elif opcode == 21:
                        result = 0
                    elif opcode == 22:
                        operand_count -= 1
                    elif opcode == 30:
                        if operand_count != e + 1:
                            ir_error = 9
                        elif value_kinds[left_value] == 6:
                            ir_error = 10
                        else:
                            local_count = d
                    elif opcode == 31:
                        if fuel == 0:
                            language_error = 1
                        elif value_count >= 131072:
                            ir_error = 11
                        else:
                            fuel -= 1
                            value_kinds[value_count] = 6
                            value_first[value_count] = -1
                            value_second[value_count] = 0
                            value_env[value_count] = 0
                            value_sizes[value_count] = 1
                            local_values[d + operand] = value_count
                            value_count += 1
                    elif opcode == 32:
                        operand_count -= 1
                        if value_kinds[left_value] == 6:
                            ir_error = 10
                        else:
                            capture_procedure = left_value
                    elif opcode == 33:
                        operand_count -= 3
                        before_value = operand_values[operand_count]
                        body_value = operand_values[operand_count + 1]
                        after_value = operand_values[operand_count + 2]
                        if value_kinds[before_value] == 6 or value_kinds[body_value] == 6 or value_kinds[after_value] == 6:
                            ir_error = 10
                        else:
                            make_wind = 1
                    elif opcode == 34:
                        if operand >= input_value_count:
                            language_error = 6
                        else:
                            new_kind = 0
                            new_first = input_values[operand]
                            push_result = 1
                    else:
                        operand_count -= needed
                        if value_kinds[left_value] == 6 or (needed == 2 and value_kinds[right_value] == 6):
                            ir_error = 10
                        else:
                            primitive = 10
                            if opcode == 14:
                                primitive = 9
                            elif opcode == 16:
                                primitive = 11
                            elif opcode == 17:
                                primitive = 12
                            elif opcode == 18:
                                primitive = 13
                            elif opcode == 19:
                                primitive = 14
                            elif opcode == 23:
                                primitive = 17
                            elif opcode >= 24 and opcode <= 28:
                                primitive = opcode - 6
                            elif opcode == 29:
                                primitive = 23
        elif task == 3:
            if fuel == 0:
                language_error = 1
            else:
                fuel -= 1
                if value_kinds[a] == 7:
                    task_count = 0
                    operand_count = 0
                    local_count = 0
                    if task_count >= 1024:
                        ir_error = 11
                    else:
                        task_kind[task_count] = 7
                        task_a[task_count] = value_first[a]
                        task_b[task_count] = b
                        task_c[task_count] = 0
                        task_d[task_count] = 0
                        task_e[task_count] = 0
                        task_f[task_count] = 0
                        task_g[task_count] = 0
                        task_count += 1
                elif value_kinds[a] != 3:
                    language_error = 3
                elif fuel == 0:
                    language_error = 1
                else:
                    fuel -= 1
                    if execution_mode == 0:
                        node = value_first[a]
                        if bindings_count >= 131072:
                            ir_error = 11
                        else:
                            bindings_name[bindings_count] = node_name[node]
                            bindings_value[bindings_count] = b
                            bindings_parent[bindings_count] = value_env[a]
                            binding = bindings_count
                            bindings_count += 1
                            if task_count >= 1024:
                                ir_error = 11
                            else:
                                task_kind[task_count] = 0
                                task_a[task_count] = node_left[node]
                                task_b[task_count] = binding
                                task_c[task_count] = 0
                                task_d[task_count] = 0
                                task_e[task_count] = 0
                                task_f[task_count] = 0
                                task_g[task_count] = 0
                                task_count += 1
                    else:
                        function_index = value_first[a]
                        count = function_local_counts[function_index]
                        if local_count + count > 65536:
                            ir_error = 11
                        else:
                            base = local_count
                            for index in range(count):
                                local_values[base + index] = -1
                            parameter_slot = function_parameters[function_index]
                            binder = local_binders[function_local_starts[function_index] + parameter_slot]
                            parameter = b
                            if binder_boxed[binder] == 1:
                                if value_count >= 131072:
                                    ir_error = 11
                                else:
                                    value_kinds[value_count] = 6
                                    value_first[value_count] = b
                                    value_second[value_count] = 0
                                    value_env[value_count] = 0
                                    value_sizes[value_count] = 1
                                    parameter = value_count
                                    value_count += 1
                            local_values[base + parameter_slot] = parameter
                            local_count += count
                            if task_count >= 1024:
                                ir_error = 11
                            else:
                                task_kind[task_count] = 1
                                task_a[task_count] = function_index
                                task_b[task_count] = 0
                                task_c[task_count] = value_env[a]
                                task_d[task_count] = base
                                task_e[task_count] = operand_count
                                task_f[task_count] = 0
                                task_g[task_count] = 0
                                task_count += 1
        elif task == 4:
            if operand_count < 1:
                ir_error = 9
            elif active_count >= 1024:
                ir_error = 11
            else:
                operand_count -= 1
                active_winds[active_count] = a
                active_count += 1
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 5
                    task_a[task_count] = a
                    task_b[task_count] = 0
                    task_c[task_count] = 0
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 3
                    task_a[task_count] = wind_body[a]
                    task_b[task_count] = 0
                    task_c[task_count] = 0
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
        elif task == 5:
            if operand_count < 1:
                ir_error = 9
            elif active_count < 1:
                ir_error = 10
            elif active_winds[active_count - 1] != a:
                ir_error = 10
            else:
                operand_count -= 1
                result = operand_values[operand_count]
                active_count -= 1
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 6
                    task_a[task_count] = result
                    task_b[task_count] = 0
                    task_c[task_count] = 0
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 3
                    task_a[task_count] = wind_after[a]
                    task_b[task_count] = 0
                    task_c[task_count] = 0
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
        elif task == 6:
            if operand_count < 1:
                ir_error = 9
            else:
                operand_count -= 1
                result = a
                push_result = 1
        elif task == 7:
            common = 0
            while common < active_count and common < k_wind_count[a] and (wind_before[active_winds[common]] == wind_before[snapshot_winds[k_wind_start[a] + common]]) and (wind_body[active_winds[common]] == wind_body[snapshot_winds[k_wind_start[a] + common]]) and (wind_after[active_winds[common]] == wind_after[snapshot_winds[k_wind_start[a] + common]]):
                common += 1
            if active_count > common:
                active_count -= 1
                wind = active_winds[active_count]
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 7
                    task_a[task_count] = a
                    task_b[task_count] = b
                    task_c[task_count] = 0
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 3
                    task_a[task_count] = wind_after[wind]
                    task_b[task_count] = 0
                    task_c[task_count] = 0
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
            elif common < k_wind_count[a]:
                wind = snapshot_winds[k_wind_start[a] + common]
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 8
                    task_a[task_count] = wind
                    task_b[task_count] = a
                    task_c[task_count] = b
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 3
                    task_a[task_count] = wind_before[wind]
                    task_b[task_count] = 0
                    task_c[task_count] = 0
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
            elif fuel == 0:
                language_error = 1
            else:
                fuel -= 1
                task_count = k_task_count[a]
                for index in range(task_count):
                    source = k_task_start[a] + index
                    task_kind[index] = snapshot_kind[source]
                    task_a[index] = snapshot_a[source]
                    task_b[index] = snapshot_b[source]
                    task_c[index] = snapshot_c[source]
                    task_d[index] = snapshot_d[source]
                    task_e[index] = snapshot_e[source]
                    task_f[index] = snapshot_f[source]
                    task_g[index] = snapshot_g[source]
                operand_count = k_operand_count[a]
                for index in range(operand_count):
                    operand_values[index] = snapshot_operands[k_operand_start[a] + index]
                local_count = k_local_count[a]
                for index in range(local_count):
                    restored_raw = snapshot_locals[k_local_start[a] + index]
                    if restored_raw >= 0 and value_kinds[restored_raw] == 6:
                        if value_count >= 131072:
                            ir_error = 11
                        else:
                            value_kinds[value_count] = value_kinds[restored_raw]
                            value_first[value_count] = value_first[restored_raw]
                            value_second[value_count] = value_second[restored_raw]
                            value_env[value_count] = value_env[restored_raw]
                            value_sizes[value_count] = value_sizes[restored_raw]
                            local_values[index] = value_count
                            value_count += 1
                    else:
                        local_values[index] = restored_raw
                result = b
                push_result = 1
        elif task == 8:
            if operand_count < 1:
                ir_error = 9
            elif active_count >= 1024:
                ir_error = 11
            else:
                operand_count -= 1
                active_winds[active_count] = a
                active_count += 1
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 7
                    task_a[task_count] = b
                    task_b[task_count] = c
                    task_c[task_count] = 0
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
        if primitive >= 0 and ir_error == 0 and (language_error == 0):
            if primitive == 9:
                new_size = 1 + value_sizes[left_value] + value_sizes[right_value]
                if new_size > 63:
                    language_error = 5
                else:
                    new_kind = 5
                    new_first = left_value
                    new_second = right_value
                    push_result = 1
            elif primitive == 10 or primitive == 11:
                if value_kinds[left_value] != 5:
                    language_error = 3
                else:
                    result = value_first[left_value]
                    if primitive == 11:
                        result = value_second[left_value]
                    push_result = 1
            elif primitive == 12:
                if heap_count >= 32:
                    language_error = 4
                else:
                    heap_values[heap_count] = left_value
                    new_kind = 4
                    new_first = heap_count
                    heap_count += 1
                    push_result = 1
            elif primitive == 13:
                if value_kinds[left_value] != 4:
                    language_error = 3
                else:
                    result = heap_values[value_first[left_value]]
                    push_result = 1
            elif primitive == 14:
                if value_kinds[left_value] != 4:
                    language_error = 3
                else:
                    heap_values[value_first[left_value]] = right_value
                    result = 0
                    push_result = 1
            elif primitive == 17:
                if fuel == 0:
                    language_error = 1
                elif trace_count >= 300:
                    ir_error = 11
                else:
                    fuel -= 1
                    trace_values[trace_count] = left_value
                    trace_count += 1
                    result = left_value
                    push_result = 1
            elif primitive == 23:
                if value_kinds[left_value] != 1:
                    language_error = 3
                else:
                    new_kind = 1
                    new_first = 1 - value_first[left_value]
                    push_result = 1
            elif value_kinds[left_value] != 0 or value_kinds[right_value] != 0:
                language_error = 3
            else:
                left = value_first[left_value]
                right = value_first[right_value]
                new_kind = 0
                if primitive == 18:
                    new_first = max(-1000, min(1000, left + right))
                elif primitive == 19:
                    new_first = max(-1000, min(1000, left - right))
                elif primitive == 20:
                    new_first = max(-1000, min(1000, left * right))
                else:
                    new_kind = 1
                    if primitive == 21 and left < right or (primitive == 22 and left == right):
                        new_first = 1
                push_result = 1
        if capture_procedure >= 0 and ir_error == 0 and (language_error == 0):
            if fuel == 0:
                language_error = 1
            elif k_count >= 1024 or snapshot_task_count + task_count > 131072 or snapshot_operand_count + operand_count > 2097152 or (snapshot_local_count + local_count > 8388608) or (snapshot_wind_count + active_count > 131072) or (value_count >= 131072):
                ir_error = 11
            else:
                fuel -= 1
                k_task_start[k_count] = snapshot_task_count
                saved_task_count = 0
                for index in range(task_count):
                    if task_kind[index] != 7 and task_kind[index] != 8:
                        target = snapshot_task_count + saved_task_count
                        snapshot_kind[target] = task_kind[index]
                        snapshot_a[target] = task_a[index]
                        snapshot_b[target] = task_b[index]
                        snapshot_c[target] = task_c[index]
                        snapshot_d[target] = task_d[index]
                        snapshot_e[target] = task_e[index]
                        snapshot_f[target] = task_f[index]
                        snapshot_g[target] = task_g[index]
                        saved_task_count += 1
                k_task_count[k_count] = saved_task_count
                snapshot_task_count += saved_task_count
                k_operand_start[k_count] = snapshot_operand_count
                k_operand_count[k_count] = operand_count
                for index in range(operand_count):
                    snapshot_operands[snapshot_operand_count + index] = operand_values[index]
                snapshot_operand_count += operand_count
                k_local_start[k_count] = snapshot_local_count
                k_local_count[k_count] = local_count
                for index in range(local_count):
                    snapshot_locals[snapshot_local_count + index] = local_values[index]
                snapshot_local_count += local_count
                k_wind_start[k_count] = snapshot_wind_count
                k_wind_count[k_count] = active_count
                for index in range(active_count):
                    snapshot_winds[snapshot_wind_count + index] = active_winds[index]
                snapshot_wind_count += active_count
                new_kind = 7
                new_first = k_count
                k_count += 1
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 3
                    task_a[task_count] = capture_procedure
                    task_b[task_count] = value_count
                    task_c[task_count] = 0
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
        if make_wind == 1 and ir_error == 0 and (language_error == 0):
            if fuel == 0:
                language_error = 1
            elif wind_count >= 1024:
                ir_error = 11
            else:
                fuel -= 1
                wind_before[wind_count] = before_value
                wind_body[wind_count] = body_value
                wind_after[wind_count] = after_value
                wind = wind_count
                wind_count += 1
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 4
                    task_a[task_count] = wind
                    task_b[task_count] = 0
                    task_c[task_count] = 0
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
                if task_count >= 1024:
                    ir_error = 11
                else:
                    task_kind[task_count] = 3
                    task_a[task_count] = before_value
                    task_b[task_count] = 0
                    task_c[task_count] = 0
                    task_d[task_count] = 0
                    task_e[task_count] = 0
                    task_f[task_count] = 0
                    task_g[task_count] = 0
                    task_count += 1
        if new_kind >= 0 and ir_error == 0 and (language_error == 0):
            if value_count >= 131072:
                ir_error = 11
            else:
                value_kinds[value_count] = new_kind
                value_first[value_count] = new_first
                value_second[value_count] = new_second
                value_env[value_count] = new_environment
                value_sizes[value_count] = new_size
                result = value_count
                value_count += 1
        if push_result == 1 and ir_error == 0 and (language_error == 0):
            if operand_count >= 8192:
                ir_error = 11
            else:
                operand_values[operand_count] = result
                operand_count += 1
    if ir_error == 0 and language_error == 0 and (operand_count != 1):
        ir_error = 9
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
        elif language_error == 5:
            emit('VALUE')
        else:
            emit('INPUT')
    print_stack = [0] * 64
    print_count = 0
    if language_error == 0:
        print_stack[0] = operand_values[0]
        print_count = 1
    section = 0
    trace_index = 0
    heap_index = 0
    while section < 3:
        while print_count > 0:
            print_count -= 1
            value = print_stack[print_count]
            kind = value_kinds[value]
            if kind == 0:
                emit('I')
                emit(value_first[value])
            elif kind == 1:
                emit('B')
                emit(value_first[value])
            elif kind == 2:
                emit('U')
            elif kind == 3:
                emit('C')
                source = value_first[value]
                if execution_mode == 1:
                    source = function_sources[source]
                emit(source)
            elif kind == 4:
                emit('R')
                emit(value_first[value])
            elif kind == 7:
                emit('K')
                emit(value_first[value])
            else:
                emit('P')
                print_stack[print_count] = value_second[value]
                print_count += 1
                print_stack[print_count] = value_first[value]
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
    emit('K')
    emit(k_count)
    emit('W')
    emit(wind_count)
    emit('A')
    emit(active_count)
    for index in range(active_count):
        emit(active_winds[index])
    return " ".join(output)

def solve_control(line):
    node_count = int(line.split()[0])
    return control_engine("0 " + str(2 + 5 * node_count) + " " + line)

def run_control_ir(ir, inputs):
    if len(ir.encode("utf-8")) > 16384:
        return "IR_ERROR SIZE"
    if any(character not in "0123456789- \t\r\n" for character in ir):
        return "IR_ERROR TOKEN"
    parts = ir.split()
    if len(parts) > 8192:
        return "IR_ERROR SIZE"
    for part in parts:
        digits = part[1:] if part.startswith("-") else part
        if not 1 <= len(digits) <= 10 or any(character not in "0123456789" for character in digits):
            return "IR_ERROR TOKEN"
        if abs(int(part)) > 1000000000:
            return "IR_ERROR TOKEN"
    return control_engine("1 " + str(len(parts)) + " " + ir + " " + inputs)
