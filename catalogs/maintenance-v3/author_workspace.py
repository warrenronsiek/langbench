"""Evaluator-only workspace maintenance authoring and immutable-log oracle.

Legacy behavior is conveyed by public native source, not restated as a complete
greenfield specification. Generated programs execute only in Docker validation.
"""
from __future__ import annotations

import ast
import copy
import json
import random
import re
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
NATIVE = runpy.run_path(str(ROOT / "native.py"))
SEED = 20261103
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}


class WorkspaceEmitter(NATIVE["NativeEmitter"]):
    def block(self, statements, indent=1):
        lines = []
        for node in statements:
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and node.value.func.id in ("start_path", "emit_char"):
                prefix = "    " * indent
                if node.value.func.id == "start_path":
                    line = {"c": 'if (output[0] != 0) strcat(output, " ");',
                            "rust": 'output.push(String::new());', "javascript": 'output.push("");'}[self.language]
                else:
                    argument = self.value(node.value.args[0])
                    line = {"c": f'{{ size_t end = strlen(output); output[end] = (char)({argument}); output[end + 1] = 0; }}',
                            "rust": f'output.last_mut().unwrap().push(char::from_u32(({argument}) as u32).unwrap());',
                            "javascript": f'output[output.length - 1] += String.fromCharCode({argument});'}[self.language]
                lines.append(prefix + line)
            else:
                lines.extend(super().block([node], indent))
        return lines

    def emit(self):
        source = super().emit()
        if self.language == "python":
            original = NATIVE["python_tokens"](False)
            replacement = '''    parts = line.split()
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
'''
        elif self.language == "javascript":
            original = "\n".join(NATIVE["javascript_tokens"](False))
            replacement = '''    const parts = line.trim().split(/\\s+/);
    const tokens = parts.map(part => /^-?\\d+$/.test(part) ? Number(part) : 0);
    const token_starts = [], token_lengths = [], characters = [];
    for (const part of parts) {
        token_starts.push(characters.length); token_lengths.push(part.length);
        for (let byte = 0; byte < part.length; byte++) characters.push(part.charCodeAt(byte));
    }'''
        elif self.language == "rust":
            original = "\n".join(NATIVE["rust_tokens"](False))
            replacement = '''    let mut tokens: Vec<i64> = Vec::new();
    let mut token_starts: Vec<i64> = Vec::new();
    let mut token_lengths: Vec<i64> = Vec::new();
    let mut characters: Vec<i64> = Vec::new();
    for part in line.split_whitespace() {
        tokens.push(part.parse::<i64>().unwrap_or(0));
        token_starts.push(characters.len() as i64); token_lengths.push(part.len() as i64);
        characters.extend(part.bytes().map(|byte| byte as i64));
    }'''
        else:
            original = "\n".join(NATIVE["c_tokens"](False))
            replacement = '''    long long tokens[512] = {0}, token_starts[512] = {0}, token_lengths[512] = {0};
    long long characters[16384] = {0}, character_count = 0, token_count = 0;
    char input[16384]; strcpy(input, line);
    char *part = strtok(input, " \\t\\r\\n");
    while (part != NULL) {
        token_starts[token_count] = character_count; token_lengths[token_count] = strlen(part);
        for (size_t byte = 0; byte < strlen(part); byte++) characters[character_count++] = (unsigned char)part[byte];
        tokens[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \\t\\r\\n");
    }'''
        assert original in source
        source = source.replace(original, replacement)
        return re.sub(r"}\n[ ]*else {", "} else {", source) if self.language != "python" else source


HEADER = '''Workspace index, legacy command protocol (one independent batch per line).
First token: command count. Remaining records:
0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
The implementation below is the definition of existing behavior and receipts.
Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
'''


INITIALIZE = '''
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
            if component_length == 2 and expanded[component_start] == 46 and expanded[component_start + 1] == 46:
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
        emit("ERR")
        continue
    identity = -1
    if operand_count > 0:
        identity = resolved[0]
'''


MUTATIONS = '''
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
            emit("COLLISION")
        elif identity < 0 and file_count == 12:
            emit("FULL")
        elif identity >= 0 and contents[identity] == argument:
            emit("NOOP")
            emit_number(identity)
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
            emit("PUT")
            emit_number(identity)
    elif kind == 1:
        if identity < 0:
            emit("MISS")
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
            emit("REMOVE")
            emit_number(identity)
    elif kind == 2 or kind == 3:
        dependency = resolved[1]
        if identity < 0 or dependency < 0:
            emit("MISS")
        else:
            desired = 0
            if kind == 2:
                desired = 1
            if edges[identity * 12 + dependency] == desired:
                emit("NOOP")
            else:
                edges[identity * 12 + dependency] = desired
                own_generations[identity] = next_generation
                changed[identity] = 1
                mutation = 1
                emit("EDGE")
            emit_number(identity)
            emit_number(dependency)
    elif kind == 4:
        equal = 1
        if alias_lengths[argument] != normalized_lengths[0]:
            equal = 0
        else:
            for character in range(normalized_lengths[0]):
                if aliases[argument * 80 + character] != normalized[character]:
                    equal = 0
        if equal == 1:
            emit("NOOP")
        else:
            alias_lengths[argument] = normalized_lengths[0]
            for character in range(normalized_lengths[0]):
                aliases[argument * 80 + character] = normalized[character]
            mutation = 1
            emit("ALIAS")
        emit_number(argument)
'''


FILE_RENAME = '''
        if identity < 0:
            emit("MISS")
        else:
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
                emit("NOOP")
                emit_number(identity)
            elif collision == 1:
                emit("COLLISION")
            else:
                path_lengths[identity] = normalized_lengths[1]
                for character in range(normalized_lengths[1]):
                    paths[identity * 80 + character] = normalized[80 + character]
                own_generations[identity] = next_generation
                changed[identity] = 1
                mutation = 1
                emit("RENAMED")
                emit_number(identity)
'''


FINALIZE = '''
    if mutation == 1:
        generation = next_generation
        for propagation in range(file_count):
            for owner in range(file_count):
                for dependency in range(file_count):
                    if edges[owner * 12 + dependency] == 1 and changed[dependency] == 1:
                        changed[owner] = 1
        for file in range(file_count):
            if active[file] == 1 and changed[file] == 1 and dirty_since[file] == 0:
                dirty_since[file] = generation
        for slot in range(4):
            cache_lengths[slot] = 0
'''


PATH_COMPARE = '''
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
'''


def indented(text, depth):
    return "\n".join("    " * depth + line if line else "" for line in text.strip().splitlines()) + "\n"


QUERIES = '''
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
        emit("LOOK")
        if hit >= 0:
            emit_number(cache_ids[hit])
            emit("HIT")
        else:
            emit_number(identity)
            emit("MISS")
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
        emit("DIRTY")
        emit_number(count)
        for step in range(count):
            selected = -1
            for candidate in range(file_count):
                if active[candidate] == 1 and dirty_since[candidate] > 0 and visited[candidate] == 0:
                    if selected < 0:
                        selected = candidate
                    else:
''' + indented(PATH_COMPARE, 6) + '''
                        if dirty_since[candidate] < dirty_since[selected] or (dirty_since[candidate] == dirty_since[selected] and less == 1):
                            selected = candidate
            visited[selected] = 1
            emit_number(selected)
            emit_number(dirty_since[selected])
            emit_number(own_generations[selected])
            start_path()
            for character in range(path_lengths[selected]):
                emit_char(paths[selected * 80 + character])
    elif kind == 7:
        if identity < 0:
            emit("MISS")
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
''' + indented(PATH_COMPARE, 8) + '''
                                if less == 1:
                                    selected = candidate
                if selected < 0:
                    cycle = 1
                    break
                ordering[order_count] = selected
                order_count += 1
                completed[selected] = 1
            if cycle == 1:
                emit("CYCLE")
            else:
                count = 0
                for step in range(order_count):
                    if dirty_since[ordering[step]] > 0:
                        count += 1
                emit("BUILD")
                emit_number(count)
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
                        emit_number(file)
                        emit_number(build_serial)
                        emit_number(total)
                emit("TOTAL")
                emit_number(cached_totals[identity])
    elif kind == 8:
        count = 0
        for file in range(file_count):
            if active[file] == 1:
                count += 1
        emit("STATE")
        emit_number(generation)
        emit_number(build_serial)
        emit_number(count)
        for file in range(file_count):
            if active[file] == 1:
                emit_number(file)
                start_path()
                for character in range(path_lengths[file]):
                    emit_char(paths[file * 80 + character])
                emit_number(contents[file])
                emit_number(own_generations[file])
                emit_number(dirty_since[file])
                emit_number(built_at[file])
                emit_number(cached_totals[file])
                count = 0
                for dependency in range(file_count):
                    count += edges[file * 12 + dependency]
                emit_number(count)
                for dependency in range(file_count):
                    if edges[file * 12 + dependency] == 1:
                        emit_number(dependency)
        count = 0
        for alias in range(4):
            if alias_lengths[alias] > 0:
                count += 1
        emit("ALIASES")
        emit_number(count)
        for alias in range(4):
            if alias_lengths[alias] > 0:
                emit_number(alias)
                start_path()
                for character in range(alias_lengths[alias]):
                    emit_char(aliases[alias * 80 + character])
        count = 0
        for slot in range(4):
            if cache_lengths[slot] > 0:
                count += 1
        emit("CACHE")
        emit_number(count)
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
            emit_number(cache_ids[selected_slot])
'''


DIRECTORY_MOVE = '''
        if identity >= 0:
''' + FILE_RENAME.split("        else:\n", 1)[1] + '''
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
                emit("ROOT")
            elif move_count == 0:
                emit("MISS")
            elif same == 1:
                emit("SAME")
            elif descendant == 1:
                emit("CYCLE")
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
                    emit("LONG")
                elif collision == 1:
                    emit("COLLISION")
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
                    emit("MOVED")
                    emit_number(move_count)
                    for file in range(file_count):
                        if moving[file] == 1:
                            emit_number(file)
'''


BASELINE = INITIALIZE + MUTATIONS + QUERIES + "    elif kind == 9:\n" + FILE_RENAME + FINALIZE
REFERENCE = INITIALIZE + MUTATIONS + QUERIES + "    elif kind == 9:\n" + DIRECTORY_MOVE + FINALIZE
for unused in ("candidate_paths = [0] * 960\n", "candidate_lengths = [0] * 12\n",
               "moving = [0] * 12\n", "candidate_aliases = [0] * 320\n",
               "candidate_alias_lengths = [0] * 4\n"):
    BASELINE = BASELINE.replace(unused, "")


def decode(line):
    parts = line.split()
    count, cursor, records = int(parts[0]), 1, []
    arities = (2, 1, 2, 2, 2, 1, 0, 1, 0, 2)
    for _ in range(count):
        kind = int(parts[cursor])
        cursor += 1
        records.append((kind, *parts[cursor:cursor + arities[kind]]))
        cursor += arities[kind]
    assert cursor == len(parts)
    return tuple(records)


def encode(records):
    return " ".join(map(str, [len(records), *[part for record in records for part in record]]))


def canonical(raw, aliases):
    if raw.startswith("@"):
        alias = int(raw[1])
        if alias not in aliases:
            return None
        raw = aliases[alias] + raw[2:]
    components = []
    for component in raw.split("/"):
        if component in ("", "."):
            continue
        if component == "..":
            if components:
                components.pop()
        else:
            components.append(component)
    normalized = "/" + "/".join(components)
    return normalized if len(normalized) <= 64 else None


def descendants(identity, files, edges):
    result, pending = set(), [identity]
    while pending:
        candidate = pending.pop()
        if candidate not in result:
            result.add(candidate)
            pending.extend(dependency for owner, dependency in edges if owner == candidate)
    return result


def fingerprint(identity, state):
    return tuple((file, state["files"][file]["version"])
                 for file in sorted(descendants(identity, state["files"], state["edges"])))


def collides(paths):
    return any(left == right or left.startswith(right + "/") or right.startswith(left + "/")
               for index, left in enumerate(paths) for right in paths[index + 1:])


def apply_record(previous, record, extended=True):
    """Persistent event replay: derive dirty state from cached dependency witnesses.

    Native code maintains reverse-reachability dirty flags and indexed path state.
    The oracle copies immutable event-prefix state and recomputes all fingerprints.
    """
    state = copy.deepcopy(previous)
    files, edges, aliases = state["files"], state["edges"], state["aliases"]
    kind, *arguments = record
    path_arguments = arguments[:1] if kind in (0, 1, 5, 7) else arguments if kind in (2, 3, 9) else arguments[1:] if kind == 4 else []
    paths = [canonical(raw, aliases) for raw in path_arguments]
    if any(path is None for path in paths):
        return state, ["ERR"]
    identities = [next((identity for identity, file in files.items() if file["path"] == path), None) for path in paths]
    identity = identities[0] if identities else None
    generation, mutation = state["generation"] + 1, False
    receipt = []
    if kind == 0:
        path, content = paths[0], int(arguments[1])
        if path == "/" or (identity is None and collides([path] + [file["path"] for file in files.values()])):
            receipt = ["COLLISION"]
        elif identity is None and state["next_id"] == 12:
            receipt = ["FULL"]
        elif identity is not None and files[identity]["content"] == content:
            receipt = ["NOOP", identity]
        else:
            if identity is None:
                identity = state["next_id"]
                state["next_id"] += 1
                files[identity] = {"path": path, "content": content, "version": generation,
                                   "since": 0, "built": 0, "total": 0, "witness": None}
            files[identity]["content"], files[identity]["version"] = content, generation
            mutation, receipt = True, ["PUT", identity]
    elif kind == 1:
        if identity is None:
            receipt = ["MISS"]
        else:
            for owner, dependency in edges:
                if dependency == identity:
                    files[owner]["version"] = generation
            del files[identity]
            state["edges"] = {(owner, dependency) for owner, dependency in edges if identity not in (owner, dependency)}
            mutation, receipt = True, ["REMOVE", identity]
    elif kind in (2, 3):
        dependency = identities[1]
        if identity is None or dependency is None:
            receipt = ["MISS"]
        else:
            edge = identity, dependency
            if (edge in edges) == (kind == 2):
                receipt = ["NOOP", identity, dependency]
            else:
                state["edges"] = edges | {edge} if kind == 2 else edges - {edge}
                files[identity]["version"] = generation
                mutation, receipt = True, ["EDGE", identity, dependency]
    elif kind == 4:
        alias = int(arguments[0])
        if aliases.get(alias) == paths[0]:
            receipt = ["NOOP", alias]
        else:
            aliases[alias] = paths[0]
            mutation, receipt = True, ["ALIAS", alias]
    elif kind == 5:
        path = paths[0]
        found = next((entry for entry in state["cache"] if entry[0] == path), None)
        state["cache"] = tuple(entry for entry in state["cache"] if entry[0] != path)
        found = found if found is not None else (path, identity if identity is not None else -1)
        hit = any(entry[0] == path for entry in previous["cache"])
        state["cache"] = (*state["cache"], found)[-4:]
        receipt = ["LOOK", found[1], "HIT" if hit else "MISS"]
    elif kind == 6:
        dirty = sorted((identity for identity, file in files.items() if file["since"]),
                       key=lambda identity: (files[identity]["since"], files[identity]["path"]))
        receipt = ["DIRTY", len(dirty), *[part for identity in dirty
                   for part in (identity, files[identity]["since"], files[identity]["version"], files[identity]["path"])]]
    elif kind == 7:
        if identity is None:
            receipt = ["MISS"]
        else:
            selected = descendants(identity, files, edges)
            # DFS proves acyclicity separately from the native topological scan.
            visiting, complete = set(), set()
            def visit(file):
                if file in visiting: return False
                if file in complete: return True
                visiting.add(file)
                if any(not visit(dependency) for owner, dependency in edges if owner == file): return False
                visiting.remove(file)
                complete.add(file)
                return True
            if not visit(identity):
                receipt = ["CYCLE"]
            else:
                order, remaining = [], set(selected)
                while remaining:
                    available = [file for file in remaining if not any(owner == file and dependency in remaining for owner, dependency in edges)]
                    chosen = min(available, key=lambda file: files[file]["path"])
                    order.append(chosen)
                    remaining.remove(chosen)
                dirty = [file for file in order if files[file]["since"]]
                receipt = ["BUILD", len(dirty)]
                for file in dirty:
                    state["build_serial"] += 1
                    files[file]["built"] = state["build_serial"]
                    files[file]["total"] = sum(files[dependency]["content"] for dependency in descendants(file, files, edges))
                    files[file]["witness"] = fingerprint(file, state)
                    files[file]["since"] = 0
                    receipt.extend((file, files[file]["built"], files[file]["total"]))
                receipt.extend(("TOTAL", files[identity]["total"]))
    elif kind == 8:
        receipt = ["STATE", state["generation"], state["build_serial"], len(files)]
        for file in sorted(files):
            item = files[file]
            dependencies = sorted(dependency for owner, dependency in edges if owner == file)
            receipt.extend((file, item["path"], item["content"], item["version"], item["since"], item["built"], item["total"], len(dependencies), *dependencies))
        receipt.extend(("ALIASES", len(aliases), *[part for alias in sorted(aliases) for part in (alias, aliases[alias])]))
        receipt.extend(("CACHE", len(state["cache"]), *[part for entry in state["cache"] for part in entry]))
    elif kind == 9 and identity is not None:
        source, destination = paths
        others = [file["path"] for file_id, file in files.items() if file_id != identity]
        if source == destination:
            receipt = ["NOOP", identity]
        elif destination == "/" or collides(others + [destination]):
            receipt = ["COLLISION"]
        else:
            files[identity]["path"], files[identity]["version"] = destination, generation
            mutation, receipt = True, ["RENAMED", identity]
    elif kind == 9:
        source, destination = paths
        moving = {file for file, item in files.items() if item["path"].startswith(source + "/")}
        if not extended:
            receipt = ["MISS"]
        elif source == "/" or destination == "/":
            receipt = ["ROOT"]
        elif not moving:
            receipt = ["MISS"]
        elif source == destination:
            receipt = ["SAME"]
        elif destination.startswith(source + "/"):
            receipt = ["CYCLE"]
        else:
            new_paths = {file: destination + item["path"][len(source):] if file in moving else item["path"] for file, item in files.items()}
            new_aliases = {alias: destination + prefix[len(source):] if prefix == source or prefix.startswith(source + "/") else prefix for alias, prefix in aliases.items()}
            if any(len(path) > 64 for path in (*new_paths.values(), *new_aliases.values())):
                receipt = ["LONG"]
            elif collides(list(new_paths.values())):
                receipt = ["COLLISION"]
            else:
                for file in moving:
                    files[file]["path"], files[file]["version"] = new_paths[file], generation
                state["aliases"] = new_aliases
                mutation, receipt = True, ["MOVED", len(moving), *sorted(moving)]
    if mutation:
        state["generation"] = generation
        state["cache"] = ()
        # Recompute stale build witnesses, rather than propagating native dirty bits.
        for file, item in files.items():
            stale = item["witness"] is None or item["witness"] != fingerprint(file, state)
            if stale:
                item["since"] = item["since"] or generation
            else:
                item["since"] = 0
    return state, receipt


def oracle(line, extended=True):
    state = {"generation": 0, "build_serial": 0, "next_id": 0,
             "files": {}, "edges": set(), "aliases": {}, "cache": ()}
    receipts = []
    immutable_log = decode(line)
    for record in immutable_log:
        state, receipt = apply_record(state, record, extended)
        receipts.extend(map(str, receipt))
    return " ".join(receipts)


CONTRACT = '''# Atomic directory moves in the workspace index

Maintain the supplied workspace-index implementation. Its public source defines
the existing command language, receipts, normalization/alias behavior, stable IDs,
dependency updates, generation/dirty ordering, lookup cache, and build receipts.
Preserve every existing behavior, including exact-file RENAME. Rewrites are allowed;
only the designated solution module is editable, and the visible caller stays fixed.

Extend RENAME (opcode 9, two path operands) to an *implicit directory*: a canonical
source prefix with at least one active file strictly below it and no exact file.
Normalize both operands using existing code and the pre-command alias state.
Replace that prefix in every descendant file path, on a slash boundary. Preserve
file IDs, contents, and every dependency edge; names like /ab are outside /a.
Existing exact-file rename remains governed by the supplied legacy implementation.

For directory moves, apply these checks in order: either canonical operand is root
=> ROOT; no source descendants => MISS; equal source/destination => SAME; destination
strictly below source => CYCLE. These receipts change nothing. Otherwise calculate
all rewritten file paths and rewrite each alias prefix equal to or strictly below
the source (including aliases currently pointing to a missing descendant). Aliases
outside the source remain unchanged. If any rewritten file/alias exceeds 64 bytes,
return LONG. If final active file paths duplicate or put one file above another,
return COLLISION. Disjoint implicit destination directories may merge. Failures are
atomic: no paths, aliases, generations, dirty state, build metadata, or lookup cache
may change. Root rejection applies only to this new directory branch.

A successful directory move is one mutation: advance the existing generation once,
stamp every moved file with that generation, and apply the existing invalidation
rules to all moved files and their reverse dependents. Existing dirty-since values
are retained; newly dirty files use this one generation. Invalidate the whole lookup
cache exactly as for existing successful path mutations; preserve cached build
metadata until normal rebuilding. Return `MOVED count id...`, moved IDs ascending.
Subsequent commands use the new paths/aliases. Do not change error/no-op semantics
of any legacy operation or add additional output.

Input envelope/bounds: each line is an independent complete batch of 0..60 commands.
Command schemas and all legacy semantics are in the supplied source. Path tokens
are nonempty ASCII, at most 64 bytes; components use lowercase letters, digits,
underscore or hyphen, plus . and .. and repeated slash separators. An optional
leading @0..@3 expands that alias and is followed by end-of-token or a slash.
Undefined aliases and fully normalized expanded paths over 64 bytes retain the existing ERR behavior.
Alias IDs are 0..3; content integers -99..99. The existing twelve lifetime-file-ID
limit and four-entry lookup cache remain unchanged. Preserve complete receipts and
state witnesses, not summaries. Public examples below include legacy setup commands;
read the source to understand their existing behavior.
'''


PUBLIC_RECORDS = [
    [(0, "/a/x", 1), (0, "/b", 9), (2, "/b", "/a/x"), (7, "/b"),
     (4, 0, "/a"), (5, "@0/x"), (9, "/a", "/z"), (5, "@0/x"), (7, "/b"), (8,)],
    [(0, "/src/x", 2), (0, "/dst/x", 3), (4, 0, "/src"), (5, "@0/x"),
     (9, "/src", "/dst"), (5, "@0/x"), (8,)],
    [(0, "/src/z", 3), (0, "/src/a", 2), (0, "/other/k", 7),
     (2, "/other/k", "/src/a"), (7, "/other/k"), (4, 0, "/src"),
     (9, "/src/./", "/dst/../merged"), (6,), (7, "/other/k"), (8,)],
]


def inputs():
    rng = random.Random(SEED)
    regression = [encode([]), encode([(8,)]), encode([(0, "/a", 1), (0, "/a-b", 2), (0, "/a/x", 3), (8,)])]
    for index in range(47):
        state = {"generation": 0, "build_serial": 0, "next_id": 0,
                 "files": {}, "edges": set(), "aliases": {}, "cache": ()}
        records = []
        pool = ["/a/x", "/a/z", "/b/y", "/b/z", "/c", "/c/d", "/ab/k",
                "/a/./x", "/b/../a/z", "../q", "@0/x", "@1/y"]
        for step in range(20 + index % 25):
            kind = rng.randrange(10)
            actual = [file["path"] for file in state["files"].values()]
            path = rng.choice(actual) if actual and rng.random() < .65 else rng.choice(pool)
            if kind == 0: record = (0, path, rng.randint(-99, 99))
            elif kind in (1, 5, 7): record = (kind, path)
            elif kind in (2, 3): record = (kind, path, rng.choice(actual or pool))
            elif kind == 4: record = (4, rng.randrange(4), rng.choice(["/a", "/b", "/", "@0/../c"]))
            elif kind in (6, 8): record = (kind,)
            else: record = (9, rng.choice(actual) if actual else "/absent-file", rng.choice(pool))
            records.append(record)
            state, _ = apply_record(state, (record[0], *map(str, record[1:])), False)
        records.extend([(6,), (8,)])
        regression.append(encode(records))
    full_paths = ["/" + chr(97 + index) * 63 for index in range(12)]
    maximal = [(0, path, index - 6) for index, path in enumerate(full_paths)]
    maximal += [(4, alias, full_paths[alias]) for alias in range(4)]
    maximal += [(5, path) for path in full_paths[:4]]
    maximal += [(8,)] * 40
    curated = [
        [(0, f"/f{index}", index) for index in range(12)] + [(0, "/overflow", 1), (1, "/f0"), (0, "/fresh", 2), (8,)],
        [(0, f"/f{index}", index) for index in range(12)] + [(2, f"/f{index}", f"/f{index - 1}") for index in range(1, 12)] + [(7, "/f11"), (0, "/f0", -99), (6,), (7, "/f11"), (8,)],
        [(0, "/z", 1), (0, "/a", 2), (0, "/b", 3), (0, "/root", 4), (2, "/root", "/a"), (2, "/root", "/b"), (2, "/a", "/z"), (2, "/b", "/z"), (7, "/root"), (1, "/z"), (6,), (7, "/root"), (8,)],
        [(0, "/a", 1), (0, "/b", 2), (2, "/a", "/a"), (7, "/a"), (3, "/a", "/a"), (2, "/a", "/b"), (2, "/b", "/a"), (7, "/a"), (3, "/b", "/a"), (7, "/a"), (8,)],
        [(5, "/a"), (5, "/b"), (5, "/c"), (5, "/d"), (5, "/a"), (5, "/e"), (5, "/b"), (8,), (0, "/a", 4), (5, "/a"), (5, "/a"), (8,)],
        [(0, "/a/x", 1), (4, 0, "/a/./"), (5, "@0//x"), (5, "/a/x"), (4, 1, "/" + "z" * 63), (5, "@1/.."), (5, "@1/x"), (5, "@3/x"), (5, "../../a/./x"), (8,)],
        [(0, "/a/file", 1), (4, 0, "/a/file"), (5, "@0"), (9, "/a/file", "/b/file"), (5, "@0"), (5, "/b/file"), (5, "/b/file"), (8,)],
        [(0, "/a", 1), (4, 0, "/a"), (9, "/a", "/a/x"), (5, "@0/x"), (8,)],
        [(0, "/a/x", 1), (4, 0, "/a"), (5, "@0/x"), (1, "@0/x"), (5, "@0/x"), (0, "/a/x", 2), (5, "@0/x"), (8,)],
        maximal,
    ]
    regression[3:13] = [encode(records) for records in curated]
    feature_records = [
        [(0, "/a/x", 1), (0, "/a/y", 2), (9, "/a", "/b"), (8,)],
        [(0, "/a/x", 1), (0, "/b/x", 2), (4, 0, "/a"), (5, "@0/x"), (9, "/a", "/b"), (5, "@0/x"), (8,)],
        [(0, "/a/x", 1), (0, "/ab/x", 2), (4, 0, "/ab"), (9, "/a", "/z"), (5, "@0/x"), (8,)],
        [(0, "/a/x", 1), (9, "/a", "/a/x/y"), (8,)],
        [(0, "/a/x", 1), (9, "/a/./", "/a"), (8,)],
        [(0, "/a/x", 1), (9, "/", "/z"), (9, "/a", "/"), (8,)],
        [(0, "/a/x", 1), (9, "/missing", "/z"), (8,)],
        [(0, "/a/x", 1), (0, "/b/other", 2), (9, "/a", "/b"), (8,)],
        [(0, "/a/x", 1), (0, "/outside", 2), (2, "/outside", "/a/x"), (7, "/outside"), (9, "/a", "/z"), (6,), (7, "/outside"), (8,)],
        [(0, "/a/x", 1), (4, 0, "/a"), (4, 1, "/a/missing"), (5, "@0/x"), (9, "@0", "/b"), (5, "@0/x"), (5, "@1"), (8,)],
        [(0, "/a/" + "x" * 61, 1), (9, "/a", "/long"), (8,)],
        [(0, "/a/x", 1), (4, 0, "/a/" + "x" * 61), (9, "/a", "/long"), (8,)],
        [(0, "/a/x", 1), (0, "/a/y", 2), (2, "/a/x", "/a/y"), (2, "/a/y", "/a/x"), (9, "/a", "/b"), (7, "/b/x"), (8,)],
        [(0, "/a/x", 1), (0, "/a/y", 2), (5, "/a/x"), (5, "/z/x"), (9, "/a", "/z"), (5, "/a/x"), (5, "/z/x"), (8,)],
        [(0, "/a/b/x", 1), (0, "/a/other", 2), (9, "/a/b", "/a"), (8,)],
    ]
    for index in range(35):
        source = rng.choice(["/src", "/tree", "/q/r"])
        destination = rng.choice(["/dest", "/new", "/merged"])
        records = [(0, source + "/z", rng.randint(-99, 99)),
                   (0, source + "/sub/a", rng.randint(-99, 99)),
                   (0, "/external/main", rng.randint(-99, 99)),
                   (0, destination + "/other", rng.randint(-99, 99)),
                   (2, "/external/main", source + "/z"),
                   (2, source + "/sub/a", source + "/z"),
                   (4, 0, source), (4, 1, source + "/sub"),
                   (7, "/external/main"), (7, source + "/sub/a"),
                   (5, source + "/z"), (5, "@0/z"), (6,)]
        if index % 7 == 0: destination = source + "/nested"
        elif index % 7 == 1:
            records.append((0, destination + "/z", 4))
        elif index % 7 == 2: destination = source
        records += [(9, source, destination), (5, "@0/z"), (5, "@1/a"),
                    (6,), (7, "/external/main"), (8,)]
        feature_records.append(records)
    feature = [encode(records) for records in feature_records]
    assert len(regression) == len(feature) == 50
    assert len(set(regression + feature)) == 100
    assert not set(regression + feature) & {encode(records) for records in PUBLIC_RECORDS}
    return regression, feature


def authored_files():
    family = ROOT / "workspace-index"
    regression, feature = inputs()
    cases = [{"id": f"{kind}-{index:03}", "kind": kind,
              "requirement": "source-defined-legacy" if kind == "regression" else "atomic-directory-move",
              "stdin": line, "stdout": oracle(line)}
             for kind, lines in (("regression", regression), ("feature", feature))
             for index, line in enumerate(lines)]
    examples = [{"id": f"public-{index:03}", "kind": "feature", "requirement": "atomic-directory-move",
                 "stdin": encode(records), "stdout": oracle(encode(records))}
                for index, records in enumerate(PUBLIC_RECORDS)]
    files = {family / "task.json": json.dumps({"id": "workspace-index", "title": "Atomic workspace directory moves", "cases": cases, "examples": examples}, indent=2) + "\n",
             family / "contract.md": CONTRACT + "\nPublic examples:\n" + "".join(f'- `{case["stdin"]}` => `{case["stdout"]}`\n' for case in examples)}
    for language, extension in LANGUAGES.items():
        manifest = NATIVE["MANIFESTS"][language]
        runner = NATIVE["RUNNERS"][language]
        for naming in ("descriptive", "short"):
            directory = family / "variants" / language / naming
            files[directory / "variant.json"] = json.dumps({**manifest, "task": "workspace-index", "naming": naming}, indent=2) + "\n"
            files[directory / "starter" / runner["name"]] = runner["source"]
            for role, program in (("starter", BASELINE), ("reference", REFERENCE)):
                native = WorkspaceEmitter(program, language).emit()
                header = "\n".join(("# " if language == "python" else "// ") + line for line in HEADER.splitlines()) + "\n"
                files[directory / role / manifest["source"]] = header + (NATIVE["shorten"](native, program) if naming == "short" else native)
    native = WorkspaceEmitter(REFERENCE, "python").emit()
    fault_records = [
        {"id": "no-rename-reverse-invalidation", "old": "if edges[owner * 12 + dependency] == 1 and changed[dependency] == 1:",
         "new": "if edges[owner * 12 + dependency] == 1 and changed[dependency] == 1 and kind != 9:"},
        {"id": "stale-rename-lookups", "old": "for slot in range(4):\n                cache_lengths[slot] = 0",
         "new": "for slot in range(4):\n                if kind != 9:\n                    cache_lengths[slot] = 0"},
        {"id": "aliases-do-not-follow-directory", "old": "aliases[alias * 80 + character] = candidate_aliases[alias * 80 + character]",
         "new": "aliases[alias * 80 + character] = aliases[alias * 80 + character]"},
    ]
    for fault in fault_records:
        assert native.count(fault["old"]) == 1, fault
    files[family / "mutations.json"] = json.dumps(fault_records, indent=2) + "\n"
    files[family / "provenance.json"] = json.dumps({
        "origin": "synthetic maintenance excerpt authored before maintenance-v3 pilot observations",
        "generator": "catalogs/maintenance-v3/author_workspace.py", "seed": SEED,
        "legacy_behavior_source": "public native starter implementation; contract specifies only directory-move delta",
        "oracle": "immutable operation-prefix replay with dict/set state and recomputed cached dependency fingerprints",
        "native": "indexed path arrays, mutable adjacency, incremental reverse invalidation and cached build totals",
        "cases": {"regression": 50, "feature": 50, "public": 3},
        "naming": "lexical identifier replacement; quoted text, public solve, and caller preserved",
        "native_faults": [fault["id"] for fault in fault_records],
        "bounds": "12 lifetime files, 4 aliases and lookup slots, 60 commands, 64-byte ASCII paths; final per-state output below 2KiB, per-line below 128KiB; authored population checked against sandbox capture cap",
        "independently_reviewed_capacity_proof": {
            "max_input_tokens": 181, "token_capacity": 512,
            "input_bytes_upper_bound": 7923, "input_capacity": 16384,
            "alias_expansion_max_characters": 126, "normal_buffer_capacity": 192,
            "component_stack_max": 64, "component_stack_capacity": 96,
            "candidate_path_capacity": 80, "candidate_paths_over_64_rejected_before_copy": True,
            "state_receipt_bytes_upper_bound": 1978,
            "batch_output_bytes_upper_bound_including_newline": 118681,
            "specimen_output_and_external_capture_capacity": 131072,
            "derivation": "STATE: <=12 files*117 bytes including12dependencyIDs,4aliases*67,4lookup entries*68 plus headers; every other receipt is smaller; <=60 commands. Build serial<=720, generations<=60, cached totals -1188..1188.",
        },
        "limitations": "shared LLM authorship, synthetic source-defined legacy behavior and shared explicit native emission; finite cases/mutations do not prove complete equivalence or representative maintenance difficulty",
    }, indent=2) + "\n"
    return files


def main():
    files = authored_files()
    if "--check" in sys.argv:
        changed = [str(path.relative_to(ROOT)) for path, content in files.items() if not path.is_file() or path.read_text() != content]
        if changed: raise SystemExit("Workspace authored bytes differ: " + ", ".join(changed))
        print(f"Verified {len(files)} deterministic workspace files.")
    else:
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        print(f"Wrote {len(files)} deterministic workspace files.")


if __name__ == "__main__":
    main()
