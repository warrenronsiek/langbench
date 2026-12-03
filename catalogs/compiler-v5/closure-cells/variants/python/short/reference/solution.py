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
    q51 = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    q38 = q51[0]
    q23 = q51[1]
    q41 = [0] * 48
    q43 = [0] * 48
    q42 = [0] * 48
    q46 = [0] * 48
    q39 = [0] * 48
    q45 = [0] * 48
    q44 = [0] * 48
    q40 = [0] * 48
    q37 = [0] * 48
    q6 = [0] * 144
    q7 = [0] * 144
    q2 = [0] * 144
    q4 = [0] * 144
    q3 = [0] * 144
    q31 = [0] * 49
    q30 = [0] * 49
    q29 = [0] * 49
    q28 = [0] * 49
    q24 = [0] * 49
    q32 = [0] * 49
    q27 = [0] * 49
    q35 = [0] * 7056
    q9 = [0] * 7056
    q8 = [0] * 7056
    q13 = [0] * 1024
    q11 = [0] * 1024
    q21 = [0] * 64
    q22 = [0] * 64
    q20 = [0] * 64
    q19 = [0] * 64
    for q36 in range(q38):
        q41[q36] = q51[2 + 5 * q36]
        q43[q36] = q51[3 + 5 * q36]
        q42[q36] = q51[4 + 5 * q36]
        q46[q36] = q51[5 + 5 * q36]
        q39[q36] = q51[6 + 5 * q36]
        q45[q36] = -1
        q40[q36] = -1
        q37[q36] = -1
    for q36 in range(q38):
        if q42[q36] >= 0:
            q45[q42[q36]] = q36
        if q46[q36] >= 0:
            q45[q46[q36]] = q36
        if q39[q36] >= 0:
            q45[q39[q36]] = q36
    q25 = 1
    q31[0] = -1
    q29[0] = -1
    q30[0] = -1
    for q36 in range(q38):
        if q41[q36] == 4:
            q40[q36] = q25
            q31[q25] = q36
            q29[q25] = 3 * q36
            q25 += 1
    for q36 in range(q38):
        q0 = q45[q36]
        q48 = 0
        while q0 >= 0:
            if q41[q0] == 4:
                q48 = q40[q0]
                break
            q0 = q45[q0]
        q44[q36] = q48
        if q41[q36] == 4:
            q1 = 3 * q36
            q6[q1] = 1
            q7[q1] = q40[q36]
            q30[q40[q36]] = q48
        elif q41[q36] == 6:
            q1 = 3 * q36
            q6[q1] = 1
            q7[q1] = q48
        elif q41[q36] == 8:
            q1 = 3 * q36 + 1
            q6[q1] = 1
            q6[q1 + 1] = 1
            q7[q1] = q48
            q7[q1 + 1] = q48
            q3[q1] = 1
            q3[q1 + 1] = 1
    for q36 in range(q38):
        if q41[q36] != 3 and q41[q36] != 7:
            continue
        q15 = q36
        q0 = q45[q36]
        q1 = -1
        while q0 >= 0 and q1 == -1:
            if q41[q0] == 4:
                if q43[q0] == q43[q36]:
                    q1 = 3 * q0
            elif q41[q0] == 6:
                if q15 == q46[q0] and q43[q0] == q43[q36]:
                    q1 = 3 * q0
            elif q41[q0] == 8:
                if q43[q0] % 8 == q43[q36]:
                    q1 = 3 * q0 + 1
                elif quotient(q43[q0], 8) == q43[q36]:
                    q1 = 3 * q0 + 2
            q15 = q0
            q0 = q45[q0]
        q37[q36] = q1
        if q1 >= 0:
            if q41[q36] == 7:
                q2[q1] = 1
            q48 = q44[q36]
            while q48 != q7[q1]:
                q8[q48 * 144 + q1] = 1
                q4[q1] = 1
                q48 = q30[q48]
    q5 = 0
    for q1 in range(144):
        if q6[q1] == 1:
            q5 += 1
            if q2[q1] == 1 and q4[q1] == 1:
                q3[q1] = 1
    for q26 in range(q25):
        for q1 in range(144):
            if q6[q1] == 1 and q7[q1] == q26:
                q35[q26 * 144 + q1] = q28[q26]
                q28[q26] += 1
            if q8[q26 * 144 + q1] == 1:
                q9[q26 * 144 + q1] = q24[q26]
                q24[q26] += 1
    q12 = 0
    for q26 in range(q25):
        q32[q26] = q12
        q50 = q38 - 1
        if q26 > 0:
            q50 = q42[q31[q26]]
        q18 = 1
        q21[0] = q50
        q22[0] = 0
        while q18 > 0:
            q17 = q18 - 1
            q36 = q21[q17]
            q34 = q41[q36]
            q49 = q22[q17]
            q10 = -1
            q16 = 0
            if q49 == 0:
                q13[q12] = 0
                q11[q12] = q36
                q12 += 1
                if q34 == 0 or q34 == 1 or q34 == 2:
                    q13[q12] = q34 + 1
                    q11[q12] = q43[q36]
                    q12 += 1
                    q16 = 1
                elif q34 == 3:
                    q1 = q37[q36]
                    if q1 == -1:
                        q13[q12] = 11
                        q11[q12] = 0
                        q12 += 1
                    else:
                        q13[q12] = 4
                        q11[q12] = q35[q26 * 144 + q1]
                        if q7[q1] != q26:
                            q13[q12] = 5
                            q11[q12] = q9[q26 * 144 + q1]
                        q12 += 1
                        if q3[q1] == 1:
                            q13[q12] = 6
                            q11[q12] = 0
                            q12 += 1
                    q16 = 1
                elif q34 == 4:
                    q14 = q40[q36]
                    for q1 in range(144):
                        if q8[q14 * 144 + q1] == 1:
                            q13[q12] = 4
                            q11[q12] = q35[q26 * 144 + q1]
                            if q7[q1] != q26:
                                q13[q12] = 5
                                q11[q12] = q9[q26 * 144 + q1]
                            q12 += 1
                    q13[q12] = 12
                    q11[q12] = q14
                    q12 += 1
                    q16 = 1
                else:
                    q22[q17] = 1
                    q10 = q42[q36]
                    if q34 == 8:
                        q1 = 3 * q36 + 1
                        q13[q12] = 31
                        q11[q12] = q35[q26 * 144 + q1]
                        q12 += 1
                        q13[q12] = 31
                        q11[q12] = q35[q26 * 144 + q1 + 1]
                        q12 += 1
            elif q49 == 1:
                if q34 == 6:
                    q1 = 3 * q36
                    if q3[q1] == 1:
                        q13[q12] = 7
                        q11[q12] = 0
                        q12 += 1
                    q13[q12] = 8
                    q11[q12] = q35[q26 * 144 + q1]
                    q12 += 1
                    q22[q17] = 2
                    q10 = q46[q36]
                elif q34 == 7:
                    q1 = q37[q36]
                    if q1 == -1:
                        q13[q12] = 11
                        q11[q12] = 0
                        q12 += 1
                    else:
                        q13[q12] = 8
                        q11[q12] = q35[q26 * 144 + q1]
                        if q3[q1] == 1:
                            if q7[q1] == q26:
                                q13[q12] = 9
                            else:
                                q13[q12] = 10
                                q11[q12] = q9[q26 * 144 + q1]
                        q12 += 1
                        q13[q12] = 3
                        q11[q12] = 0
                        q12 += 1
                    q16 = 1
                elif q34 == 8:
                    q13[q12] = 9
                    q11[q12] = q35[q26 * 144 + 3 * q36 + 1]
                    q12 += 1
                    q22[q17] = 2
                    q10 = q46[q36]
                elif q34 == 15:
                    q20[q17] = q12
                    q13[q12] = 20
                    q11[q12] = 0
                    q12 += 1
                    q22[q17] = 2
                    q10 = q46[q36]
                elif q34 == 16:
                    q13[q12] = 22
                    q11[q12] = 0
                    q12 += 1
                    q22[q17] = 2
                    q10 = q46[q36]
                elif q34 == 5 or q34 == 9 or q34 == 14 or (q34 >= 18 and q34 <= 22):
                    q22[q17] = 2
                    q10 = q46[q36]
                else:
                    q47 = 15
                    if q34 == 11:
                        q47 = 16
                    elif q34 == 12:
                        q47 = 17
                    elif q34 == 13:
                        q47 = 18
                    elif q34 == 17:
                        q47 = 23
                    elif q34 == 23:
                        q47 = 29
                    q13[q12] = q47
                    q11[q12] = 0
                    q12 += 1
                    q16 = 1
            elif q49 == 2:
                if q34 == 6 or q34 == 16:
                    q16 = 1
                elif q34 == 8:
                    q13[q12] = 9
                    q11[q12] = q35[q26 * 144 + 3 * q36 + 2]
                    q12 += 1
                    q22[q17] = 3
                    q10 = q39[q36]
                elif q34 == 15:
                    q19[q17] = q12
                    q13[q12] = 21
                    q11[q12] = 0
                    q12 += 1
                    q11[q20[q17]] = q12 - q32[q26]
                    q22[q17] = 3
                    q10 = q39[q36]
                else:
                    q47 = 13
                    if q34 == 9:
                        q47 = 14
                    elif q34 == 14:
                        q47 = 19
                    elif q34 >= 18 and q34 <= 22:
                        q47 = q34 + 6
                    q13[q12] = q47
                    q11[q12] = 0
                    q12 += 1
                    q16 = 1
            else:
                if q34 == 15:
                    q11[q19[q17]] = q12 - q32[q26]
                q16 = 1
            if q16 == 1:
                q18 -= 1
            elif q10 >= 0:
                q21[q18] = q10
                q22[q18] = 0
                q18 += 1
        q13[q12] = 30
        q11[q12] = 0
        q12 += 1
        q27[q26] = q12 - q32[q26]
    emit(1)
    emit(q38)
    emit(q23)
    emit(q5)
    emit(q25)
    for q1 in range(144):
        if q6[q1] == 1:
            emit(q1)
            emit(q7[q1])
            emit(q3[q1])
    for q26 in range(q25):
        emit(q31[q26])
        emit(q29[q26])
        emit(q28[q26])
        for q1 in range(144):
            if q6[q1] == 1 and q7[q1] == q26:
                emit(q1)
        emit(q24[q26])
        for q1 in range(144):
            if q8[q26 * 144 + q1] == 1:
                emit(q1)
        emit(q27[q26])
        for q33 in range(q27[q26]):
            emit(q13[q32[q26] + q33])
            emit(q11[q32[q26] + q33])
    return " ".join(output)
