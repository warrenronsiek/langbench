def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    cell_count = tokens[0]
    operation_count = tokens[1]
    cell_types = [0] * 6
    literal_values = [0] * 6
    formula_lengths = [0] * 6
    formulas = [0] * 96
    generations = [0] * 6
    cache_valid = [0] * 6
    cache_values = [0] * 6
    cache_status = [0] * 6
    dependency_masks = [0] * 6
    evaluated_values = [0] * 6
    evaluated_status = [0] * 6
    stack_values = [0] * 32
    stack_status = [0] * 32
    for cell in range(cell_count):
        literal_values[cell] = tokens[2 + cell]
    cursor = 2 + cell_count
    saved_types = [0] * 6
    saved_values = [0] * 6
    saved_lengths = [0] * 6
    saved_formulas = [0] * 96
    for operation_index in range(operation_count):
        record_kind = tokens[cursor]
        payload_length = tokens[cursor + 1]
        payload_start = cursor + 2
        cursor = payload_start + payload_length
        changed_mask = 0
        if record_kind == 0:
            cell = tokens[payload_start]
            cell_types[cell] = 0
            literal_values[cell] = tokens[payload_start + 1]
            formula_lengths[cell] = 0
            generations[cell] += 1
            changed_mask = 1 << cell
            emit('W')
            emit(cell)
            emit(generations[cell])
        elif record_kind == 1:
            cell = tokens[payload_start]
            cell_types[cell] = 1
            formula_lengths[cell] = tokens[payload_start + 1]
            for term_index in range(formula_lengths[cell]):
                formulas[cell * 16 + term_index] = tokens[payload_start + 2 + term_index]
            generations[cell] += 1
            changed_mask = 1 << cell
            emit('W')
            emit(cell)
            emit(generations[cell])
        elif record_kind == 2:
            query_cell = tokens[payload_start]
        elif record_kind == 3 or record_kind == 5:
            changed_mask = 0
        elif record_kind == 4:
            cell = tokens[payload_start]
            emit('C')
            if generations[cell] == tokens[payload_start + 1]:
                cell_types[cell] = 0
                literal_values[cell] = tokens[payload_start + 2]
                formula_lengths[cell] = 0
                generations[cell] += 1
                changed_mask = 1 << cell
                emit(1)
            else:
                emit(0)
            emit(generations[cell])
        elif record_kind == 8:
            patch_rejected = 0
            guard_failure = -1
            for cell in range(cell_count):
                saved_types[cell] = cell_types[cell]
                saved_values[cell] = literal_values[cell]
                saved_lengths[cell] = formula_lengths[cell]
            for slot in range(96):
                saved_formulas[slot] = formulas[slot]
            patch_count = tokens[payload_start]
            patch_cursor = payload_start + 1
            for update_index in range(patch_count):
                update_kind = tokens[patch_cursor]
                cell = tokens[patch_cursor + 1]
                expected_generation = tokens[patch_cursor + 2]
                update_length = tokens[patch_cursor + 3]
                if expected_generation != -1 and expected_generation != generations[cell]:
                    if guard_failure == -1:
                        guard_failure = update_index
                cell_types[cell] = update_kind
                if update_kind == 0:
                    literal_values[cell] = tokens[patch_cursor + 4]
                    formula_lengths[cell] = 0
                else:
                    formula_lengths[cell] = update_length
                    for term_index in range(update_length):
                        formulas[cell * 16 + term_index] = tokens[patch_cursor + 4 + term_index]
                changed_mask |= 1 << cell
                patch_cursor += 4 + update_length
        else:
            emit('U')
            emit(record_kind)
        for cell in range(cell_count):
            dependency_masks[cell] = 1 << cell
            if cell_types[cell] == 1:
                for term_index in range(formula_lengths[cell]):
                    term = formulas[cell * 16 + term_index]
                    if term >= 100 and term < 100 + cell_count:
                        dependency_masks[cell] |= 1 << term - 100
        for pivot in range(cell_count):
            for cell in range(cell_count):
                if dependency_masks[cell] & 1 << pivot != 0:
                    dependency_masks[cell] |= dependency_masks[pivot]
        if record_kind == 2 or record_kind == 8:
            for cell in range(cell_count):
                evaluated_status[cell] = 0
                evaluated_values[cell] = 0
                if cell_types[cell] == 0:
                    evaluated_status[cell] = 1
                    evaluated_values[cell] = literal_values[cell]
            for evaluation_pass in range(cell_count):
                for cell in range(cell_count):
                    if evaluated_status[cell] != 0:
                        continue
                    ready = 1
                    for term_index in range(formula_lengths[cell]):
                        term = formulas[cell * 16 + term_index]
                        if term >= 100 and term < 100 + cell_count:
                            if evaluated_status[term - 100] == 0:
                                ready = 0
                    if ready == 0:
                        continue
                    stack_count = 0
                    malformed = 0
                    for term_index in range(formula_lengths[cell]):
                        term = formulas[cell * 16 + term_index]
                        if malformed != 0:
                            continue
                        if term < 100:
                            stack_values[stack_count] = term
                            stack_status[stack_count] = 1
                            stack_count += 1
                        elif term < 200:
                            stack_values[stack_count] = evaluated_values[term - 100]
                            stack_status[stack_count] = evaluated_status[term - 100]
                            stack_count += 1
                        else:
                            arity = 2
                            if term == 206 or term == 210:
                                arity = 3
                            if term == 209:
                                arity = 1
                            if stack_count < arity:
                                malformed = 1
                                continue
                            left_slot = stack_count - arity
                            left = stack_values[left_slot]
                            right = stack_values[left_slot + arity - 1]
                            answer_status = 1
                            for operand in range(arity):
                                if answer_status == 1 and stack_status[left_slot + operand] != 1:
                                    answer_status = stack_status[left_slot + operand]
                            answer_value = 0
                            if answer_status == 1:
                                if term == 200:
                                    answer_value = left + right
                                elif term == 201:
                                    answer_value = left - right
                                elif term == 202:
                                    answer_value = left * right
                                elif term == 203:
                                    if right == 0:
                                        answer_status = 2
                                    else:
                                        answer_value = quotient(left, right)
                                elif term == 204:
                                    answer_value = min(left, right)
                                elif term == 205:
                                    answer_value = max(left, right)
                                elif term == 206:
                                    if left != 0:
                                        answer_value = stack_values[left_slot + 1]
                                    else:
                                        answer_value = right
                                elif term == 207:
                                    if left == right:
                                        answer_value = 1
                                elif term == 208:
                                    if left < right:
                                        answer_value = 1
                                elif term == 209:
                                    answer_value = left
                                    if left < 0:
                                        answer_value = -left
                                elif term == 210:
                                    lower = min(stack_values[left_slot + 1], right)
                                    upper = max(stack_values[left_slot + 1], right)
                                    answer_value = max(lower, min(upper, left))
                                answer_value = max(-1000, min(1000, answer_value))
                            stack_count = left_slot + 1
                            stack_values[left_slot] = answer_value
                            stack_status[left_slot] = answer_status
                    if malformed != 0 or stack_count != 1:
                        evaluated_status[cell] = 3
                    else:
                        evaluated_status[cell] = stack_status[0]
                        evaluated_values[cell] = stack_values[0]
            for cell in range(cell_count):
                if evaluated_status[cell] == 0:
                    evaluated_status[cell] = 4
        if record_kind == 8:
            bad_cell = -1
            for cell in range(cell_count):
                if changed_mask & 1 << cell != 0 and evaluated_status[cell] != 1:
                    if bad_cell == -1:
                        bad_cell = cell
            emit('P')
            if guard_failure != -1:
                patch_rejected = 1
                emit(0)
                emit(1)
                emit(guard_failure)
                emit(0)
            elif bad_cell != -1:
                patch_rejected = 1
                emit(0)
                emit(2)
                emit(bad_cell)
                emit(evaluated_status[bad_cell])
            else:
                emit(1)
                emit(0)
                emit(changed_mask)
                emit(0)
                for cell in range(cell_count):
                    if changed_mask & 1 << cell != 0:
                        generations[cell] += 1
            if patch_rejected == 1:
                for cell in range(cell_count):
                    cell_types[cell] = saved_types[cell]
                    literal_values[cell] = saved_values[cell]
                    formula_lengths[cell] = saved_lengths[cell]
                for slot in range(96):
                    formulas[slot] = saved_formulas[slot]
                changed_mask = 0
        for cell in range(cell_count):
            dependency_masks[cell] = 1 << cell
            if cell_types[cell] == 1:
                for term_index in range(formula_lengths[cell]):
                    term = formulas[cell * 16 + term_index]
                    if term >= 100 and term < 100 + cell_count:
                        dependency_masks[cell] |= 1 << term - 100
        for pivot in range(cell_count):
            for cell in range(cell_count):
                if dependency_masks[cell] & 1 << pivot != 0:
                    dependency_masks[cell] |= dependency_masks[pivot]
        for cell in range(cell_count):
            if dependency_masks[cell] & changed_mask != 0:
                cache_valid[cell] = 0
        if record_kind == 2:
            was_hit = cache_valid[query_cell]
            newly_evaluated = 0
            if was_hit == 0:
                for cell in range(cell_count):
                    if dependency_masks[query_cell] & 1 << cell != 0:
                        if cache_valid[cell] == 0:
                            newly_evaluated += 1
                            cache_valid[cell] = 1
                            cache_status[cell] = evaluated_status[cell]
                            cache_values[cell] = evaluated_values[cell]
            emit('E')
            emit(query_cell)
            emit(cache_status[query_cell])
            emit(cache_values[query_cell])
            emit(was_hit)
            emit(newly_evaluated)
        elif record_kind == 3:
            emit('S')
            emit(cell_count)
            for cell in range(cell_count):
                emit(generations[cell])
                emit(cache_valid[cell])
                if cache_valid[cell] != 0:
                    emit(cache_status[cell])
                    emit(cache_values[cell])
                else:
                    emit(0)
                    emit(0)
        elif record_kind == 5:
            emit('A')
            emit(cell_count)
            for cell in range(cell_count):
                emit(dependency_masks[cell])
    emit('F')
    emit(cell_count)
    for cell in range(cell_count):
        emit(cell_types[cell])
        emit(formula_lengths[cell])
        emit(generations[cell])
        emit(cache_valid[cell])
        if cache_valid[cell] != 0:
            emit(cache_status[cell])
            emit(cache_values[cell])
        else:
            emit(0)
            emit(0)
        if cell_types[cell] == 0:
            emit(literal_values[cell])
        else:
            for term_index in range(formula_lengths[cell]):
                emit(formulas[cell * 16 + term_index])
    return " ".join(output)
