"""Retained synthetic maintenance fixture: independent rational/unit oracle and native authoring.

The legacy core is authored before model observations, not production-derived.
Native rendering is an offline syntax transform only. Generated specimens run only
in Docker; no gold, oracle, mutation or hidden input is supplied to the implementer.
"""
from __future__ import annotations

import runpy
import json
import random
import sys
import textwrap
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAMILY = "partial-refunds"
SEED = 20261103

# Retained fixed transport templates; no other catalog is needed for regeneration.
RUNNERS = {'python': 'import sys\nfrom solution import solve\nfor line in sys.stdin:\n    print(solve(line.strip()))\n', 'javascript': 'import {readFileSync} from "node:fs";\nimport {solve} from "./solution.mjs";\nfor (const line of readFileSync(0, "utf8").trim().split("\\n")) console.log(solve(line));\n', 'rust': 'mod solution;\nuse std::io::{self, BufRead};\nfn main() { for line in io::stdin().lock().lines() { println!("{}", solution::solve(&line.unwrap())); } }\n', 'c': '#define _POSIX_C_SOURCE 200809L\n#include <stdio.h>\n#include "solution.h"\nint main(void) { char *line = NULL; size_t capacity = 0; while (getline(&line, &capacity, stdin) >= 0) { line[strcspn(line, "\\n")] = 0; printf("%s\\n", solve(line)); } free(line); return 0; }\n'}
MANIFESTS = {'python': {'task': 'ledger', 'language': 'python', 'naming': 'descriptive', 'source': 'solution.py', 'build': '', 'run': 'python3 runner.py'}, 'javascript': {'task': 'ledger', 'language': 'javascript', 'naming': 'descriptive', 'source': 'solution.mjs', 'build': '', 'run': 'node runner.mjs'}, 'rust': {'task': 'ledger', 'language': 'rust', 'naming': 'descriptive', 'source': 'solution.rs', 'build': 'rustc --edition=2021 runner.rs -o program', 'run': './program'}, 'c': {'task': 'ledger', 'language': 'c', 'naming': 'descriptive', 'source': 'solution.h', 'build': 'gcc -std=c11 -O0 runner.c -o program', 'run': './program'}}

# Legacy supports full-order refunds. Remaining balances are already real state:
# they appear in receipts, full refunds and payment reconciliation.
LEGACY = '''
answers = []
item_count = tokens[0]
command_count = tokens[1]
coupon = tokens[2]
shipping_price = tokens[3]
free_shipping_threshold = tokens[4]
shipping_tax_rate = tokens[5]
service_rate = tokens[6]
minimum_service_fee = tokens[7]
wallet = tokens[8]
quantities = [0] * 6
prices = [0] * 6
discounts = [0] * 6
tax_rates = [0] * 6
line_gross = [0] * 6
line_discount = [0] * 6
line_base = [0] * 6
coupon_share = [0] * 6
coupon_remainder = [0] * 6
coupon_extra = [0] * 6
quoted_net = [0] * 6
quoted_tax = [0] * 6
purchased_units = [0] * 6
remaining_units = [0] * 6
remaining_net = [0] * 6
remaining_tax = [0] * 6
seen_commands = [0] * 128
cached_receipts = [0] * 8192
receipt = [0] * 64
state = 0
charged_credit = 0
charged_card = 0
refunded_credit = 0
refunded_card = 0
original_total = 0
remaining_shipping = 0
remaining_shipping_tax = 0
remaining_service = 0
remaining_total = 0
receipt_width = 10 + item_count * 7
cursor = 9
for item in range(item_count):
    quantities[item] = tokens[cursor]
    prices[item] = tokens[cursor + 1]
    discounts[item] = tokens[cursor + 2]
    tax_rates[item] = tokens[cursor + 3]
    cursor += 4
answers.append(command_count)
for command_index in range(command_count):
    kind = tokens[cursor]
    command_id = tokens[cursor + 1]
    item = tokens[cursor + 2]
    amount = tokens[cursor + 3]
    cursor += 4
    if seen_commands[command_id] != 0:
        for column in range(receipt_width):
            answers.append(cached_receipts[command_id * 64 + column])
        continue
    seen_commands[command_id] = 1
    accepted = 0
    if state == 0:
        if kind == 0 and amount <= 6:
            quantities[item] = amount
            accepted = 1
        elif kind == 1 and amount <= 20000:
            prices[item] = amount
            accepted = 1
        elif kind == 2 and amount <= 10000:
            discounts[item] = amount
            accepted = 1
        elif kind == 3 and amount <= 2500:
            tax_rates[item] = amount
            accepted = 1
        elif kind == 4 and amount <= 10000:
            coupon = amount
            accepted = 1
    # Draft pricing is recomputed after edits. State guards freeze committed prices.
    total_base = 0
    for line_index in range(item_count):
        line_gross[line_index] = quantities[line_index] * prices[line_index]
        discount_product = line_gross[line_index] * discounts[line_index]
        line_discount[line_index] = (discount_product + 5000) // 10000
        line_base[line_index] = line_gross[line_index] - line_discount[line_index]
        total_base += line_base[line_index]
    coupon_used = min(coupon, total_base)
    assigned_coupon = 0
    for line_index in range(item_count):
        coupon_share[line_index] = 0
        coupon_remainder[line_index] = 0
        coupon_extra[line_index] = 0
        if total_base > 0:
            allocation_product = coupon_used * line_base[line_index]
            coupon_share[line_index] = allocation_product // total_base
            coupon_remainder[line_index] = allocation_product % total_base
            assigned_coupon += coupon_share[line_index]
    leftover_coupon = coupon_used - assigned_coupon
    for extra_index in range(leftover_coupon):
        selected = -1
        for line_index in range(item_count):
            if coupon_extra[line_index] == 0 and line_base[line_index] > 0:
                if selected < 0:
                    selected = line_index
                elif coupon_remainder[line_index] > coupon_remainder[selected]:
                    selected = line_index
        if selected >= 0:
            coupon_share[selected] += 1
            coupon_extra[selected] = 1
    quoted_subtotal = 0
    quoted_tax_total = 0
    for line_index in range(item_count):
        quoted_net[line_index] = line_base[line_index] - coupon_share[line_index]
        tax_product = quoted_net[line_index] * tax_rates[line_index]
        tax_whole = tax_product // 10000
        tax_fraction = tax_product % 10000
        quoted_tax[line_index] = tax_whole
        if tax_fraction > 5000:
            quoted_tax[line_index] += 1
        elif tax_fraction == 5000 and tax_whole % 2 == 1:
            quoted_tax[line_index] += 1
        quoted_subtotal += quoted_net[line_index]
        quoted_tax_total += quoted_tax[line_index]
    quoted_shipping = 0
    if quoted_subtotal > 0 and quoted_subtotal < free_shipping_threshold:
        quoted_shipping = shipping_price
    quoted_shipping_tax = (quoted_shipping * shipping_tax_rate + 5000) // 10000
    service_basis = quoted_subtotal + quoted_tax_total + quoted_shipping + quoted_shipping_tax
    quoted_service = 0
    if quoted_subtotal > 0:
        quoted_service = max(minimum_service_fee, (service_basis * service_rate + 5000) // 10000)
    quote_total = service_basis + quoted_service
    if kind == 5 or kind == 9:
        accepted = 1
    elif kind == 6 and state == 0:
        state = 1
        accepted = 1
        original_total = quote_total
        charged_credit = min(wallet, original_total)
        charged_card = original_total - charged_credit
        wallet -= charged_credit
        remaining_total = original_total
        remaining_shipping = quoted_shipping
        remaining_shipping_tax = quoted_shipping_tax
        remaining_service = quoted_service
        for line_index in range(item_count):
            purchased_units[line_index] = quantities[line_index]
            remaining_units[line_index] = quantities[line_index]
            remaining_net[line_index] = quoted_net[line_index]
            remaining_tax[line_index] = quoted_tax[line_index]
    elif kind == 7 and state == 0:
        state = 2
        accepted = 1
    elif kind == 8 and state == 1:
        # Full refund restores the original tenders and every remaining charged cent.
        refund_credit = charged_credit - refunded_credit
        refund_card = charged_card - refunded_card
        wallet += refund_credit
        refunded_credit += refund_credit
        refunded_card += refund_card
        remaining_total = 0
        remaining_shipping = 0
        remaining_shipping_tax = 0
        remaining_service = 0
        for line_index in range(item_count):
            remaining_units[line_index] = 0
            remaining_net[line_index] = 0
            remaining_tax[line_index] = 0
        state = 3
        accepted = 1
__PARTIAL__
    # Fixed receipt layout is an existing caller contract, including ignored operations.
    receipt[0] = accepted
    receipt[1] = state
    receipt[2] = quote_total
    receipt[3] = wallet
    receipt[4] = charged_credit
    receipt[5] = charged_card
    receipt[6] = refunded_credit
    receipt[7] = refunded_card
    receipt[8] = remaining_total
    receipt[9] = original_total
    for line_index in range(item_count):
        column = 10 + line_index * 7
        receipt[column] = quantities[line_index]
        receipt[column + 1] = quoted_net[line_index]
        receipt[column + 2] = quoted_tax[line_index]
        receipt[column + 3] = purchased_units[line_index]
        receipt[column + 4] = remaining_units[line_index]
        receipt[column + 5] = remaining_net[line_index]
        receipt[column + 6] = remaining_tax[line_index]
    for column in range(receipt_width):
        cached_receipts[command_id * 64 + column] = receipt[column]
        answers.append(receipt[column])
'''

PARTIAL = '''    elif kind == 10 and state == 1 and amount > 0 and amount <= remaining_units[item]:
        old_item_units = remaining_units[item]
        all_remaining_units = 0
        for line_index in range(item_count):
            all_remaining_units += remaining_units[line_index]
        refund_net = remaining_net[item] * amount // old_item_units
        refund_tax = remaining_tax[item] * amount // old_item_units
        refund_service = remaining_service * amount // all_remaining_units
        remaining_units[item] -= amount
        remaining_net[item] -= refund_net
        remaining_tax[item] -= refund_tax
        remaining_service -= refund_service
        refund_amount = refund_net + refund_tax + refund_service
        if all_remaining_units == amount:
            refund_amount += remaining_shipping + remaining_shipping_tax
            remaining_shipping = 0
            remaining_shipping_tax = 0
            state = 3
        refund_credit = min(refund_amount, charged_credit - refunded_credit)
        refund_card = refund_amount - refund_credit
        wallet += refund_credit
        refunded_credit += refund_credit
        refunded_card += refund_card
        remaining_total -= refund_amount
        accepted = 1
'''

SOURCE_GUIDE = '''Legacy invoice service, amounts in integer cents. Input starts item_count,
command_count, fixed_coupon, shipping_price, free_shipping_threshold,
shipping_tax_basis_points, service_basis_points, minimum_service_fee, wallet_credit;
then each item's quantity, unit_price, discount_basis_points, tax_basis_points;
then four-field commands kind, command_id, item, amount. Kind 0 quantity, 1 price,
2 discount, 3 tax, 4 fixed_coupon edit a draft; 5 quote, 6 commit, 7 void draft,
8 full refund of a committed order, 9 inspect. Unsupported kinds are ignored.
All command IDs are consumed, even ignored commands; a duplicate returns its
first complete cached receipt, without mutation. Commit freezes original prices
and tenders. Tax rounds half-even; line discounts and shipping tax round half-up.
Coupon Hamilton allocation breaks remainder ties by lower item index. Shipping
is waived at the subtotal threshold; empty/zero-net orders incur no service fee.
Output is command_count followed by fixed receipts: accepted,state,quote_total,
wallet,charged_credit,charged_card,refunded_credit,refunded_card,remaining_total,
original_total, then quantity,quoted_net,quoted_tax,purchased_units,remaining_units,
remaining_net,remaining_tax for each item. States 0 draft, 1 committed, 2 void, 3 fully
refunded. Existing runner and receipt format are fixed caller interfaces.
'''

CONTRACT = '''# Add partial item refunds to the invoice service

Implement command kind10 (command_id, item, amount): refund `amount` units of that
item, but only for a committed order and 1 <= amount <= its current remaining units.
Otherwise ignore the command, consuming its ID exactly like existing commands.
Preserve ALL existing visible legacy behavior and fixed receipt/caller interfaces;
the supplied service source defines old pricing, rounding, coupon allocation,
shipping, service fees, quotes, tenders, edits, void/full-refund and idempotency.

Use original committed charges, never reprice the remaining basket. Let r be the
item's current remaining units before this refund. Refund floor(remaining_net *
amount / r) and separately floor(remaining_tax * amount / r); deduct those exact
amounts and the units. Divide using CURRENT remaining amounts/units each time,
not original quantities or a separately rounded per-unit price. This conserves
all residual pennies when the last units are returned, including coupon/tax rounding.

Let U be total remaining units across every item BEFORE this refund. Refund
floor(remaining_service_fee * amount / U), and deduct it. Zero-priced units count.
Refund remaining shipping AND its tax only when this removes the final units of
the entire order; then set state3. A partial refund otherwise leaves state1.
Refund original remaining wallet-paid credit first, then card; update wallet,
cumulative refunded tenders and remaining_total consistently. Never refund more
than charged. Existing full refund after partial refunds returns only residual
charges; later commit/void/edit/refund operations follow the existing state guards.
Duplicate command IDs replay the ORIGINAL cached receipt, including duplicates
whose different payload requests more units. Public examples are not exhaustive.

Input bounds: 1..6 items, 0..64 commands, initial quantities 0..6, unit prices 0..20000,
discount 0..10000 bps, tax 0..2500 bps, coupon 0..10000, shipping 0..999, threshold 0..100000,
shipping tax 0..10000 bps, service 0..1500 bps, minimum fee 0..999, wallet 0..10000000.
Command kinds are 0..10, IDs 0..127, items 0..item_count-1, and amount 0..100000,
including fields unused by that command. Every raw input integer is in 0..10000000
and additionally obeys its narrower field bound above. Draft edit amounts outside
the accepted field range are ignored exactly as visible in the legacy source.
Each input is complete, independent and resets state. Do not change transport.
'''


def encoded(values):
    return ' '.join(map(str, values))


def unpack(line):
    values = list(map(int, line.split()))
    count, commands, *settings = values[:9]
    items = [values[9+4*i:13+4*i] for i in range(count)]
    offset = 9+4*count
    operations = [values[offset+4*i:offset+4*i+4] for i in range(commands)]
    return items, settings, operations


def half_up(value):
    return (value.numerator * 2 + value.denominator) // (2 * value.denominator)


def portions(amount, count):
    # Explicit unit expansion from rational cumulative boundaries, not native state updates.
    boundaries = [int(Fraction(amount * index, count)) for index in range(count+1)] if count else [0]
    return [right-left for left,right in zip(boundaries,boundaries[1:])]


def oracle(line):
    items, settings, operations = unpack(line)
    coupon, shipping, threshold, ship_tax_rate, service_rate, minimum, wallet = settings
    state = 0
    paid = [0,0]
    returned = [0,0]
    original = 0
    unit_net = [[] for _ in items]
    unit_tax = [[] for _ in items]
    purchased = [0 for _ in items]
    fee_units = []
    shipping_balance = 0
    cache = {}
    receipts = []
    for kind, identity, item, amount in operations:
        if identity in cache:
            receipts.extend(cache[identity])
            continue
        accepted = 0
        if state == 0 and kind in (0,1,2,3) and amount <= (6,20000,10000,2500)[kind]:
            items[item][kind] = amount
            accepted = 1
        if state == 0 and kind == 4 and amount <= 10000:
            coupon = amount
            accepted = 1
        bases = [quantity*price-half_up(Fraction(quantity*price*discount,10000)) for quantity,price,discount,tax in items]
        shares = [Fraction(min(coupon,sum(bases))*base,sum(bases)) if sum(bases) else Fraction(0) for base in bases]
        allocations = [int(share) for share in shares]
        for index in sorted(range(len(items)),key=lambda i:(-(shares[i]-int(shares[i])),i))[:min(coupon,sum(bases))-sum(allocations)]:
            allocations[index] += 1
        nets = [base-discount for base,discount in zip(bases,allocations)]
        taxes = [round(Fraction(net*item_data[3],10000)) for net,item_data in zip(nets,items)]
        postage = shipping if 0 < sum(nets) < threshold else 0
        postage_tax = half_up(Fraction(postage*ship_tax_rate,10000))
        before_service = sum(nets)+sum(taxes)+postage+postage_tax
        fee = max(minimum,half_up(Fraction(before_service*service_rate,10000))) if sum(nets) else 0
        quote = before_service+fee
        if kind in (5,9):
            accepted = 1
        elif kind == 6 and state == 0:
            state,accepted,original = 1,1,quote
            paid = [min(wallet,quote),quote-min(wallet,quote)]
            wallet -= paid[0]
            purchased = [item_data[0] for item_data in items]
            unit_net = [portions(net,count) for net,count in zip(nets,purchased)]
            unit_tax = [portions(tax,count) for tax,count in zip(taxes,purchased)]
            fee_units = portions(fee,sum(purchased))
            shipping_balance = postage+postage_tax
        elif kind == 7 and state == 0:
            state,accepted = 2,1
        elif kind == 8 and state == 1:
            wallet += paid[0]-returned[0]
            returned = paid.copy()
            unit_net = [[] for _ in items]
            unit_tax = [[] for _ in items]
            fee_units = []
            shipping_balance = 0
            state,accepted = 3,1
        elif kind == 10 and state == 1 and 0 < amount <= len(unit_net[item]):
            # Re-expand the residual charged units before each operation. Taking the
            # first k explicit unit shares exactly determines that operation's refund.
            net_parts = portions(sum(unit_net[item]),len(unit_net[item]))
            tax_parts = portions(sum(unit_tax[item]),len(unit_tax[item]))
            fee_parts = portions(sum(fee_units),sum(map(len,unit_net)))
            money = sum(net_parts[:amount])+sum(tax_parts[:amount])+sum(fee_parts[:amount])
            unit_net[item],unit_tax[item] = net_parts[amount:],tax_parts[amount:]
            fee_units = fee_parts[amount:]
            if not any(unit_net):
                money += shipping_balance
                shipping_balance = 0
                state = 3
            credit = min(money,paid[0]-returned[0])
            wallet += credit
            returned[0] += credit
            returned[1] += money-credit
            accepted = 1
        residual = sum(map(sum,unit_net))+sum(map(sum,unit_tax))+sum(fee_units)+shipping_balance
        receipt = [accepted,state,quote,wallet,*paid,*returned,residual,original]
        for index,item_data in enumerate(items):
            receipt.extend([item_data[0],nets[index],taxes[index],purchased[index],len(unit_net[index]),sum(unit_net[index]),sum(unit_tax[index])])
        cache[identity] = tuple(receipt)
        receipts.extend(receipt)
    return encoded([len(operations),*receipts])


def scenario(items,operations,settings=(11,5,1000,5000,150,7,100)):
    return encoded([len(items),len(operations),*settings,*[value for item in items for value in item],*[value for operation in operations for value in operation]])


PUBLIC = [
    scenario([[3,101,1000,1000]],[(6,0,0,0),(10,1,0,1),(8,2,0,0)]),
    scenario([[3,101,1000,1000]],[(6,3,0,0),(10,4,0,1),(10,5,0,1),(10,6,0,1),(6,7,0,0)]),
    scenario([[2,71,1250,500],[1,0,0,2500]],[(7,8,0,0),(6,9,0,0),(10,10,0,1),(5,8,1,99)]),
]


def cases():
    rng = random.Random(SEED)
    seen = set(PUBLIC)
    result = []
    targeted = {
        'regression': [
            scenario([[1,1,0,5000]]*3,[(5,100,0,0),(6,101,0,0),(8,102,0,0)],(1,0,0,0,0,0,0)),
            scenario([[0,20000,3333,2500]]*6,[(6,103,0,0),(8,104,0,0)]),
            scenario([[2,19,1250,1000]],[(7,105,0,0),(1,106,0,9),(6,107,0,0),(9,105,0,0)]),
            scenario([[1,15,0,1000],[1,25,0,1000]],[(5,108,0,0),(6,109,0,0)],(0,0,0,0,0,0,0)),
            scenario([[6,20000,1250,2500]]*6,[(6,0,0,0)]+[(9,index,0,0) for index in range(1,64)],(9999,999,100000,10000,1500,999,50000)),
        ],
        'feature': [
            scenario([[3,101,1000,1000]],[(6,110,0,0),(10,111,0,1),(10,112,0,1),(10,113,0,1)],(9,3,1000,5000,150,7,99)),
            scenario([[3,103,1000,1250],[2,0,0,2500]],[(6,114,0,0),(10,115,0,3),(10,116,1,1),(10,117,1,1)]),
            scenario([[2,99,10000,2500],[1,43,0,500]],[(6,118,0,0),(10,119,0,1),(8,120,0,0)],(0,9,1000,5000,0,7,12)),
            scenario([[3,37,3333,2500]],[(10,121,0,1),(6,122,0,0),(10,121,0,2),(10,123,0,1),(7,124,0,0),(6,125,0,0),(8,126,0,0)]),
            scenario([[3,11,0,2500]],[(6,91,0,0),(10,92,0,1),(10,93,0,1),(10,94,0,1)],(0,0,0,0,0,7,5)),
        ],
    }
    for kind in ('regression','feature'):
        for line in targeted[kind]:
            assert line not in seen
            seen.add(line)
            index = sum(row['kind']==kind for row in result)
            result.append({'id':f'{kind}-{index:03}','kind':kind,'requirement':FAMILY+'/hand-boundary-witness','stdin':line,'stdout':oracle(line)})
        while sum(row['kind']==kind for row in result) < 50:
            count = rng.randint(1,4)
            items = [[rng.randint(0,6),rng.randint(0,20000),rng.choice([0,1000,1250,3333,5000,9999,10000]),rng.choice([0,500,1000,1250,2500])] for _ in range(count)]
            items[0][0] = rng.randint(2,6)
            settings = (rng.randint(0,3000),rng.randint(0,999),rng.choice([0,1000,100000]),rng.choice([0,500,5000,10000]),rng.choice([0,150,499,1500]),rng.randint(0,99),rng.randint(0,10000))
            operations = []
            identity = 0
            for _ in range(rng.randint(0,3)):
                operation = rng.randint(0,5)
                item = rng.randrange(count)
                maximum = [6,20000,10000,2500,10000,0][operation]
                operations.append((operation,identity,item,rng.randint(0,maximum)))
                identity += 1
            if kind == 'regression' and rng.random() < 0.2:
                operations.append((7,identity,0,0))
                identity += 1
            # Restore a positive multiple-unit line after arbitrary draft edits.
            operations.extend([(0,identity,0,items[0][0]),(1,identity+1,0,max(1,items[0][1])),(6,identity+2,0,0)])
            identity += 3
            if kind == 'feature':
                operations.extend([(10,identity,0,1),(10,identity,0,items[0][0]),(6,identity+1,0,0),(7,identity+2,0,0),(1,identity+3,0,19999),(10,identity+4,0,1)])
                identity += 5
            for _ in range(rng.randint(0,2)):
                operation = rng.choice([5,6,7,8,9] + ([10]*5 if kind=='feature' else []))
                item = rng.randrange(count)
                command = rng.randrange(identity) if rng.random()<0.25 else identity
                operations.append((operation,command,item,rng.randint(0,7)))
                identity += 1
            operations.extend([(8,identity,0,0),(9,identity+1,0,0),(8,identity,0,999)])
            line = scenario(items,operations,settings)
            if line in seen:
                continue
            seen.add(line)
            index = sum(row['kind']==kind for row in result)
            result.append({'id':f'{kind}-{index:03}','kind':kind,'requirement':FAMILY+('/visible-legacy-pricing-payments-receipts' if kind=='regression' else '/partial-units-original-charges-rounding-residual-tenders'),'stdin':line,'stdout':oracle(line)})
    return result


def authored_files():
    native = runpy.run_path(str(ROOT / 'native.py'))
    baseline = textwrap.dedent(LEGACY.replace('__PARTIAL__','')).strip()+'\n'
    reference = textwrap.dedent(LEGACY.replace('__PARTIAL__',PARTIAL.rstrip())).strip()+'\n'
    baseline = '\n'.join(line.replace('answers.append(', 'emit_number(', 1) for line in baseline.splitlines() if line.strip() != 'answers = []')+'\n'
    reference = '\n'.join(line.replace('answers.append(', 'emit_number(', 1) for line in reference.splitlines() if line.strip() != 'answers = []')+'\n'
    rows = cases()
    examples = [{'id':f'public-{index+1}','kind':'feature','requirement':FAMILY+'/public-example','stdin':line,'stdout':oracle(line)} for index,line in enumerate(PUBLIC)]
    files = {ROOT/FAMILY/'task.json':json.dumps({'id':FAMILY,'title':'Partial item refunds in a legacy invoice service','cases':rows,'examples':examples},indent=2)+'\n',ROOT/FAMILY/'contract.md':CONTRACT+'\nPublic examples (complete input => complete output):\n'+'\n'.join(f"- `{case['stdin']}` => `{case['stdout']}`" for case in examples)+'\n'}
    for language,extension in {'python':'py','javascript':'mjs','rust':'rs','c':'h'}.items():
        manifest = MANIFESTS[language]
        runner_name = 'runner.'+('c' if language=='c' else extension)
        runner = RUNNERS[language]
        guide='\n'.join(('# ' if language=='python' else '// ')+line for line in SOURCE_GUIDE.splitlines())+'\n'
        gold = guide+native['NativeEmitter'](reference,language).emit()
        starter = guide+native['NativeEmitter'](baseline,language).emit()
        for naming in ('descriptive','short'):
            directory=ROOT/FAMILY/'variants'/language/naming
            files[directory/'variant.json']=json.dumps({**manifest,'task':FAMILY,'naming':naming},indent=2)+'\n'
            files[directory/'starter'/runner_name]=runner
            files[directory/'starter'/manifest['source']]=native['shorten'](starter,baseline) if naming=='short' else starter
            files[directory/'reference'/manifest['source']]=native['shorten'](gold,reference) if naming=='short' else gold
        if language=='python':
            mutations=[('original-unit-denominator','remaining_net[item] * amount // old_item_units','remaining_net[item] * amount // purchased_units[item]'),('forget-service-refund','refund_service = remaining_service * amount // all_remaining_units','refund_service = 0'),('early-shipping-refund','if all_remaining_units == amount:','if remaining_units[item] == 0:'),('round-tax-up','remaining_tax[item] * amount // old_item_units','(remaining_tax[item] * amount + old_item_units - 1) // old_item_units'),('reapply-duplicate','if seen_commands[command_id] != 0:','if command_id == 999:')]
            for identity,old,new in mutations:assert gold.count(old)==1,(identity,gold.count(old))
            files[ROOT/FAMILY/'mutations.json']=json.dumps([{'id':identity,'old':old,'new':new} for identity,old,new in mutations],indent=2)+'\n'
    files[ROOT/FAMILY/'provenance.json']=json.dumps({'origin':'synthetic maintenance service authored before model observations; no production-derived claim','author_seed':SEED,'legacy_population':'50 regression traces without newkind10, with pricing edits, quotes, commit/void/fullrefund, duplicate identity and terminal guards','feature_population':'50 traces combining partialrefunds, repeats, currentresidual rounding and existing service/tender semantics','expected_outputs':'independent Fraction pricing and unit-expanded residual allocation oracle; native implementation uses aggregate integer balances','rendering':'offline transparent source translation shared across languages; no runtime evaluator/interpreter','full_domain_bounds':{'input_tokens':289,'input_line_bytes_including_newline_and_terminator_upper_bound':2602,'output_tokens_per_line':3329,'output_line_bytes_including_newline_and_terminator_upper_bound':29956,'raw_integer_max':10000000,'receipt_width_max':52,'command_ids':128,'cache_stride':64,'cache_slots':8192,'native_input_token_capacity':32768,'native_input_output_byte_capacity':131072,'authored_hidden_stream_bytes':101287},'limitations':'shared authoring and algorithm translations; finite bounds; source length alone does not establish realistic difficulty'},indent=2)+'\n'
    return files


def main():
    files=authored_files()
    if '--check' in sys.argv:
        drift=[str(path.relative_to(ROOT)) for path,content in files.items() if not path.is_file() or path.read_text()!=content]
        if drift:raise SystemExit('Refund fixture drift: '+', '.join(drift))
        print('Verified refund fixtures,100hidden cases and3public examples.')
    else:
        for path,content in files.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(content)
        print('Authored',len(files),'refund fixture files.')


if __name__=='__main__':main()
