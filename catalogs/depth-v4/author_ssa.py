"""Retained SSA maintenance author and independent path/set oracle.

Only trusted authoring/oracle code executes here. Native specimens execute in Docker.
"""
from __future__ import annotations

import json
import random
import sys
import textwrap
from pathlib import Path

from native import MANIFESTS, RUNNERS, NativeEmitter, shorten

ROOT = Path(__file__).resolve().parent
FAMILY = "pruned-ssa"
SEED = 20261104


def encode(mode, variables, blocks):
    values = [mode, len(blocks), variables]
    for successors, instructions in blocks:
        values += [len(successors), *successors, len(instructions)]
        values += [item for instruction in instructions for item in instruction]
    return " ".join(map(str, values))


def decode(line):
    values = iter(map(int, line.split()))
    mode, count, variables = next(values), next(values), next(values)
    blocks = []
    for _ in range(count):
        successors = tuple(next(values) for _ in range(next(values)))
        instructions = tuple((next(values), next(values)) for _ in range(next(values)))
        blocks.append((successors, instructions))
    return mode, variables, blocks


def oracle(line):
    """Path-avoidance dominators, path liveness, immutable recursive renaming.

    Phi cleanup uses per-node DFS reachability and set components rather than
    the native implementation's flat transitive-closure adjacency matrix.
    """
    mode, variables, blocks = decode(line)
    count = len(blocks)

    def reachable_without(removed):
        seen, work = set(), [0] if removed != 0 else []
        while work:
            block = work.pop()
            if block == removed or block in seen:
                continue
            seen.add(block)
            work.extend(blocks[block][0])
        return seen

    reachable = reachable_without(-1)
    dominators = {block: {candidate for candidate in reachable
                          if block not in reachable_without(candidate)} for block in reachable}
    immediate = {0: -1}
    for block in reachable - {0}:
        immediate[block] = max(dominators[block] - {block}, key=lambda item: len(dominators[item]))
    predecessors = {block: [(pred, slot) for pred in sorted(reachable)
                            for slot, target in enumerate(blocks[pred][0]) if target == block]
                    for block in reachable}
    frontiers = {block: {target for target in reachable
                         if any(block in dominators[pred] for pred, _ in predecessors[target])
                         and (block == target or block not in dominators[target])}
                 for block in reachable}

    def live_from(start, variable):
        pending, visited = [start], set()
        while pending:
            block = pending.pop()
            if block in visited:
                continue
            visited.add(block)
            killed = False
            for defined, used in blocks[block][1]:
                if used & (1 << variable):
                    return True
                if defined == variable:
                    killed = True
                    break
            if not killed:
                pending.extend(blocks[block][0])
        return False

    live_in = {block: {variable for variable in range(variables) if live_from(block, variable)}
               for block in reachable}
    live_out = {block: set().union(*(live_in[target] for target in blocks[block][0]))
                for block in reachable}
    mask = lambda items: sum(1 << item for item in items)
    output = [count, mask(reachable)]
    for block in range(count):
        output += ([block, immediate[block], mask(dominators[block]), mask(frontiers[block]),
                    mask(live_in[block]), mask(live_out[block])] if block in reachable
                   else [block, -2, 0, 0, 0, 0])
    if mode == 0:
        return " ".join(map(str, output))

    placement = set()
    for variable in range(variables):
        work = {0} | {block for block in reachable
                      if any(defined == variable for defined, _ in blocks[block][1])}
        done = set()
        while work:
            defining = work.pop()
            if defining in done:
                continue
            done.add(defining)
            for target in frontiers[defining]:
                if variable in live_in[target]:
                    placement.add((target, variable))
                    work.add(target)
    phi, ledger, ends = {}, {}, {}
    counters = [0] * variables

    def rename(block, inherited):
        current = dict(inherited)
        for variable in range(variables):
            if (block, variable) in placement:
                counters[variable] += 1
                current[variable] = variable * 128 + counters[variable]
                phi[block, variable] = current[variable]
        for index, (defined, used) in enumerate(blocks[block][1]):
            reads = [(variable, current[variable]) for variable in range(variables)
                     if used & (1 << variable)]
            version = -1
            if defined >= 0:
                counters[defined] += 1
                version = current[defined] = defined * 128 + counters[defined]
            ledger[block, index] = (version, reads)
        ends[block] = dict(current)
        for child in sorted(candidate for candidate in reachable if immediate[candidate] == block):
            rename(child, current)

    rename(0, {variable: variable * 128 for variable in range(variables)})
    operands = {version: [ends[pred][variable] for pred, _ in predecessors[block]]
                for (block, variable), version in phi.items()}
    # A self-reading definition with no other reads is the IR's identity COPY.
    # Copy versions keep their canonical IDs but carry no new value identity.
    copies = {(block, index): (version, dict(reads)[defined])
              for (block, index), (version, reads) in ledger.items()
              for defined, used in [blocks[block][1][index]]
              if defined >= 0 and used == (1 << defined)}
    aliases = {version: operand for version, operand in copies.values()}

    def representative(version):
        while version in aliases:
            version = aliases[version]
        return version

    changed = True
    while changed:
        changed = False
        active = set(operands) - aliases.keys()
        edges = {item: {representative(value) for value in operands[item]} for item in active}
        reach = {}
        for start in active:
            visited, pending = set(), [start]
            while pending:
                item = pending.pop()
                if item in visited:
                    continue
                visited.add(item)
                pending.extend(edges[item] & active - visited)
            reach[start] = visited
        components = {frozenset(item for item in active if item in reach[start] and start in reach[item])
                      for start in active}
        for group in components:
            external = {representative(value) for item in group for value in operands[item]} - group
            if len(external) == 1:
                target = next(iter(external))
                aliases.update({item: target for item in group})
                changed = True

    output += [777, len(phi)]
    for (block, variable), version in sorted(phi.items()):
        output += [block, variable, version, representative(version)]
    output += [len(copies)]
    for (block, index), (version, operand) in sorted(copies.items()):
        output += [block, index, version, representative(version)]
    survivors = [(pair, version) for pair, version in sorted(phi.items()) if version not in aliases]
    output += [len(survivors)]
    for (block, variable), version in survivors:
        output += [block, variable, version, len(predecessors[block])]
        for (pred, slot), value in zip(predecessors[block], operands[version]):
            output += [pred, slot, representative(value)]
    output += [len(ledger)]
    for (block, index), (version, reads) in sorted(ledger.items()):
        output += [block, index, version, len(reads)]
        for variable, value in reads:
            output += [variable, representative(value)]
    output += [888, *counters]
    return " ".join(map(str, output))


LEGACY = r'''
mode = tokens[0]
block_count = tokens[1]
variable_count = tokens[2]
if mode != 0:
    emit_number(-7)
    return
successor_count = [0] * 8
successors = [0] * 16
instruction_count = [0] * 8
definitions = [0] * 24
uses = [0] * 24
reachable = [0] * 8
dominators = [0] * 8
frontiers = [0] * 8
immediate = [0] * 8
local_use = [0] * 8
local_definition = [0] * 8
live_in = [0] * 8
live_out = [0] * 8
cursor = 3
for block in range(block_count):
    successor_count[block] = tokens[cursor]
    cursor += 1
    for slot in range(successor_count[block]):
        successors[block * 2 + slot] = tokens[cursor]
        cursor += 1
    instruction_count[block] = tokens[cursor]
    cursor += 1
    for index in range(instruction_count[block]):
        defined = tokens[cursor]
        used = tokens[cursor + 1]
        cursor += 2
        definitions[block * 3 + index] = defined
        uses[block * 3 + index] = used
        local_use[block] = local_use[block] | (used & ~local_definition[block])
        if defined >= 0:
            local_definition[block] = local_definition[block] | (1 << defined)
reachable[0] = 1
for iteration in range(block_count):
    for block in range(block_count):
        if reachable[block] == 1:
            for slot in range(successor_count[block]):
                reachable[successors[block * 2 + slot]] = 1
reachable_mask = 0
for block in range(block_count):
    if reachable[block] == 1:
        reachable_mask = reachable_mask | (1 << block)
for block in range(block_count):
    dominators[block] = reachable_mask
    if reachable[block] == 0:
        dominators[block] = 0
dominators[0] = 1
changed = 1
while changed == 1:
    changed = 0
    for block in range(1, block_count):
        if reachable[block] == 1:
            intersection = reachable_mask
            for predecessor in range(block_count):
                if reachable[predecessor] == 1:
                    for slot in range(successor_count[predecessor]):
                        if successors[predecessor * 2 + slot] == block:
                            intersection = intersection & dominators[predecessor]
            updated = intersection | (1 << block)
            if updated != dominators[block]:
                dominators[block] = updated
                changed = 1
for block in range(block_count):
    immediate[block] = -2
    if reachable[block] == 1:
        immediate[block] = -1
        for candidate in range(block_count):
            if candidate != block and (dominators[block] & (1 << candidate)) != 0:
                deepest = 1
                for other in range(block_count):
                    if other != block and other != candidate and (dominators[block] & (1 << other)) != 0 and (dominators[other] & (1 << candidate)) != 0:
                        deepest = 0
                if deepest == 1:
                    immediate[block] = candidate
        for target in range(block_count):
            if reachable[target] == 1 and (target == block or (dominators[target] & (1 << block)) == 0):
                for predecessor in range(block_count):
                    if reachable[predecessor] == 1 and (dominators[predecessor] & (1 << block)) != 0:
                        for slot in range(successor_count[predecessor]):
                            if successors[predecessor * 2 + slot] == target:
                                frontiers[block] = frontiers[block] | (1 << target)
changed = 1
while changed == 1:
    changed = 0
    for block in range(block_count):
        if reachable[block] == 1:
            outgoing = 0
            for slot in range(successor_count[block]):
                outgoing = outgoing | live_in[successors[block * 2 + slot]]
            incoming = local_use[block] | (outgoing & ~local_definition[block])
            if incoming != live_in[block] or outgoing != live_out[block]:
                changed = 1
                live_in[block] = incoming
                live_out[block] = outgoing
emit_number(block_count)
emit_number(reachable_mask)
for block in range(block_count):
    emit_number(block)
    emit_number(immediate[block])
    emit_number(dominators[block])
    emit_number(frontiers[block])
    emit_number(live_in[block])
    emit_number(live_out[block])
'''

EXTENSION = r'''
if mode == 0:
    return
placement = [0] * 32
phi_version = [0] * 32
end_version = [0] * 32
counters = [0] * 4
instruction_version = [0] * 24
read_version = [0] * 96
visited = [0] * 8
representatives = [0] * 512
is_phi = [0] * 512
connections = [0] * 1024
for reference in range(512):
    representatives[reference] = reference
for variable in range(variable_count):
    defining = 1
    for block in range(block_count):
        if reachable[block] == 1 and (local_definition[block] & (1 << variable)) != 0:
            defining = defining | (1 << block)
    changed = 1
    while changed == 1:
        changed = 0
        for block in range(block_count):
            if (defining & (1 << block)) != 0:
                for target in range(block_count):
                    address = target * 4 + variable
                    if (frontiers[block] & (1 << target)) != 0 and (live_in[target] & (1 << variable)) != 0 and placement[address] == 0:
                        placement[address] = 1
                        defining = defining | (1 << target)
                        changed = 1
block = 0
while block >= 0:
    if visited[block] == 0:
        visited[block] = 1
        for variable in range(variable_count):
            address = block * 4 + variable
            value = variable * 128
            if immediate[block] >= 0:
                value = end_version[immediate[block] * 4 + variable]
            if placement[address] == 1:
                counters[variable] += 1
                value = variable * 128 + counters[variable]
                phi_version[address] = value
                is_phi[value] = 1
            end_version[address] = value
        for index in range(instruction_count[block]):
            instruction = block * 3 + index
            for variable in range(variable_count):
                read_version[instruction * 4 + variable] = end_version[block * 4 + variable]
            defined = definitions[instruction]
            instruction_version[instruction] = -1
            if defined >= 0:
                counters[defined] += 1
                value = defined * 128 + counters[defined]
                instruction_version[instruction] = value
                end_version[block * 4 + defined] = value
    child = -1
    for candidate in range(block_count):
        if immediate[candidate] == block and visited[candidate] == 0 and child == -1:
            child = candidate
    if child >= 0:
        block = child
    else:
        block = immediate[block]
copy_count = 0
for block in range(block_count):
    if reachable[block] == 1:
        for index in range(instruction_count[block]):
            instruction = block * 3 + index
            defined = definitions[instruction]
            if defined >= 0:
                if uses[instruction] == (1 << defined):
                    copy_count += 1
                    representatives[instruction_version[instruction]] = read_version[instruction * 4 + defined]
for iteration in range(32):
    for reference in range(512):
        representatives[reference] = representatives[representatives[reference]]
changed = 1
while changed == 1:
    changed = 0
    for address in range(1024):
        connections[address] = 0
    for block in range(block_count):
        for variable in range(variable_count):
            address = block * 4 + variable
            version = phi_version[address]
            if placement[address] == 1 and representatives[version] == version:
                connections[address * 32 + address] = 1
                for predecessor in range(block_count):
                    if reachable[predecessor] == 1:
                        for slot in range(successor_count[predecessor]):
                            if successors[predecessor * 2 + slot] == block:
                                value = end_version[predecessor * 4 + variable]
                                value = representatives[value]
                                for other in range(block_count):
                                    other_address = other * 4 + variable
                                    if placement[other_address] == 1 and phi_version[other_address] == value and representatives[value] == value:
                                        connections[address * 32 + other_address] = 1
    for pivot in range(32):
        for left in range(32):
            if connections[left * 32 + pivot] == 1:
                for right in range(32):
                    if connections[pivot * 32 + right] == 1:
                        connections[left * 32 + right] = 1
    for block in range(block_count):
        for variable in range(variable_count):
            address = block * 4 + variable
            version = phi_version[address]
            if placement[address] == 1 and representatives[version] == version:
                external = -1
                multiple = 0
                for member in range(block_count):
                    member_address = member * 4 + variable
                    if connections[address * 32 + member_address] == 1 and connections[member_address * 32 + address] == 1:
                        for predecessor in range(block_count):
                            if reachable[predecessor] == 1:
                                for slot in range(successor_count[predecessor]):
                                    if successors[predecessor * 2 + slot] == member:
                                        value = representatives[end_version[predecessor * 4 + variable]]
                                        inside = 0
                                        for other in range(block_count):
                                            other_address = other * 4 + variable
                                            if placement[other_address] == 1 and phi_version[other_address] == value and connections[address * 32 + other_address] == 1 and connections[other_address * 32 + address] == 1:
                                                inside = 1
                                        if inside == 0:
                                            if external == -1:
                                                external = value
                                            elif external != value:
                                                multiple = 1
                if external >= 0 and multiple == 0:
                    for member in range(block_count):
                        member_address = member * 4 + variable
                        if connections[address * 32 + member_address] == 1 and connections[member_address * 32 + address] == 1:
                            representatives[phi_version[member_address]] = external
                    changed = 1
    for iteration in range(32):
        for reference in range(512):
            representatives[reference] = representatives[representatives[reference]]
phi_count = 0
survivor_count = 0
for address in range(32):
    if placement[address] == 1:
        phi_count += 1
        if representatives[phi_version[address]] == phi_version[address]:
            survivor_count += 1
emit_number(777)
emit_number(phi_count)
for block in range(block_count):
    for variable in range(variable_count):
        address = block * 4 + variable
        if placement[address] == 1:
            emit_number(block)
            emit_number(variable)
            emit_number(phi_version[address])
            emit_number(representatives[phi_version[address]])
emit_number(copy_count)
for block in range(block_count):
    if reachable[block] == 1:
        for index in range(instruction_count[block]):
            instruction = block * 3 + index
            defined = definitions[instruction]
            if defined >= 0:
                if uses[instruction] == (1 << defined):
                    emit_number(block)
                    emit_number(index)
                    emit_number(instruction_version[instruction])
                    emit_number(representatives[instruction_version[instruction]])
emit_number(survivor_count)
for block in range(block_count):
    for variable in range(variable_count):
        address = block * 4 + variable
        version = phi_version[address]
        if placement[address] == 1 and representatives[version] == version:
            predecessor_count = 0
            for predecessor in range(block_count):
                if reachable[predecessor] == 1:
                    for slot in range(successor_count[predecessor]):
                        if successors[predecessor * 2 + slot] == block:
                            predecessor_count += 1
            emit_number(block)
            emit_number(variable)
            emit_number(version)
            emit_number(predecessor_count)
            for predecessor in range(block_count):
                if reachable[predecessor] == 1:
                    for slot in range(successor_count[predecessor]):
                        if successors[predecessor * 2 + slot] == block:
                            emit_number(predecessor)
                            emit_number(slot)
                            emit_number(representatives[end_version[predecessor * 4 + variable]])
ledger_count = 0
for block in range(block_count):
    if reachable[block] == 1:
        ledger_count += instruction_count[block]
emit_number(ledger_count)
for block in range(block_count):
    if reachable[block] == 1:
        for index in range(instruction_count[block]):
            instruction = block * 3 + index
            read_count = 0
            for variable in range(variable_count):
                if (uses[instruction] & (1 << variable)) != 0:
                    read_count += 1
            emit_number(block)
            emit_number(index)
            emit_number(instruction_version[instruction])
            emit_number(read_count)
            for variable in range(variable_count):
                if (uses[instruction] & (1 << variable)) != 0:
                    emit_number(variable)
                    emit_number(representatives[read_version[instruction * 4 + variable]])
emit_number(888)
for variable in range(variable_count):
    emit_number(counters[variable])
'''


def program(patched):
    base = textwrap.dedent(LEGACY).strip() + "\n"
    if patched:
        base = base.replace("if mode != 0:\n    emit_number(-7)\n    return\n", "")
        base += textwrap.dedent(EXTENSION).strip() + "\n"
    return base


CONTRACT = """# Copy-aware pruned SSA and cyclic trivial-phi elimination

Extend the supplied CFG analysis module with mode1. Mode0 and its entire output
remain exactly as defined by the public source/API. Only the designated module is
editable. Whole rewrites are allowed. No execution of the represented program occurs.

Mode1 first emits the SAME legacy analysis as mode0, then the SSA witness below.
Only blocks reachable from entry0 participate; ignore edges from unreachable blocks.
An edge is identified by (source block, successor slot), including parallel edges.
Each variable has a distinct implicit parameter definition at function entry.

1. Compute pruned phi placement: start each variable's definition worklist with
entry0 and every reachable block containing its definition. Insert a phi for it
at each iterated dominance-frontier block where it is live-in. Inserted phis are
themselves definitions and propagate placement to convergence. All placement is
computed before trivial-phi elimination; do not use post-elimination liveness.
2. Rename by depth-first preorder of the immediate-dominator tree, entry first,
children ascending block ID. Each variable's counter starts0; parameter version
is variable*128. On block entry, define its phis in ascending variable order; then
visit its instructions in source order. Each instruction reads BEFORE its optional
definition. For every phi or instruction definition increment only that variable's
counter; version=variable*128+counter. Restore current versions when leaving a
dominator subtree. Instruction uses are ordered by ascending variable ID.
3. Each phi has one incoming operand per reachable predecessor EDGE, in source
block then slot order. That operand is its variable's current version at the end
of that predecessor. Loops and irreducible CFGs are valid.
4. Fold identity COPY definitions: an instruction with defined>=0 and used_mask
exactly (1<<defined) is an identity assignment, and its new version aliases its
read version. All other definitions produce opaque distinct values, even when
their inputs coincide. Keep COPY version IDs/counters and resolve alias chains.
Then eliminate trivial phi SCCs to a fixed point. In the graph of still-active phis,
phi-to-phi operand references are directed edges. Use MAXIMAL strongly connected
components of the current active-phi graph, not arbitrary subsets. A component
whose operands outside the component resolve to exactly ONE version is replaced
by that version, for every member. Apply transitively and repeat. A singleton
without a self edge is also an SCC. Zero outside versions or two distinct outside
versions are not trivial. Keep original version IDs
and counters: do NOT renumber remaining definitions. Resolve every surviving-phi
operand and every instruction READ through all eliminations and identity copies.
Instruction definition records retain original IDs, including COPY aliases.
Elimination order must not change the quotient.
This pass is the specified maximal-SCC normalization; do not additionally collapse
proper subsets/individual phis inside a nontrivial SCC. More aggressive valid SSA
optimizations would change the requested canonical intermediate witness.

Append these integer tokens after the legacy analysis:
777 total_inserted_phis; then for every inserted phi sorted(block,variable):
block variable original_version final_representative.
Then identity_copy_count; for each identity COPY sorted(block,local_index):
block local_index original_version final_representative.
Then surviving_phi_count; for each survivor sorted(block,variable):
block variable version incoming_edge_count (predecessor slot resolved_version)*.
Then reachable_instruction_count; for each instruction sorted(block,local_index):
block local_index definition_version_or_-1 use_count (variable resolved_version)*.
Then888 followed by each variable's final counter in variable order.
All counts are concrete stream counts; output the entire witness, not a hash.

Input bounds: mode0or1;1..8 blocks;1..4 variables. Each block has0..2 successor
slots and0..3 instructions. A successor is a block ID1..n-1 (entry has no incoming
edges); duplicates, self edges on nonentry blocks, unreachable blocks and multiple
exits are valid. Each instruction is (defined,used_mask), defined=-1or a variableID,
used_mask=0..(1<<variable_count)-1. Reads occur before definition even when both name
the same variable. No other integers or malformed encodings occur. Each input line
is an independent CFG. Existing source defines all mode0 analysis conventions.
"""

API = """# Public CFG analysis API

solve(line) receives mode block_count variable_count, then each block in ID order:
successor_count successorIDs... instruction_count (defined_variable used_mask)*.
The fixed runner calls solve once per line. Mode0 emits block_count reachable_mask,
then one block record in ascending ID order: block immediate_dominator
dominator_mask frontier_mask live_in_mask live_out_mask. Entry's idom=-1;
unreachable blocks have idom=-2 and all four masks0. Dominance-frontier includes
self for loops when appropriate. A used variable is read before the same
instruction's definition. Existing mode!=0 returns-7. The feature request replaces
mode1's unsupported response, preserving mode0. Every variable has an initial
parameter value; no undefined variable error is introduced. An instruction whose
defined>=0 and used_mask==(1<<defined) represents an identity COPY; other definitions
are opaque. The legacy graph analyses do not depend on this value distinction.
"""


def inputs():
    rng = random.Random(SEED)
    diamond = [([1, 2], []), ([3], [(0, 0)]), ([3], [(0, 0)]), ([], [(-1, 1)])]
    loop = [([1], []), ([1, 2], [(0, 1)]), ([], [])]
    irreducible = [([1, 2], []), ([2, 3], [(0, 1)]), ([1, 3], [(1, 1)]), ([], [(-1, 3)])]
    public = [encode(1, 1, diamond), encode(1, 1, loop), encode(1, 2, irreducible)]
    features = [
        encode(1, 1, [( [], [])]),
        encode(1, 1, [([1, 2], []), ([3], []), ([3], []), ([], [(-1, 1)])]),
        encode(1, 2, [([1, 2], []), ([3, 3], [(0, 2)]), ([3], [(1, 1)]), ([], [(-1, 3)])]),
        encode(1, 1, [([1], []), ([2], []), ([1, 3], [(-1, 1)]), ([], [])]),
        encode(1, 2, [([1], [(0, 0)]), ([], [(-1, 1)]), ([1, 2], [(0, 2)])]),
    ]
    regressions = [encode(0, 1, diamond), encode(0, 1, loop), encode(0, 2, irreducible)]
    for mode, population, wanted in ((0, regressions, 40), (1, features, 100)):
        while len(population) < wanted:
            # Includes maximal and irreducible cases, mostly medium CFGs to keep
            # aggregate sandbox output finite rather than truncate evaluation.
            count = rng.randint(5, 8 if len(population) % 5 == 0 else 7) if mode else rng.randint(2, 8)
            variables = rng.randint(2, 4 if len(population) % 5 == 0 else 3) if mode else rng.randint(1, 4)
            blocks = []
            for block in range(count):
                successors = [rng.randrange(1, count) for _ in range(rng.randrange(3))]
                if mode and block < count - 1:
                    successors = [block + 1] + ([rng.randrange(1, count)] if rng.random() < .8 else [])
                instructions = [(rng.randrange(-1, variables), rng.randrange(1 << variables))
                                for _ in range(rng.randint(1, 3) if mode else rng.randrange(4))]
                if mode and len(population) < 40:
                    # An identity-only variable exercises cyclic phi quotienting;
                    # other variables retain opaque definitions and real joins.
                    instructions = [(defined, 1 if defined == 0 else used)
                                    for defined, used in instructions]
                blocks.append((successors, instructions))
            line = encode(mode, variables, blocks)
            if mode:
                answer = list(map(int, oracle(line).split()))
                cursor = 3 + 6 * count
                phi_count = answer[cursor]
                cursor += 1 + 4 * phi_count
                copies = answer[cursor]
                survivors = answer[cursor + 1 + 4 * copies]
                if phi_count < 2 or copies < 1 or survivors < 1:
                    continue
                if len(population) < 40 and phi_count == survivors:
                    continue
            if line not in public and line not in population:
                population.append(line)
    return public, regressions, features


def authored_files():
    public, regression, feature = inputs()
    cases = [{"id": f"{kind}-{index:03}", "kind": kind,
              "requirement": "legacy-analysis" if kind == "regression" else "pruned-ssa-rename-and-cyclic-phi-quotient",
              "stdin": line, "stdout": oracle(line)}
             for kind, lines in (("regression", regression), ("feature", feature))
             for index, line in enumerate(lines)]
    examples = [{"id": f"public-{index}", "kind": "feature", "requirement": "visible-ssa-witness",
                 "stdin": line, "stdout": oracle(line)} for index, line in enumerate(public)]
    mutations = [
        {"id": "unpruned-placement", "old": "and live_in[target] & 1 << variable != 0", "new": "and variable >= 0"},
        {"id": "read-after-definition", "old": "read_version[instruction * 4 + variable] = end_version[block * 4 + variable]", "new": "read_version[instruction * 4 + variable] = variable * 128"},
        {"id": "omit-phi-cleanup", "old": "if external >= 0 and multiple == 0:", "new": "if external < -1 and multiple == 0:"},
        {"id": "omit-copy-folding", "old": "representatives[instruction_version[instruction]] = read_version[instruction * 4 + defined]", "new": "representatives[instruction_version[instruction]] = instruction_version[instruction]"},
        {"id": "lose-edge-slot-identity", "old": "emit(slot)", "new": "emit(0)"},
    ]
    provenance = {
        "origin": "New user-authorized algorithmic-depth tier; synthetic authored CFG compiler maintenance tasks.",
        "seed": SEED,
        "authoring": "author_ssa.py + copied self-contained native.py; generated code runs only in Docker.",
        "legacy": "Visible fixed-point dominator/frontier/liveness implementation and API.md.",
        "extension": "Pruned SSA, dominance-preorder renaming, complete edge operands, identity-copy folding and SCC phi quotient.",
        "oracle_independence": "Dominator path avoidance vs native bitset meet; liveness witness-path search vs backward equations; recursive immutable renaming vs flat iterative tree walk; per-node DFS reachability/set maximal SCCs vs flat adjacency transitive closure.",
        "input_bound": "<=3+8*(1+2+1+6)=83 tokens of small integers; C cap32768tokens/131072bytes.",
        "storage_bound": "8blocks*4vars=32phis;<=24instructiondefs;counter<=32;version<=416<512;phi adjacency32^2;all arrays flat and bounded.",
        "output_bound": "Legacy<=50tokens;insertedphis<=32*4+2;copyaliases<=97tokens;incomingedges<=16*4*3+32*4;instructions<=24*(4+8);counters<=5;total<1000tokens/input,<6000bytes. Whole retained stream measured before freeze.",
        "hand_witnesses": {"diamond": "Two branch definitions ofv0 require phi version3, incoming versions1and2; join read resolves3.", "parameter_loop": "Loop identity-copy version2 aliases phi1; phi1 receives itself and parameter0, so both collapse to0 while original versions/counter2 remain recorded.", "read_before_def": "A self-reading instruction consumes inherited/current old version, then defines a fresh one."},
        "limits": "Finite generated population, common source emission/authorship; not production-derived or an intrinsic language ranking.",
    }
    files = {ROOT/FAMILY/"task.json": json.dumps({"id": FAMILY, "title": "Pruned SSA with cyclic trivial-phi elimination", "cases": cases, "examples": examples}, indent=2)+"\n",
             ROOT/FAMILY/"contract.md": CONTRACT+"\nVisible examples:\n"+"".join(f'- `{case["stdin"]}` => `{case["stdout"]}`\n' for case in examples),
             ROOT/FAMILY/"mutations.json": json.dumps(mutations, indent=2)+"\n",
             ROOT/FAMILY/"provenance.json": json.dumps(provenance, indent=2)+"\n"}
    for language in MANIFESTS:
        manifest, runner = MANIFESTS[language], RUNNERS[language]
        for naming in ("descriptive", "short"):
            directory = ROOT/FAMILY/"variants"/language/naming
            files[directory/"variant.json"] = json.dumps({**manifest, "task": FAMILY, "naming": naming}, indent=2)+"\n"
            files[directory/"starter"/runner["name"]] = runner["source"]
            files[directory/"starter/API.md"] = API
            for role, patched in (("starter", False), ("reference", True)):
                body = program(patched)
                source = NativeEmitter(body, language).emit()
                files[directory/role/manifest["source"]] = shorten(source, body) if naming == "short" else source
    return files


def main():
    files = authored_files()
    if "--check" in sys.argv:
        changed = [str(path) for path, data in files.items() if not path.exists() or path.read_text() != data]
        if changed:
            raise SystemExit("SSA fixture drift: " + ", ".join(changed))
        print(f"Verified {len(files)} SSA fixture artifacts.")
    else:
        for path, data in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(data)
        print(f"Wrote {len(files)} SSA fixture artifacts.")


if __name__ == "__main__":
    main()
