// Public legacy regex engine. One input line encodes independent match input.
// Legacy AST kinds are EMPTY0, LITERAL1, ANY2, CONCAT3, ALT4, GREEDY-REPEAT5,
// BEGIN9 and END10. Existing code compiles child-first AST nodes to relative
// bytecode and uses ordered backtracking. Search tries starts left to right;
// mode1 accepts only a full-string match. Existing match spans are observable.
// The new request adds capture kinds6/7/8 and repeat's lazy priority0; legacy
// unknown operators fail. No external regular-expression package is used.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char output[131072];
static void emit_text(const char *text) {
    if (output[0] != 0) strcat(output, " ");
    strcat(output, text);
}
static void emit_number(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    emit_text(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    output[0] = 0;
    long long tokens[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        tokens[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long active_node = 0;
    long long answer_history = 0;
    long long argument = 0;
    long long base = 0;
    long long branch = 0;
    long long capture_end = 0;
    long long capture_index = 0;
    long long capture_start = 0;
    long long compare_index = 0;
    long long copies = 0;
    long long copy_index = 0;
    long long copy_node = 0;
    long long copy_start = 0;
    long long cursor = 0;
    long long destination = 0;
    long long entry = 0;
    long long failed = 0;
    long long found = 0;
    long long frame = 0;
    long long group_count = 0;
    long long high = 0;
    long long history_count = 0;
    long long history_cursor = 0;
    long long history_group = 0;
    long long history_index = 0;
    long long history_length = 0;
    long long input_offset = 0;
    long long instruction_index = 0;
    long long kind = 0;
    long long left = 0;
    long long location = 0;
    long long match_end = 0;
    long long match_start = 0;
    long long mode = 0;
    long long node_count = 0;
    long long node_index = 0;
    long long operation = 0;
    long long outcome = 0;
    long long pc = 0;
    long long positive = 0;
    long long right = 0;
    long long search_start = 0;
    long long slot = 0;
    long long source = 0;
    long long source_base = 0;
    long long succeeded = 0;
    long long swap_target = 0;
    long long terminal = 0;
    long long text_index = 0;
    long long text_length = 0;
    long long write_position = 0;
    long long text_values[16] = {0};
    long long node_kind[32] = {0};
    long long node_left[32] = {0};
    long long node_right[32] = {0};
    long long node_high[32] = {0};
    long long node_greedy[32] = {0};
    long long code_op[16416] = {0};
    long long code_x[16416] = {0};
    long long code_y[16416] = {0};
    long long code_size[32] = {0};
    long long frame_positive[3] = {0};
    long long frame_history[3] = {0};
    long long saved_history[768] = {0};
    long long history_parent[140000] = {0};
    long long history_group_id[140000] = {0};
    long long history_start[140000] = {0};
    long long history_end[140000] = {0};
    long long history_reverse[8192] = {0};
    long long frame_node[3] = {0};
    long long frame_pc[3] = {0};
    long long frame_cursor[3] = {0};
    long long frame_caps[18] = {0};
    long long frame_stack[3] = {0};
    long long saved_pc[768] = {0};
    long long saved_cursor[768] = {0};
    long long saved_caps[4608] = {0};
    long long answer_caps[6] = {0};
    mode = tokens[0];
    text_length = tokens[1];
    for (text_index = 0; text_index < text_length; text_index++) {
        text_values[text_index] = tokens[(2 + text_index)];
    }
    node_count = tokens[(2 + text_length)];
    for (node_index = 0; node_index < node_count; node_index++) {
        input_offset = ((3 + text_length) + (5 * node_index));
        node_kind[node_index] = tokens[input_offset];
        node_left[node_index] = tokens[(input_offset + 1)];
        node_right[node_index] = tokens[(input_offset + 2)];
        node_high[node_index] = tokens[(input_offset + 3)];
        node_greedy[node_index] = tokens[(input_offset + 4)];
        kind = node_kind[node_index];
        left = node_left[node_index];
        right = node_right[node_index];
        high = node_high[node_index];
        base = (513 * node_index);
        write_position = 0;
        copy_node = (-1);
        copies = 0;
        if (kind == 3) {
            copies = 2;
        }
        if (kind == 4) {
            code_op[base] = 3;
            code_x[base] = 1;
            code_y[base] = (code_size[left] + 2);
            write_position = 1;
            copies = 2;
        }
        if (kind == 5) {
            copies = high;
        }
        if (kind == 6) {
            code_op[base] = 5;
            code_x[base] = right;
            write_position = 1;
            copies = 1;
        }
        for (copy_index = 0; copy_index < copies; copy_index++) {
            copy_node = left;
            if ((kind == 3) || (kind == 4)) {
                if (copy_index == 1) {
                    copy_node = right;
                }
            }
            if (kind == 5) {
                if (copy_index >= right) {
                    code_op[(base + write_position)] = 3;
                    code_x[(base + write_position)] = (write_position + 1);
                    code_y[(base + write_position)] = (((code_size[left] * high) + high) - right);
                    if (node_greedy[node_index] == 0) {
                        swap_target = code_x[(base + write_position)];
                        code_x[(base + write_position)] = code_y[(base + write_position)];
                        code_y[(base + write_position)] = swap_target;
                    }
                    write_position += 1;
                }
            }
            source_base = (513 * copy_node);
            copy_start = write_position;
            for (instruction_index = 0; instruction_index < code_size[copy_node]; instruction_index++) {
                source = (source_base + instruction_index);
                destination = (base + write_position);
                code_op[destination] = code_op[source];
                code_x[destination] = code_x[source];
                code_y[destination] = code_y[source];
                if ((code_op[source] == 3) || (code_op[source] == 4)) {
                    code_x[destination] += copy_start;
                }
                if (code_op[source] == 3) {
                    code_y[destination] += copy_start;
                }
                write_position += 1;
            }
            if (kind == 4) {
                if (copy_index == 0) {
                    code_op[(base + write_position)] = 4;
                    code_x[(base + write_position)] = ((code_size[left] + code_size[right]) + 2);
                    write_position += 1;
                }
            }
        }
        if ((kind == 1) || (kind == 2) || (kind == 9) || (kind == 10)) {
            code_op[base] = kind;
            code_x[base] = left;
            write_position = 1;
        }
        if (kind == 6) {
            code_op[(base + write_position)] = 6;
            code_x[(base + write_position)] = right;
            write_position += 1;
        }
        if ((kind == 7) || (kind == 8)) {
            code_op[base] = kind;
            code_x[base] = left;
            code_y[base] = right;
            write_position = 1;
        }
        code_size[node_index] = write_position;
        code_op[(base + write_position)] = 0;
    }
    history_count = 0;
    answer_history = 0;
    found = 0;
    match_start = (-1);
    match_end = (-1);
    for (search_start = 0; search_start < (text_length + 1); search_start++) {
        if ((mode == 1) && (search_start > 0)) {
            break;
        }
        frame = 0;
        frame_node[0] = (node_count - 1);
        frame_pc[0] = 0;
        frame_cursor[0] = search_start;
        frame_stack[0] = 0;
        frame_history[0] = 0;
        for (capture_index = 0; capture_index < 6; capture_index++) {
            frame_caps[capture_index] = (-1);
        }
        outcome = 0;
        while (outcome == 0) {
            active_node = frame_node[frame];
            pc = frame_pc[frame];
            cursor = frame_cursor[frame];
            location = ((513 * active_node) + pc);
            operation = code_op[location];
            argument = code_x[location];
            branch = code_y[location];
            failed = 0;
            succeeded = 0;
            if (operation == 0) {
                if ((frame == 0) && (mode == 1) && (cursor != text_length)) {
                    failed = 1;
                }
                else {
                    succeeded = 1;
                }
            }
            else {
                if (operation == 1) {
                    if (cursor >= text_length) {
                        failed = 1;
                    }
                    else {
                        if (text_values[cursor] != argument) {
                            failed = 1;
                        }
                        else {
                            frame_cursor[frame] += 1;
                            frame_pc[frame] += 1;
                        }
                    }
                }
                else {
                    if (operation == 2) {
                        if (cursor >= text_length) {
                            failed = 1;
                        }
                        else {
                            frame_cursor[frame] += 1;
                            frame_pc[frame] += 1;
                        }
                    }
                    else {
                        if (operation == 3) {
                            slot = ((256 * frame) + frame_stack[frame]);
                            saved_history[slot] = frame_history[frame];
                            saved_pc[slot] = branch;
                            saved_cursor[slot] = cursor;
                            for (capture_index = 0; capture_index < 6; capture_index++) {
                                saved_caps[((slot * 6) + capture_index)] = frame_caps[((frame * 6) + capture_index)];
                            }
                            frame_stack[frame] += 1;
                            frame_pc[frame] = argument;
                        }
                        else {
                            if (operation == 4) {
                                frame_pc[frame] = argument;
                            }
                            else {
                                if (operation == 5) {
                                    frame_caps[((frame * 6) + (2 * argument))] = cursor;
                                    frame_caps[(((frame * 6) + (2 * argument)) + 1)] = (-1);
                                    frame_pc[frame] += 1;
                                }
                                else {
                                    if (operation == 6) {
                                        frame_caps[(((frame * 6) + (2 * argument)) + 1)] = cursor;
                                        history_count += 1;
                                        history_parent[history_count] = frame_history[frame];
                                        history_group_id[history_count] = argument;
                                        history_start[history_count] = frame_caps[((frame * 6) + (2 * argument))];
                                        history_end[history_count] = cursor;
                                        frame_history[frame] = history_count;
                                        frame_pc[frame] += 1;
                                    }
                                    else {
                                        if (operation == 7) {
                                            capture_start = frame_caps[((frame * 6) + (2 * argument))];
                                            capture_end = frame_caps[(((frame * 6) + (2 * argument)) + 1)];
                                            if ((capture_start < 0) || (capture_end < capture_start)) {
                                                failed = 1;
                                            }
                                            else {
                                                if (((cursor + capture_end) - capture_start) > text_length) {
                                                    failed = 1;
                                                }
                                                else {
                                                    for (compare_index = 0; compare_index < (capture_end - capture_start); compare_index++) {
                                                        if (text_values[(cursor + compare_index)] != text_values[(capture_start + compare_index)]) {
                                                            failed = 1;
                                                        }
                                                    }
                                                    if (failed == 0) {
                                                        frame_cursor[frame] += (capture_end - capture_start);
                                                        frame_pc[frame] += 1;
                                                    }
                                                }
                                            }
                                        }
                                        else {
                                            if (operation == 8) {
                                                frame_pc[frame] += 1;
                                                frame += 1;
                                                frame_node[frame] = argument;
                                                frame_pc[frame] = 0;
                                                frame_cursor[frame] = cursor;
                                                frame_stack[frame] = 0;
                                                frame_positive[frame] = branch;
                                                frame_history[frame] = frame_history[(frame - 1)];
                                                for (capture_index = 0; capture_index < 6; capture_index++) {
                                                    frame_caps[((frame * 6) + capture_index)] = frame_caps[(((frame - 1) * 6) + capture_index)];
                                                }
                                                continue;
                                            }
                                            else {
                                                if (operation == 9) {
                                                    if (cursor == 0) {
                                                        frame_pc[frame] += 1;
                                                    }
                                                    else {
                                                        failed = 1;
                                                    }
                                                }
                                                else {
                                                    if (operation == 10) {
                                                        if (cursor == text_length) {
                                                            frame_pc[frame] += 1;
                                                        }
                                                        else {
                                                            failed = 1;
                                                        }
                                                    }
                                                    else {
                                                        failed = 1;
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
            terminal = 0;
            if (succeeded == 1) {
                terminal = 1;
            }
            if (failed == 1) {
                terminal = 2;
            }
            while (terminal != 0) {
                if ((terminal == 2) && (frame_stack[frame] > 0)) {
                    frame_stack[frame] -= 1;
                    slot = ((256 * frame) + frame_stack[frame]);
                    frame_pc[frame] = saved_pc[slot];
                    frame_cursor[frame] = saved_cursor[slot];
                    frame_history[frame] = saved_history[slot];
                    for (capture_index = 0; capture_index < 6; capture_index++) {
                        frame_caps[((frame * 6) + capture_index)] = saved_caps[((slot * 6) + capture_index)];
                    }
                    terminal = 0;
                }
                else {
                    if (frame == 0) {
                        outcome = terminal;
                        if (terminal == 1) {
                            found = 1;
                            match_start = search_start;
                            match_end = frame_cursor[0];
                            answer_history = frame_history[0];
                            for (capture_index = 0; capture_index < 6; capture_index++) {
                                answer_caps[capture_index] = frame_caps[capture_index];
                            }
                        }
                        terminal = 0;
                    }
                    else {
                        positive = frame_positive[frame];
                        if ((terminal == 1) && (positive == 1)) {
                            frame_history[(frame - 1)] = frame_history[frame];
                            for (capture_index = 0; capture_index < 6; capture_index++) {
                                frame_caps[(((frame - 1) * 6) + capture_index)] = frame_caps[((frame * 6) + capture_index)];
                            }
                        }
                        frame -= 1;
                        if ((terminal == 1) && (positive == 1)) {
                            terminal = 0;
                        }
                        else {
                            if ((terminal == 2) && (positive == 0)) {
                                terminal = 0;
                            }
                            else {
                                terminal = 2;
                            }
                        }
                    }
                }
            }
        }
        if (found == 1) {
            break;
        }
    }
    if (found == 0) {
        emit_number(0);
    }
    else {
        emit_number(1);
        emit_number(match_start);
        emit_number(match_end);
        for (capture_index = 0; capture_index < 6; capture_index++) {
            emit_number(answer_caps[capture_index]);
        }
        history_length = 0;
        history_cursor = answer_history;
        while (history_cursor != 0) {
            history_reverse[history_length] = history_cursor;
            history_length += 1;
            history_cursor = history_parent[history_cursor];
        }
        for (history_group = 0; history_group < 3; history_group++) {
            group_count = 0;
            for (history_index = 0; history_index < history_length; history_index++) {
                entry = history_reverse[history_index];
                if (history_group_id[entry] == history_group) {
                    group_count += 1;
                }
            }
            emit_number(group_count);
            for (history_index = 0; history_index < history_length; history_index++) {
                entry = history_reverse[((history_length - history_index) - 1)];
                if (history_group_id[entry] == history_group) {
                    emit_number(history_start[entry]);
                    emit_number(history_end[entry]);
                }
            }
        }
    }
    return output;
}
