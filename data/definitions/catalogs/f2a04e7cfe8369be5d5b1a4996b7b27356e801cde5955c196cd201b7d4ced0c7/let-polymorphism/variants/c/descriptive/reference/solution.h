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
    static long long tokens[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        tokens[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long allow_generalization = 0;
    long long canonical_bucket = 0;
    long long canonical_count = 0;
    long long canonical_first = 0;
    long long canonical_id = 0;
    long long canonical_second = 0;
    long long child_level = 0;
    long long child_node = 0;
    long long child_type = 0;
    long long container_type = 0;
    long long copied = 0;
    long long copied_kind = 0;
    long long copy_count = 0;
    long long copy_slot = 0;
    long long current_kind = 0;
    long long current_level = 0;
    long long current_node = 0;
    long long element_type = 0;
    long long env_count = 0;
    long long env_slot = 0;
    long long failed = 0;
    long long finished = 0;
    long long first_part = 0;
    long long first_placeholder = 0;
    long long first_type = 0;
    long long frame_count = 0;
    long long frame_slot = 0;
    long long function_type = 0;
    long long inspected = 0;
    long long left_type = 0;
    long long list_type = 0;
    long long mark_serial = 0;
    long long node_count = 0;
    long long node_index = 0;
    long long pair_type = 0;
    long long parameter_type = 0;
    long long phase = 0;
    long long reference_type = 0;
    long long replacement = 0;
    long long result_type = 0;
    long long right_type = 0;
    long long root_type = 0;
    long long scan_count = 0;
    long long second_part = 0;
    long long second_placeholder = 0;
    long long second_type = 0;
    long long source_type = 0;
    long long swap_type = 0;
    long long type_count = 0;
    long long type_index = 0;
    long long variable_count = 0;
    long long work_count = 0;
    static long long node_kinds[48] = {0};
    static long long node_names[48] = {0};
    static long long node_left[48] = {0};
    static long long node_right[48] = {0};
    static long long node_extra[48] = {0};
    static long long node_values[48] = {0};
    static long long node_types[48] = {0};
    static long long type_kind[131072] = {0};
    static long long type_left[131072] = {0};
    static long long type_right[131072] = {0};
    static long long type_parent[131072] = {0};
    static long long type_level[131072] = {0};
    static long long visit_mark[131072] = {0};
    static long long copy_map[131072] = {0};
    static long long work_left[131072] = {0};
    static long long work_right[131072] = {0};
    static long long scan_nodes[131072] = {0};
    static long long copy_nodes[131072] = {0};
    static long long copy_phase[131072] = {0};
    static long long frame_nodes[64] = {0};
    static long long frame_phases[64] = {0};
    static long long frame_levels[64] = {0};
    static long long frame_saved_env[64] = {0};
    static long long frame_first[64] = {0};
    static long long frame_second[64] = {0};
    static long long env_names[128] = {0};
    static long long env_types[128] = {0};
    static long long canonical_kind[131072] = {0};
    static long long canonical_left[131072] = {0};
    static long long canonical_right[131072] = {0};
    static long long canonical_next[131072] = {0};
    static long long canonical_buckets[32768] = {0};
    memset(node_kinds, 0, sizeof(node_kinds));
    memset(node_names, 0, sizeof(node_names));
    memset(node_left, 0, sizeof(node_left));
    memset(node_right, 0, sizeof(node_right));
    memset(node_extra, 0, sizeof(node_extra));
    memset(node_values, 0, sizeof(node_values));
    memset(node_types, 0, sizeof(node_types));
    memset(type_kind, 0, sizeof(type_kind));
    memset(type_left, 0, sizeof(type_left));
    memset(type_right, 0, sizeof(type_right));
    memset(type_parent, 0, sizeof(type_parent));
    memset(type_level, 0, sizeof(type_level));
    memset(visit_mark, 0, sizeof(visit_mark));
    memset(copy_map, 0, sizeof(copy_map));
    memset(work_left, 0, sizeof(work_left));
    memset(work_right, 0, sizeof(work_right));
    memset(scan_nodes, 0, sizeof(scan_nodes));
    memset(copy_nodes, 0, sizeof(copy_nodes));
    memset(copy_phase, 0, sizeof(copy_phase));
    memset(frame_nodes, 0, sizeof(frame_nodes));
    memset(frame_phases, 0, sizeof(frame_phases));
    memset(frame_levels, 0, sizeof(frame_levels));
    memset(frame_saved_env, 0, sizeof(frame_saved_env));
    memset(frame_first, 0, sizeof(frame_first));
    memset(frame_second, 0, sizeof(frame_second));
    memset(env_names, 0, sizeof(env_names));
    memset(env_types, 0, sizeof(env_types));
    memset(canonical_kind, 0, sizeof(canonical_kind));
    memset(canonical_left, 0, sizeof(canonical_left));
    memset(canonical_right, 0, sizeof(canonical_right));
    memset(canonical_next, 0, sizeof(canonical_next));
    memset(canonical_buckets, 0, sizeof(canonical_buckets));
    node_count = tokens[0];
    for (node_index = 0; node_index < node_count; node_index++) {
        node_kinds[node_index] = tokens[(1 + (node_index * 5))];
        node_names[node_index] = tokens[(2 + (node_index * 5))];
        node_left[node_index] = tokens[(3 + (node_index * 5))];
        node_right[node_index] = tokens[(4 + (node_index * 5))];
        node_extra[node_index] = tokens[(5 + (node_index * 5))];
        node_values[node_index] = 0;
        if ((node_kinds[node_index] < 5) || (node_kinds[node_index] == 18)) {
            node_values[node_index] = 1;
        }
        else {
            if ((node_kinds[node_index] == 6) || (node_kinds[node_index] == 19)) {
                if ((node_values[node_left[node_index]] == 1) && (node_values[node_right[node_index]] == 1)) {
                    node_values[node_index] = 1;
                }
            }
        }
    }
    for (type_index = 0; type_index < 3; type_index++) {
        type_kind[type_index] = (type_index + 1);
        type_parent[type_index] = type_index;
    }
    type_count = 3;
    mark_serial = 0;
    env_count = 0;
    frame_count = 1;
    frame_nodes[0] = (node_count - 1);
    failed = 0;
    while ((frame_count > 0) && (failed == 0)) {
        frame_slot = (frame_count - 1);
        current_node = frame_nodes[frame_slot];
        current_kind = node_kinds[current_node];
        current_level = frame_levels[frame_slot];
        phase = frame_phases[frame_slot];
        result_type = 0;
        finished = 0;
        child_node = (-1);
        child_level = current_level;
        work_count = 0;
        if (phase == 0) {
            frame_saved_env[frame_slot] = env_count;
            if (current_kind < 3) {
                result_type = current_kind;
                finished = 1;
            }
            else {
                if (current_kind == 3) {
                    source_type = (-1);
                    for (env_slot = 0; env_slot < env_count; env_slot++) {
                        if (env_names[env_slot] == node_names[current_node]) {
                            source_type = env_types[env_slot];
                        }
                    }
                    if (source_type == (-1)) {
                        failed = 1;
                    }
                    else {
                        mark_serial += 1;
                        copy_count = 1;
                        copy_nodes[0] = source_type;
                        copy_phase[0] = 0;
                        while (copy_count > 0) {
                            copy_slot = (copy_count - 1);
                            copied = copy_nodes[copy_slot];
                            while (type_parent[copied] != copied) {
                                copied = type_parent[copied];
                            }
                            copy_nodes[copy_slot] = copied;
                            if (visit_mark[copied] == mark_serial) {
                                copy_count -= 1;
                                continue;
                            }
                            copied_kind = type_kind[copied];
                            if (copied_kind <= 3) {
                                replacement = copied;
                                if ((copied_kind == 0) && (type_level[copied] == (-1))) {
                                    replacement = type_count;
                                    type_count += 1;
                                    type_parent[replacement] = replacement;
                                    type_level[replacement] = current_level;
                                }
                                copy_map[copied] = replacement;
                                visit_mark[copied] = mark_serial;
                                copy_count -= 1;
                            }
                            else {
                                if (copy_phase[copy_slot] == 0) {
                                    copy_phase[copy_slot] = 1;
                                    child_type = type_left[copied];
                                    while (type_parent[child_type] != child_type) {
                                        child_type = type_parent[child_type];
                                    }
                                    copy_nodes[copy_count] = child_type;
                                    copy_phase[copy_count] = 0;
                                    copy_count += 1;
                                }
                                else {
                                    if ((copy_phase[copy_slot] == 1) && ((copied_kind == 4) || (copied_kind == 5))) {
                                        copy_phase[copy_slot] = 2;
                                        child_type = type_right[copied];
                                        while (type_parent[child_type] != child_type) {
                                            child_type = type_parent[child_type];
                                        }
                                        copy_nodes[copy_count] = child_type;
                                        copy_phase[copy_count] = 0;
                                        copy_count += 1;
                                    }
                                    else {
                                        replacement = type_count;
                                        type_count += 1;
                                        type_kind[replacement] = copied_kind;
                                        type_parent[replacement] = replacement;
                                        child_type = type_left[copied];
                                        while (type_parent[child_type] != child_type) {
                                            child_type = type_parent[child_type];
                                        }
                                        type_left[replacement] = copy_map[child_type];
                                        if ((copied_kind == 4) || (copied_kind == 5)) {
                                            child_type = type_right[copied];
                                            while (type_parent[child_type] != child_type) {
                                                child_type = type_parent[child_type];
                                            }
                                            type_right[replacement] = copy_map[child_type];
                                        }
                                        copy_map[copied] = replacement;
                                        visit_mark[copied] = mark_serial;
                                        copy_count -= 1;
                                    }
                                }
                            }
                        }
                        while (type_parent[source_type] != source_type) {
                            source_type = type_parent[source_type];
                        }
                        result_type = copy_map[source_type];
                    }
                    finished = 1;
                }
                else {
                    if (current_kind == 18) {
                        element_type = type_count;
                        type_count += 1;
                        type_parent[element_type] = element_type;
                        type_level[element_type] = current_level;
                        result_type = type_count;
                        type_count += 1;
                        type_parent[result_type] = result_type;
                        type_kind[result_type] = 7;
                        type_left[result_type] = element_type;
                        finished = 1;
                    }
                    else {
                        if ((current_kind == 14) || (current_kind == 15)) {
                            frame_phases[frame_slot] = 1;
                            child_node = node_left[current_node];
                            child_level = (current_level + 1);
                            if (current_kind == 15) {
                                first_placeholder = type_count;
                                type_count += 1;
                                type_parent[first_placeholder] = first_placeholder;
                                type_level[first_placeholder] = child_level;
                                second_placeholder = type_count;
                                type_count += 1;
                                type_parent[second_placeholder] = second_placeholder;
                                type_level[second_placeholder] = child_level;
                                frame_first[frame_slot] = first_placeholder;
                                frame_second[frame_slot] = second_placeholder;
                                env_names[env_count] = (node_names[current_node] % 8);
                                env_types[env_count] = first_placeholder;
                                env_count += 1;
                                env_names[env_count] = (node_names[current_node] / 8);
                                env_types[env_count] = second_placeholder;
                                env_count += 1;
                            }
                        }
                        else {
                            frame_phases[frame_slot] = 1;
                            child_node = node_left[current_node];
                            if (current_kind == 4) {
                                parameter_type = type_count;
                                type_count += 1;
                                type_parent[parameter_type] = parameter_type;
                                type_level[parameter_type] = current_level;
                                frame_first[frame_slot] = parameter_type;
                                env_names[env_count] = node_names[current_node];
                                env_types[env_count] = parameter_type;
                                env_count += 1;
                            }
                        }
                    }
                }
            }
        }
        else {
            if (phase == 1) {
                left_type = node_types[node_left[current_node]];
                if (current_kind == 4) {
                    result_type = type_count;
                    type_count += 1;
                    type_parent[result_type] = result_type;
                    type_kind[result_type] = 4;
                    type_left[result_type] = frame_first[frame_slot];
                    type_right[result_type] = left_type;
                    env_count = frame_saved_env[frame_slot];
                    finished = 1;
                }
                else {
                    if ((current_kind == 13) || (current_kind == 14)) {
                        if (current_kind == 14) {
                            source_type = left_type;
                            allow_generalization = node_values[node_left[current_node]];
                            scan_count = 1;
                            scan_nodes[0] = source_type;
                            mark_serial += 1;
                            while (scan_count > 0) {
                                scan_count -= 1;
                                inspected = scan_nodes[scan_count];
                                while (type_parent[inspected] != inspected) {
                                    inspected = type_parent[inspected];
                                }
                                if (visit_mark[inspected] == mark_serial) {
                                    continue;
                                }
                                visit_mark[inspected] = mark_serial;
                                if (type_kind[inspected] == 0) {
                                    if (type_level[inspected] > current_level) {
                                        if (allow_generalization == 1) {
                                            type_level[inspected] = (-1);
                                        }
                                        else {
                                            type_level[inspected] = current_level;
                                        }
                                    }
                                }
                                else {
                                    if (type_kind[inspected] >= 4) {
                                        scan_nodes[scan_count] = type_left[inspected];
                                        scan_count += 1;
                                        if ((type_kind[inspected] == 4) || (type_kind[inspected] == 5)) {
                                            scan_nodes[scan_count] = type_right[inspected];
                                            scan_count += 1;
                                        }
                                    }
                                }
                            }
                        }
                        env_names[env_count] = node_names[current_node];
                        env_types[env_count] = left_type;
                        env_count += 1;
                        frame_phases[frame_slot] = 2;
                        child_node = node_right[current_node];
                    }
                    else {
                        if (current_kind == 15) {
                            work_left[0] = frame_first[frame_slot];
                            work_right[0] = left_type;
                            work_count = 1;
                            frame_phases[frame_slot] = 2;
                            child_node = node_right[current_node];
                            child_level = (current_level + 1);
                        }
                        else {
                            if ((current_kind == 7) || (current_kind == 8)) {
                                first_part = type_count;
                                type_count += 1;
                                type_parent[first_part] = first_part;
                                type_level[first_part] = current_level;
                                second_part = type_count;
                                type_count += 1;
                                type_parent[second_part] = second_part;
                                type_level[second_part] = current_level;
                                pair_type = type_count;
                                type_count += 1;
                                type_parent[pair_type] = pair_type;
                                type_kind[pair_type] = 5;
                                type_left[pair_type] = first_part;
                                type_right[pair_type] = second_part;
                                work_left[0] = left_type;
                                work_right[0] = pair_type;
                                work_count = 1;
                                result_type = first_part;
                                if (current_kind == 8) {
                                    result_type = second_part;
                                }
                                finished = 1;
                            }
                            else {
                                if (current_kind == 10) {
                                    result_type = type_count;
                                    type_count += 1;
                                    type_parent[result_type] = result_type;
                                    type_kind[result_type] = 6;
                                    type_left[result_type] = left_type;
                                    finished = 1;
                                }
                                else {
                                    if ((current_kind == 11) || (current_kind == 20)) {
                                        result_type = type_count;
                                        type_count += 1;
                                        type_parent[result_type] = result_type;
                                        type_level[result_type] = current_level;
                                        container_type = type_count;
                                        type_count += 1;
                                        type_parent[container_type] = container_type;
                                        type_kind[container_type] = 6;
                                        if (current_kind == 20) {
                                            type_kind[container_type] = 7;
                                        }
                                        type_left[container_type] = result_type;
                                        work_left[0] = left_type;
                                        work_right[0] = container_type;
                                        work_count = 1;
                                        finished = 1;
                                    }
                                    else {
                                        frame_first[frame_slot] = left_type;
                                        frame_phases[frame_slot] = 2;
                                        child_node = node_right[current_node];
                                        if (current_kind == 9) {
                                            work_left[0] = left_type;
                                            work_right[0] = 1;
                                            work_count = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            else {
                if (phase == 2) {
                    left_type = frame_first[frame_slot];
                    right_type = node_types[node_right[current_node]];
                    if ((current_kind == 13) || (current_kind == 14)) {
                        result_type = right_type;
                        env_count = frame_saved_env[frame_slot];
                        finished = 1;
                    }
                    else {
                        if (current_kind == 15) {
                            work_left[0] = frame_second[frame_slot];
                            work_right[0] = right_type;
                            work_count = 1;
                            frame_phases[frame_slot] = 3;
                        }
                        else {
                            if (current_kind == 9) {
                                frame_second[frame_slot] = right_type;
                                frame_phases[frame_slot] = 3;
                                child_node = node_extra[current_node];
                            }
                            else {
                                if (current_kind == 5) {
                                    result_type = type_count;
                                    type_count += 1;
                                    type_parent[result_type] = result_type;
                                    type_level[result_type] = current_level;
                                    function_type = type_count;
                                    type_count += 1;
                                    type_parent[function_type] = function_type;
                                    type_kind[function_type] = 4;
                                    type_left[function_type] = right_type;
                                    type_right[function_type] = result_type;
                                    work_left[0] = left_type;
                                    work_right[0] = function_type;
                                    work_count = 1;
                                    finished = 1;
                                }
                                else {
                                    if (current_kind == 6) {
                                        result_type = type_count;
                                        type_count += 1;
                                        type_parent[result_type] = result_type;
                                        type_kind[result_type] = 5;
                                        type_left[result_type] = left_type;
                                        type_right[result_type] = right_type;
                                        finished = 1;
                                    }
                                    else {
                                        if (current_kind == 12) {
                                            reference_type = type_count;
                                            type_count += 1;
                                            type_parent[reference_type] = reference_type;
                                            type_kind[reference_type] = 6;
                                            type_left[reference_type] = right_type;
                                            work_left[0] = left_type;
                                            work_right[0] = reference_type;
                                            work_count = 1;
                                            result_type = 2;
                                            finished = 1;
                                        }
                                        else {
                                            if ((current_kind == 16) || (current_kind == 17)) {
                                                work_left[0] = left_type;
                                                work_right[0] = 0;
                                                work_left[1] = right_type;
                                                work_right[1] = 0;
                                                work_count = 2;
                                                result_type = 0;
                                                if (current_kind == 17) {
                                                    result_type = 1;
                                                }
                                                finished = 1;
                                            }
                                            else {
                                                if (current_kind == 19) {
                                                    list_type = type_count;
                                                    type_count += 1;
                                                    type_parent[list_type] = list_type;
                                                    type_kind[list_type] = 7;
                                                    type_left[list_type] = left_type;
                                                    work_left[0] = right_type;
                                                    work_right[0] = list_type;
                                                    work_count = 1;
                                                    result_type = right_type;
                                                    finished = 1;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                else {
                    if (phase == 3) {
                        if (current_kind == 15) {
                            allow_generalization = 1;
                            source_type = frame_first[frame_slot];
                            scan_count = 1;
                            scan_nodes[0] = source_type;
                            mark_serial += 1;
                            while (scan_count > 0) {
                                scan_count -= 1;
                                inspected = scan_nodes[scan_count];
                                while (type_parent[inspected] != inspected) {
                                    inspected = type_parent[inspected];
                                }
                                if (visit_mark[inspected] == mark_serial) {
                                    continue;
                                }
                                visit_mark[inspected] = mark_serial;
                                if (type_kind[inspected] == 0) {
                                    if (type_level[inspected] > current_level) {
                                        if (allow_generalization == 1) {
                                            type_level[inspected] = (-1);
                                        }
                                        else {
                                            type_level[inspected] = current_level;
                                        }
                                    }
                                }
                                else {
                                    if (type_kind[inspected] >= 4) {
                                        scan_nodes[scan_count] = type_left[inspected];
                                        scan_count += 1;
                                        if ((type_kind[inspected] == 4) || (type_kind[inspected] == 5)) {
                                            scan_nodes[scan_count] = type_right[inspected];
                                            scan_count += 1;
                                        }
                                    }
                                }
                            }
                            source_type = frame_second[frame_slot];
                            scan_count = 1;
                            scan_nodes[0] = source_type;
                            mark_serial += 1;
                            while (scan_count > 0) {
                                scan_count -= 1;
                                inspected = scan_nodes[scan_count];
                                while (type_parent[inspected] != inspected) {
                                    inspected = type_parent[inspected];
                                }
                                if (visit_mark[inspected] == mark_serial) {
                                    continue;
                                }
                                visit_mark[inspected] = mark_serial;
                                if (type_kind[inspected] == 0) {
                                    if (type_level[inspected] > current_level) {
                                        if (allow_generalization == 1) {
                                            type_level[inspected] = (-1);
                                        }
                                        else {
                                            type_level[inspected] = current_level;
                                        }
                                    }
                                }
                                else {
                                    if (type_kind[inspected] >= 4) {
                                        scan_nodes[scan_count] = type_left[inspected];
                                        scan_count += 1;
                                        if ((type_kind[inspected] == 4) || (type_kind[inspected] == 5)) {
                                            scan_nodes[scan_count] = type_right[inspected];
                                            scan_count += 1;
                                        }
                                    }
                                }
                            }
                            child_node = node_extra[current_node];
                            frame_phases[frame_slot] = 4;
                        }
                        else {
                            result_type = node_types[node_extra[current_node]];
                            work_left[0] = frame_second[frame_slot];
                            work_right[0] = result_type;
                            work_count = 1;
                            finished = 1;
                        }
                    }
                    else {
                        if (phase == 4) {
                            result_type = node_types[node_extra[current_node]];
                            env_count = frame_saved_env[frame_slot];
                            finished = 1;
                        }
                    }
                }
            }
        }
        while ((work_count > 0) && (failed == 0)) {
            work_count -= 1;
            first_type = work_left[work_count];
            second_type = work_right[work_count];
            while (type_parent[first_type] != first_type) {
                first_type = type_parent[first_type];
            }
            while (type_parent[second_type] != second_type) {
                second_type = type_parent[second_type];
            }
            if (first_type == second_type) {
                continue;
            }
            if ((type_kind[first_type] != 0) && (type_kind[second_type] == 0)) {
                swap_type = first_type;
                first_type = second_type;
                second_type = swap_type;
            }
            if (type_kind[first_type] == 0) {
                scan_count = 1;
                scan_nodes[0] = second_type;
                mark_serial += 1;
                while ((scan_count > 0) && (failed == 0)) {
                    scan_count -= 1;
                    inspected = scan_nodes[scan_count];
                    while (type_parent[inspected] != inspected) {
                        inspected = type_parent[inspected];
                    }
                    if (inspected == first_type) {
                        failed = 1;
                    }
                    else {
                        if (visit_mark[inspected] != mark_serial) {
                            visit_mark[inspected] = mark_serial;
                            if (type_kind[inspected] == 0) {
                                type_level[inspected] = number_min(type_level[inspected], type_level[first_type]);
                            }
                            else {
                                if (type_kind[inspected] >= 4) {
                                    scan_nodes[scan_count] = type_left[inspected];
                                    scan_count += 1;
                                    if ((type_kind[inspected] == 4) || (type_kind[inspected] == 5)) {
                                        scan_nodes[scan_count] = type_right[inspected];
                                        scan_count += 1;
                                    }
                                }
                            }
                        }
                    }
                }
                if (failed == 0) {
                    type_parent[first_type] = second_type;
                }
            }
            else {
                if (type_kind[first_type] != type_kind[second_type]) {
                    failed = 1;
                }
                else {
                    if (type_kind[first_type] >= 4) {
                        work_left[work_count] = type_left[first_type];
                        work_right[work_count] = type_left[second_type];
                        work_count += 1;
                        if ((type_kind[first_type] == 4) || (type_kind[first_type] == 5)) {
                            work_left[work_count] = type_right[first_type];
                            work_right[work_count] = type_right[second_type];
                            work_count += 1;
                        }
                    }
                }
            }
        }
        if (finished == 1) {
            node_types[current_node] = result_type;
            frame_count -= 1;
        }
        else {
            if (child_node != (-1)) {
                frame_nodes[frame_count] = child_node;
                frame_phases[frame_count] = 0;
                frame_levels[frame_count] = child_level;
                frame_count += 1;
            }
        }
    }
    if (failed == 1) {
        emit_text("E");
    }
    else {
        canonical_count = 0;
        variable_count = 0;
        mark_serial += 1;
        copy_count = 1;
        copy_nodes[0] = node_types[(node_count - 1)];
        copy_phase[0] = 0;
        while (copy_count > 0) {
            copy_slot = (copy_count - 1);
            copied = copy_nodes[copy_slot];
            while (type_parent[copied] != copied) {
                copied = type_parent[copied];
            }
            copy_nodes[copy_slot] = copied;
            copied_kind = type_kind[copied];
            if (visit_mark[copied] == mark_serial) {
                copy_count -= 1;
                continue;
            }
            if ((copied_kind >= 4) && (copy_phase[copy_slot] == 0)) {
                copy_phase[copy_slot] = 1;
                copy_nodes[copy_count] = type_left[copied];
                copy_phase[copy_count] = 0;
                copy_count += 1;
            }
            else {
                if (((copied_kind == 4) || (copied_kind == 5)) && (copy_phase[copy_slot] == 1)) {
                    copy_phase[copy_slot] = 2;
                    copy_nodes[copy_count] = type_right[copied];
                    copy_phase[copy_count] = 0;
                    copy_count += 1;
                }
                else {
                    canonical_first = (-1);
                    canonical_second = (-1);
                    if (copied_kind == 0) {
                        canonical_first = variable_count;
                        variable_count += 1;
                    }
                    else {
                        if (copied_kind >= 4) {
                            child_type = type_left[copied];
                            while (type_parent[child_type] != child_type) {
                                child_type = type_parent[child_type];
                            }
                            canonical_first = copy_map[child_type];
                            if ((copied_kind == 4) || (copied_kind == 5)) {
                                child_type = type_right[copied];
                                while (type_parent[child_type] != child_type) {
                                    child_type = type_parent[child_type];
                                }
                                canonical_second = copy_map[child_type];
                            }
                        }
                    }
                    canonical_bucket = ((((copied_kind * 1000003) + ((canonical_first + 2) * 9176)) + ((canonical_second + 2) * 131)) % 32768);
                    canonical_id = (canonical_buckets[canonical_bucket] - 1);
                    while (canonical_id != (-1)) {
                        if ((canonical_kind[canonical_id] == copied_kind) && (canonical_left[canonical_id] == canonical_first) && (canonical_right[canonical_id] == canonical_second)) {
                            break;
                        }
                        canonical_id = (canonical_next[canonical_id] - 1);
                    }
                    if (canonical_id == (-1)) {
                        canonical_id = canonical_count;
                        canonical_count += 1;
                        canonical_kind[canonical_id] = copied_kind;
                        canonical_left[canonical_id] = canonical_first;
                        canonical_right[canonical_id] = canonical_second;
                        canonical_next[canonical_id] = canonical_buckets[canonical_bucket];
                        canonical_buckets[canonical_bucket] = (canonical_id + 1);
                    }
                    copy_map[copied] = canonical_id;
                    visit_mark[copied] = mark_serial;
                    copy_count -= 1;
                }
            }
        }
        root_type = node_types[(node_count - 1)];
        while (type_parent[root_type] != root_type) {
            root_type = type_parent[root_type];
        }
        emit_text("T");
        emit_number(canonical_count);
        emit_number(copy_map[root_type]);
        for (canonical_id = 0; canonical_id < canonical_count; canonical_id++) {
            emit_number(canonical_kind[canonical_id]);
            emit_number(canonical_left[canonical_id]);
            emit_number(canonical_right[canonical_id]);
        }
    }
    return output;
}
