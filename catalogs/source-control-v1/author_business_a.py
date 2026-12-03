"""Evaluator-only synthetic business maintenance specimens. Never copied to solver workspaces."""
import argparse
import json
import random
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LANGUAGES = ('python', 'javascript', 'rust', 'c')
FIELDS = {
 'vehicle-quotes': 'vehicle_price dealer_discount manufacturer_rebate trade_allowance trade_payoff customer_deposit sales_tax_bps registration_fee trade_tax_credit_enabled'.split(),
 'subscription-invoices': 'period_start period_end service_start cancellation_effective notice_received base_charge seat_count included_seats extra_seat_charge tax_bps credit_balance'.split(),
 'return-refunds': 'purchased_quantity returned_before requested_return original_merchandise_charge original_tax_charge restocking_bps defective original_shipping_charge'.split(),
 'freight-billing': 'parcel_count cents_per_kg minimum_charge fuel_bps remote_surcharge prepaid_deposit'.split(),
 'inventory-promises': 'physical_on_hand quality_quarantine committed_orders confirmed_receipt unconfirmed_receipt requested_quantity accepts_partial receipt_due_day promised_ship_day'.split(),
}
TITLES = {'vehicle-quotes':'Vehicle quote funding reconciliation','subscription-invoices':'Subscription cancellation invoices','return-refunds':'Customer return credit notes','freight-billing':'Multi-parcel account freight billing','inventory-promises':'Customer inventory promises'}
REQUESTS = {
 'vehicle-quotes': 'Sales reports that quotes are wrong when a trade-in still has an outstanding loan. Correct the tax credit and customer funding reconciliation for these quotes. Preserve quotes for vehicles with no trade-in loan. Use the existing quote records and account policy; do not change the transport or output fields.',
 'subscription-invoices': 'Support receives cancellation notices before the date the customer actually asked to stop service. The closing invoices are charging for the wrong service period. Make cancellation billing respect the effective service date, preserving invoices where notice and effective dates coincide. Keep the existing line-level rounding, seat allowances and account-credit behavior.',
 'return-refunds': 'Customer care needs reliable partial returns. Repeated credit notes sometimes leave a few cents stranded, and defective-item shipping is being refunded before the whole purchase has come back. Correct these issues while preserving already correct return receipts and restocking policy.',
 'freight-billing': 'Our freight account underquotes mixed multi-parcel consignments. Correct the billable-weight assessment while preserving single-parcel quotes and the existing account minimum, fuel and remote-area policies. The customer deposit must still reconcile against the final invoice.',
 'inventory-promises': 'The promise service is offering units that warehouse staff cannot ship. Update it to distinguish quarantined stock, existing customer commitments and confirmed receipts that will arrive in time for the promised ship date. Preserve previously valid promises when all stock is usable and incoming stock is confirmed and timely.',
}
POLICIES = {
 'vehicle-quotes': '''A vehicle quote separates the agreed selling price from customer funding. Dealer discount changes the selling price. Manufacturer rebate is customer funding after tax. A trade allowance is the vehicle valuation; the lender payoff is a separate obligation and may exceed that valuation. The account's trade-tax-credit flag concerns the gross trade valuation, not the customer's equity. The deposit is money already held, never a price reduction. Registration is non-taxable. Negative net funding becomes a customer cash refund; otherwise it becomes financed principal. Sales tax uses basis points and rounds half up to cents. The public record fields retain these distinctions throughout the module.''',
 'subscription-invoices': '''Billing periods and service intervals use inclusive start and exclusive end day numbers. A cancellation notice is administrative correspondence; the effective cancellation date is when paid service stops. A customer may start or stop within a billing period. Base-plan and paid-seat charges are separate invoice lines and are each prorated with half-up cent rounding. Included seats are an allowance, not extra paid seats. Tax applies to the prorated charge lines before account credit. Credit is already-held money: it can settle at most the gross invoice and unused credit stays on the account. The system uses fictional configured rates, not jurisdictional tax rules.''',
 'return-refunds': '''Credit notes must reconcile to the original charged invoice, not current list prices. The original merchandise and tax charges are immutable totals for the purchased quantity. Cents belong to ordered units: the first k units own the integer floor of k times each original total divided by purchased quantity. A partial return credits the newly returned units; the last return therefore releases all residual cents. Requests cannot return more than the outstanding purchased units. Restocking is a percentage of the credited merchandise only, truncated to cents; defective goods waive that fee. Original outbound shipping is refundable for defective goods only when the purchase has been completely returned, and it is refunded once on that completion receipt.''',
 'freight-billing': '''The carrier rates physical parcels individually. Each parcel owns both an actual mass in grams and three dimensions in centimeters. This account's dimensional divisor is 5000 cubic centimeters per kilogram. Fractional dimensional grams round upward; the larger of actual and dimensional mass is rounded upward to whole billable kilograms for that parcel. Account freight charge is subject to one shipment minimum. Fuel is a half-up rounded percentage of that base freight charge; remote surcharge is not in the fuel base. Prepaid deposit is customer funding, not a reduction of the freight or fuel bases. Surplus deposit remains a refund balance. This is a fictional carrier account policy used only by this fixture.''',
 'inventory-promises': '''Warehouse physical stock, quality quarantine and committed customer orders are different ledger quantities. Quarantined units are physically present but unavailable to a new customer. Existing commitments have already been promised elsewhere. Confirmed receipts can support the new promise only if their due day is no later than its promised ship day. Unconfirmed supplier quantities never support a promise. Negative available-to-promise balances are exposed as zero; the service must not invent stock. An all-or-none request is rejected if it cannot be fully promised; a partial-accepting customer can receive available units. Backorder is the unsatisfied request, and remaining availability is after this customer's promised quantity.''',
}
OUTPUTS = {
 'vehicle-quotes':'lender shortfall (payoff minus allowance, possibly negative), taxable vehicle value, sales tax, financed principal, customer cash refund',
 'subscription-invoices':'service days, prorated base line, prorated paid-seat line, tax, account credit used, invoice amount due, unused account credit',
 'return-refunds':'accepted return quantity, merchandise credit, tax credit, restocking fee, shipping credit, final refund',
 'freight-billing':'total billable kilograms, base freight, fuel, gross invoice, amount due, deposit refund',
 'inventory-promises':'available to promise, promised quantity, backordered quantity, remaining availability',
}


def rounded(value):
    return (value.numerator * 2 + value.denominator) // (2 * value.denominator)


def oracle(family, x):
    if family == 'vehicle-quotes':
        price, discount, rebate, allowance, payoff, deposit, rate, registration, credit = x
        taxable = max(0, price - discount - (allowance if credit else 0))
        tax = rounded(Fraction(taxable * rate, 10000))
        funding_ledger = [price, -discount, -rebate, -allowance, payoff, -deposit, tax, registration]
        net = sum(funding_ledger)
        result = [payoff - allowance, taxable, tax, max(0, net), max(0, -net)]
    elif family == 'subscription-invoices':
        start, end, service, effective, notice, base, seats, included, extra, rate, credit = x
        days = sum(service <= day < effective for day in range(start, end))
        base_line = rounded(Fraction(base * days, end - start))
        seat_line = rounded(Fraction(max(0, seats - included) * extra * days, end - start))
        tax = rounded(Fraction((base_line + seat_line) * rate, 10000))
        gross = base_line + seat_line + tax
        used = min(credit, gross)
        result = [days, base_line, seat_line, tax, used, gross - used, credit - used]
    elif family == 'return-refunds':
        purchased, before, requested, merchandise, tax, rate, defective, shipping = x
        accepted = min(requested, purchased - before)
        owned = lambda total: [((i + 1) * total) // purchased - (i * total) // purchased for i in range(purchased)]
        net_credit = sum(owned(merchandise)[before:before + accepted])
        tax_credit = sum(owned(tax)[before:before + accepted])
        fee = 0 if defective else net_credit * rate // 10000
        freight_credit = shipping if defective and accepted > 0 and before + accepted == purchased else 0
        result = [accepted, net_credit, tax_credit, fee, freight_credit, net_credit + tax_credit - fee + freight_credit]
    elif family == 'freight-billing':
        count, rate, minimum, fuel_rate, remote, deposit = x[:6]
        kilos = 0
        for i in range(count):
            weight, length, width, height = x[6 + i * 4:10 + i * 4]
            volume = Fraction(length * width * height * 1000, 5000)
            mass = max(Fraction(weight), volume)
            kilos += -(-mass.numerator // (mass.denominator * 1000))
        base = max(minimum, kilos * rate)
        fuel = rounded(Fraction(base * fuel_rate, 10000))
        invoice = base + fuel + remote
        result = [kilos, base, fuel, invoice, max(0, invoice - deposit), max(0, deposit - invoice)]
    else:
        physical, quarantine, committed, confirmed, unconfirmed, requested, partial, due, promise = x
        warehouse_units = list(range(physical))[quarantine:]
        supplier_units = list(range(confirmed)) if due <= promise else []
        # Unit-ledger consumption is independent of the native signed balance formula.
        available = len((warehouse_units + supplier_units)[committed:])
        promised = min(requested, available) if partial else (requested if requested <= available else 0)
        result = [available, promised, requested - promised, available - promised]
    return ' '.join(map(str, result))


# Native specimens deliberately use domain records/helper structure, rather than the
# oracle's unit-ledger/Fraction representations. Only these native files reach solvers.
import ast

ALGORITHMS = {
 'vehicle-quotes': [
  ('selling_price', 'vehicle_price-dealer_discount'),
  ('trade_equity', 'trade_allowance-trade_payoff'),
  ('trade_credit', 'trade_allowance if trade_tax_credit_enabled else 0'),
  ('taxable_value', 'maximum(0,selling_price-trade_credit)'),
  ('sales_tax', 'half_up(taxable_value*sales_tax_bps,10000)'),
  ('funding_balance', 'selling_price+sales_tax+registration_fee-manufacturer_rebate-trade_equity-customer_deposit'),
  ('financed_principal','maximum(0,funding_balance)'),('cash_refund','maximum(0,-funding_balance)'),
 ],
 'subscription-invoices': [
  ('period_days','period_end-period_start'),
  ('last_service_day','minimum(period_end,cancellation_effective)'),
  ('first_service_day','maximum(period_start,service_start)'),
  ('service_days','maximum(0,last_service_day-first_service_day)'),
  ('paid_seats','maximum(0,seat_count-included_seats)'),
  ('base_line','half_up(base_charge*service_days,period_days)'),
  ('seat_line','half_up(paid_seats*extra_seat_charge*service_days,period_days)'),
  ('invoice_tax','half_up((base_line+seat_line)*tax_bps,10000)'),
  ('gross_invoice','base_line+seat_line+invoice_tax'),
  ('credit_used','minimum(credit_balance,gross_invoice)'),
  ('invoice_due','gross_invoice-credit_used'),('credit_remaining','credit_balance-credit_used'),
 ],
 'return-refunds': [
  ('accepted_quantity','minimum(requested_return,purchased_quantity-returned_before)'),
  ('returned_after','returned_before+accepted_quantity'),
  ('merchandise_credit','original_merchandise_charge*returned_after//purchased_quantity-original_merchandise_charge*returned_before//purchased_quantity'),
  ('tax_credit','original_tax_charge*returned_after//purchased_quantity-original_tax_charge*returned_before//purchased_quantity'),
  ('restocking_fee','0 if defective else merchandise_credit*restocking_bps//10000'),
  ('shipping_credit','original_shipping_charge if defective and accepted_quantity>0 and returned_after==purchased_quantity else 0'),
  ('customer_refund','merchandise_credit+tax_credit-restocking_fee+shipping_credit'),
 ],
 'inventory-promises': [
  ('eligible_receipt','confirmed_receipt if receipt_due_day<=promised_ship_day else 0'),
  ('usable_now','physical_on_hand-quality_quarantine-committed_orders'),
  ('available_quantity','maximum(0,usable_now+eligible_receipt)'),
  ('promised_quantity','minimum(requested_quantity,available_quantity) if accepts_partial else (requested_quantity if requested_quantity<=available_quantity else 0)'),
  ('backordered_quantity','requested_quantity-promised_quantity'),
  ('remaining_availability','available_quantity-promised_quantity'),
 ],
}
RETURNS = {
 'vehicle-quotes':['-trade_equity','taxable_value','sales_tax','financed_principal','cash_refund'],
 'subscription-invoices':['service_days','base_line','seat_line','invoice_tax','credit_used','invoice_due','credit_remaining'],
 'return-refunds':['accepted_quantity','merchandise_credit','tax_credit','restocking_fee','shipping_credit','customer_refund'],
 'inventory-promises':['available_quantity','promised_quantity','backordered_quantity','remaining_availability'],
}
CLASSES = {'vehicle-quotes':'VehicleQuote','subscription-invoices':'SubscriptionAccount','return-refunds':'OriginalReturnInvoice','inventory-promises':'WarehousePromise','freight-billing':'FreightAccount'}


def algorithm(family, revision):
    steps = list(ALGORITHMS[family])
    if revision == 'starter':
        changes = {
         'vehicle-quotes': {'trade_equity':'maximum(0,trade_allowance-trade_payoff)', 'trade_credit':'maximum(0,trade_allowance-trade_payoff) if trade_tax_credit_enabled else 0'},
         'subscription-invoices': {'last_service_day':'minimum(period_end,notice_received)'},
         'return-refunds': {'merchandise_credit':'original_merchandise_charge//purchased_quantity*accepted_quantity','tax_credit':'original_tax_charge//purchased_quantity*accepted_quantity','shipping_credit':'original_shipping_charge if defective and accepted_quantity>0 else 0'},
         'inventory-promises': {'eligible_receipt':'confirmed_receipt+unconfirmed_receipt','usable_now':'physical_on_hand-committed_orders'},
        }[family]
        steps = [(name, changes.get(name, expression)) for name, expression in steps]
    return steps


def expression(source, language, names):
    def emit(node):
        if isinstance(node, ast.Constant): return str(node.value)
        if isinstance(node, ast.Name): return names.get(node.id, node.id)
        if isinstance(node, ast.UnaryOp): return '(-'+emit(node.operand)+')'
        if isinstance(node, ast.BinOp):
            left, right = emit(node.left), emit(node.right)
            op = {ast.Add:'+',ast.Sub:'-',ast.Mult:'*',ast.Mod:'%',ast.FloorDiv:'//' if language=='python' else '/'}[type(node.op)]
            value = '('+left+op+right+')'
            return 'Math.trunc('+value+')' if language=='javascript' and isinstance(node.op, ast.FloorDiv) else value
        if isinstance(node, ast.Compare):
            op = {ast.Lt:'<',ast.LtE:'<=',ast.Gt:'>',ast.GtE:'>=',ast.Eq:'==',ast.NotEq:'!='}[type(node.ops[0])]
            return '('+emit(node.left)+op+emit(node.comparators[0])+')'
        if isinstance(node, ast.BoolOp):
            operands=[('('+emit(v)+'!=0)') if language!='python' and isinstance(v,ast.Name) else emit(v) for v in node.values]
            joiner=(' and ' if isinstance(node.op,ast.And) else ' or ') if language=='python' else ('&&' if isinstance(node.op,ast.And) else '||')
            return '('+joiner.join(operands)+')'
        if isinstance(node, ast.IfExp):
            condition=emit(node.test)
            if isinstance(node.test, ast.Name): condition = '('+condition+'!=0)' if language!='python' else condition
            if language=='python': return '('+emit(node.body)+' if '+condition+' else '+emit(node.orelse)+')'
            if language=='rust': return '(if '+condition+'{'+emit(node.body)+'}else{'+emit(node.orelse)+'})'
            return '('+condition+'?'+emit(node.body)+':'+emit(node.orelse)+')'
        if isinstance(node, ast.Call):
            return names.get(node.func.id,node.func.id)+'('+','.join(emit(v) for v in node.args)+')'
        raise ValueError(ast.dump(node))
    return emit(ast.parse(source,mode='eval').body)


def basic_source(family, language, revision, condition):
    return account_source(FIELDS[family], CLASSES[family], algorithm(family,revision), RETURNS[family], language, condition)


def account_source(fields, cls, steps, returns, language, condition):
    """Emit one complete business record module from native integer statement data."""
    golf=condition=='golfed'; source_names={name:(f'x[{i}]' if golf else 'account.'+name) for i,name in enumerate(fields)}
    source_names.update({name:(f'v{i}' if golf else name) for i,(name,_) in enumerate(steps)})
    source_names.update({'maximum':('m' if golf else 'maximum'),'minimum':('n' if golf else 'minimum'),'half_up':('h' if golf else 'half_up')})
    calculations=[(source_names[name],expression(value,language,source_names)) for name,value in steps]
    result=[expression(value,language,source_names) for value in returns]
    if language=='python':
        if golf:
            return 'm=max;n=min;h=lambda a,b:(2*a+b)//(2*b)\ndef solve(s):\n x=list(map(int,s.split()));'+';'.join(name+'='+value for name,value in calculations)+';return " ".join(map(str,['+','.join(result)+']))\n'
        return ('from dataclasses import dataclass\n\n\n@dataclass(frozen=True)\nclass '+cls+':\n'+''.join('    '+field+': int\n' for field in fields)+'\n\ndef maximum(left: int, right: int) -> int:\n    return max(left, right)\n\ndef minimum(left: int, right: int) -> int:\n    return min(left, right)\n\ndef half_up(numerator: int, denominator: int) -> int:\n    """Configured monetary rounding: half cents round toward the customer charge."""\n    return (2 * numerator + denominator) // (2 * denominator)\n\ndef calculate_account(account: '+cls+') -> tuple[int, ...]:\n'+''.join('    '+name+' = '+value+'\n' for name,value in calculations)+'    return ('+', '.join(result)+')\n\ndef decode_account(values: list[int]) -> '+cls+':\n    return '+cls+'(\n'+''.join('        '+field+'=values['+str(i)+'],\n' for i,field in enumerate(fields))+'    )\n\ndef solve(line: str) -> str:\n    serialized_fields = list(map(int, line.split()))\n    account = decode_account(serialized_fields)\n    receipt = calculate_account(account)\n    return " ".join(str(amount) for amount in receipt)\n')
    if language=='javascript':
        helpers=('const m=Math.max,n=Math.min,h=(a,b)=>Math.floor((2*a+b)/(2*b));\n' if golf else 'function maximum(left, right) { return Math.max(left, right); }\nfunction minimum(left, right) { return Math.min(left, right); }\nfunction half_up(numerator, denominator) { return Math.floor((2 * numerator + denominator) / (2 * denominator)); }\n\n')
        if golf: return helpers+'export function solve(s){let x=s.trim().split(/\\s+/).map(Number);'+''.join('let '+name+'='+value+';' for name,value in calculations)+'return ['+','.join(result)+'].join(" ")}\n'
        return ('class '+cls+' {\n    constructor(values) {\n'+''.join('        this.'+field+' = values['+str(i)+'];\n' for i,field in enumerate(fields))+'    }\n}\n\n'+helpers+'function calculateAccount(account) {\n'+''.join('    const '+name+' = '+value+';\n' for name,value in calculations)+'    return ['+', '.join(result)+'];\n}\n\nexport function solve(line) {\n    const serializedFields = line.trim().split(/\\s+/).map(Number);\n    const account = new '+cls+'(serializedFields);\n    const receipt = calculateAccount(account);\n    return receipt.join(" ");\n}\n')
    if language=='rust':
        helpers=('fn m(a:i64,b:i64)->i64{a.max(b)}fn n(a:i64,b:i64)->i64{a.min(b)}fn h(a:i64,b:i64)->i64{(2*a+b)/(2*b)}\n' if golf else 'fn maximum(left: i64, right: i64) -> i64 { left.max(right) }\nfn minimum(left: i64, right: i64) -> i64 { left.min(right) }\nfn half_up(numerator: i64, denominator: i64) -> i64 {\n    (2 * numerator + denominator) / (2 * denominator)\n}\n\n')
        if golf: return helpers+'pub fn solve(s:&str)->String{let x:Vec<i64>=s.split_whitespace().map(|t|t.parse().unwrap()).collect();'+''.join('let '+name+'='+value+';' for name,value in calculations)+'['+','.join(result)+'].iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" ")}\n'
        return ('struct '+cls+' {\n'+''.join('    '+field+': i64,\n' for field in fields)+'}\n\n'+helpers+'fn calculate_account(account: &'+cls+') -> Vec<i64> {\n'+''.join('    let '+name+' = '+value+';\n' for name,value in calculations)+'    vec!['+', '.join(result)+']\n}\n\nfn decode_account(values: &[i64]) -> '+cls+' {\n    '+cls+' {\n'+''.join('        '+field+': values['+str(i)+'],\n' for i,field in enumerate(fields))+'    }\n}\n\npub fn solve(line: &str) -> String {\n    let serialized_fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();\n    let account = decode_account(&serialized_fields);\n    let receipt = calculate_account(&account);\n    receipt.iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")\n}\n')
    headers='#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n'
    helpers=('static long long m(long long a,long long b){return a>b?a:b;}static long long n(long long a,long long b){return a<b?a:b;}static long long h(long long a,long long b){return (2*a+b)/(2*b);}\n' if golf else 'static long long maximum(long long left, long long right) { return left > right ? left : right; }\nstatic long long minimum(long long left, long long right) { return left < right ? left : right; }\nstatic long long half_up(long long numerator, long long denominator) {\n    return (2 * numerator + denominator) / (2 * denominator);\n}\n\n')
    fmt=' '.join(['%lld']*len(result)); formatting='snprintf(output,sizeof(output),"'+fmt+'",'+','.join(result)+');return output;'
    parse='long long x[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))x[count++]=strtoll(token,NULL,10);'
    if golf:return headers+helpers+'char *solve(char *line){static char output[256];'+parse+''.join('long long '+name+'='+value+';' for name,value in calculations)+formatting+'}\n'
    return (headers+'\ntypedef struct {\n'+''.join('    long long '+field+';\n' for field in fields)+'} '+cls+';\n\n'+helpers+'static void calculate_account('+cls+' account, char *output, size_t output_size) {\n'+''.join('    long long '+name+' = '+value+';\n' for name,value in calculations)+'    snprintf(output, output_size, "'+fmt+'", '+', '.join(result)+');\n}\n\nstatic '+cls+' decode_account(long long *values) {\n    '+cls+' account;\n'+''.join('    account.'+field+' = values['+str(i)+'];\n' for i,field in enumerate(fields))+'    return account;\n}\n\nchar *solve(char *line) {\n    static char output[256];\n    '+parse.replace('x[128]','serialized_fields[128]').replace('x[count++]','serialized_fields[count++]')+'\n    '+cls+' account = decode_account(serialized_fields);\n    calculate_account(account, output, sizeof(output));\n    return output;\n}\n')


def freight_source(language, revision, condition):
    golf=condition=='golfed'
    # Both implementations retain the same parcel and account policy; the legacy
    # assessment pools masses before rounding instead of rating physical parcels.
    if language=='python':
        if golf:
            weight='sum((max(x[i],(x[i+1]*x[i+2]*x[i+3]+4)//5)+999)//1000 for i in range(6,len(x),4))' if revision=='reference' else '(max(sum(x[6::4]),sum((x[i+1]*x[i+2]*x[i+3]+4)//5 for i in range(6,len(x),4)))+999)//1000'
            return 'def solve(s):\n x=list(map(int,s.split()));k='+weight+';b=max(x[2],k*x[1]);f=(2*b*x[3]+10000)//20000;t=b+f+x[4];return " ".join(map(str,[k,b,f,t,max(0,t-x[5]),max(0,x[5]-t)]))\n'
        code='''from dataclasses import dataclass

@dataclass(frozen=True)
class Parcel:
    actual_mass_grams: int
    length_cm: int
    width_cm: int
    height_cm: int

@dataclass(frozen=True)
class FreightAccount:
    cents_per_kg: int
    minimum_charge: int
    fuel_bps: int
    remote_surcharge: int
    prepaid_deposit: int

def dimensional_mass_grams(parcel: Parcel) -> int:
    cubic_centimeters = parcel.length_cm * parcel.width_cm * parcel.height_cm
    return (cubic_centimeters + 4) // 5

def billable_kilograms(parcel: Parcel) -> int:
    rated_mass = max(parcel.actual_mass_grams, dimensional_mass_grams(parcel))
    return (rated_mass + 999) // 1000

def assess_consignment(parcels: list[Parcel]) -> int:
    ACTUAL_ASSESSMENT

def invoice_consignment(account: FreightAccount, parcels: list[Parcel]) -> list[int]:
    billable_weight = assess_consignment(parcels)
    base_freight = max(account.minimum_charge, billable_weight * account.cents_per_kg)
    fuel = (2 * base_freight * account.fuel_bps + 10000) // 20000
    gross_invoice = base_freight + fuel + account.remote_surcharge
    amount_due = max(0, gross_invoice - account.prepaid_deposit)
    deposit_refund = max(0, account.prepaid_deposit - gross_invoice)
    return [billable_weight, base_freight, fuel, gross_invoice, amount_due, deposit_refund]

def solve(line: str) -> str:
    fields = list(map(int, line.split()))
    parcel_count = fields[0]
    account = FreightAccount(*fields[1:6])
    parcels = [Parcel(*fields[6 + index * 4:10 + index * 4]) for index in range(parcel_count)]
    return " ".join(map(str, invoice_consignment(account, parcels)))
'''
        assessment='return sum(billable_kilograms(parcel) for parcel in parcels)' if revision=='reference' else 'actual_total = sum(parcel.actual_mass_grams for parcel in parcels)\n    dimensional_total = sum(dimensional_mass_grams(parcel) for parcel in parcels)\n    return (max(actual_total, dimensional_total) + 999) // 1000'
        return code.replace('ACTUAL_ASSESSMENT',assessment)
    if language=='javascript':
        if golf:
            loop='k+=Math.ceil(Math.max(x[i],Math.ceil(x[i+1]*x[i+2]*x[i+3]/5))/1000);' if revision=='reference' else 'a+=x[i];d+=Math.ceil(x[i+1]*x[i+2]*x[i+3]/5);'
            tail='' if revision=='reference' else 'k=Math.ceil(Math.max(a,d)/1000);'
            return 'export function solve(s){let x=s.trim().split(/\\s+/).map(Number),k=0,a=0,d=0;for(let i=6;i<x.length;i+=4){'+loop+'}'+tail+'let b=Math.max(x[2],k*x[1]),f=Math.floor((2*b*x[3]+10000)/20000),t=b+f+x[4];return [k,b,f,t,Math.max(0,t-x[5]),Math.max(0,x[5]-t)].join(" ")}\n'
        code='''class Parcel {
    constructor(actualMassGrams, lengthCm, widthCm, heightCm) {
        this.actualMassGrams = actualMassGrams;
        this.lengthCm = lengthCm;
        this.widthCm = widthCm;
        this.heightCm = heightCm;
    }
}
class FreightAccount {
    constructor(centsPerKg, minimumCharge, fuelBps, remoteSurcharge, prepaidDeposit) {
        this.centsPerKg = centsPerKg;
        this.minimumCharge = minimumCharge;
        this.fuelBps = fuelBps;
        this.remoteSurcharge = remoteSurcharge;
        this.prepaidDeposit = prepaidDeposit;
    }
}
function dimensionalMassGrams(parcel) {
    return Math.ceil(parcel.lengthCm * parcel.widthCm * parcel.heightCm / 5);
}
function billableKilograms(parcel) {
    return Math.ceil(Math.max(parcel.actualMassGrams, dimensionalMassGrams(parcel)) / 1000);
}
function assessConsignment(parcels) {
    ACTUAL_ASSESSMENT
}
function invoiceConsignment(account, parcels) {
    const billableWeight = assessConsignment(parcels);
    const baseFreight = Math.max(account.minimumCharge, billableWeight * account.centsPerKg);
    const fuel = Math.floor((2 * baseFreight * account.fuelBps + 10000) / 20000);
    const grossInvoice = baseFreight + fuel + account.remoteSurcharge;
    const amountDue = Math.max(0, grossInvoice - account.prepaidDeposit);
    const depositRefund = Math.max(0, account.prepaidDeposit - grossInvoice);
    return [billableWeight, baseFreight, fuel, grossInvoice, amountDue, depositRefund];
}
export function solve(line) {
    const fields = line.trim().split(/\\s+/).map(Number);
    const account = new FreightAccount(...fields.slice(1, 6));
    const parcels = [];
    for (let index = 0; index < fields[0]; index += 1) {
        parcels.push(new Parcel(...fields.slice(6 + index * 4, 10 + index * 4)));
    }
    return invoiceConsignment(account, parcels).join(" ");
}
'''
        assessment='return parcels.reduce((total, parcel) => total + billableKilograms(parcel), 0);' if revision=='reference' else 'const actualTotal = parcels.reduce((total, parcel) => total + parcel.actualMassGrams, 0);\n    const dimensionalTotal = parcels.reduce((total, parcel) => total + dimensionalMassGrams(parcel), 0);\n    return Math.ceil(Math.max(actualTotal, dimensionalTotal) / 1000);'
        return code.replace('ACTUAL_ASSESSMENT',assessment)
    if language=='rust':
        if golf:
            loop='k+=(x[i].max((x[i+1]*x[i+2]*x[i+3]+4)/5)+999)/1000;' if revision=='reference' else 'a+=x[i];d+=(x[i+1]*x[i+2]*x[i+3]+4)/5;'
            tail='' if revision=='reference' else 'k=(a.max(d)+999)/1000;'
            return 'pub fn solve(s:&str)->String{let x:Vec<i64>=s.split_whitespace().map(|v|v.parse().unwrap()).collect();let(mut k,mut a,mut d)=(0i64,0i64,0i64);for i in (6..x.len()).step_by(4){'+loop+'}'+tail+'let b=x[2].max(k*x[1]);let f=(2*b*x[3]+10000)/20000;let t=b+f+x[4];[k,b,f,t,0.max(t-x[5]),0.max(x[5]-t)].iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" ")}\n'
        code='''struct Parcel {
    actual_mass_grams: i64,
    length_cm: i64,
    width_cm: i64,
    height_cm: i64,
}
struct FreightAccount {
    cents_per_kg: i64,
    minimum_charge: i64,
    fuel_bps: i64,
    remote_surcharge: i64,
    prepaid_deposit: i64,
}
fn dimensional_mass_grams(parcel: &Parcel) -> i64 {
    (parcel.length_cm * parcel.width_cm * parcel.height_cm + 4) / 5
}
fn billable_kilograms(parcel: &Parcel) -> i64 {
    (parcel.actual_mass_grams.max(dimensional_mass_grams(parcel)) + 999) / 1000
}
fn assess_consignment(parcels: &[Parcel]) -> i64 {
    ACTUAL_ASSESSMENT
}
fn invoice_consignment(account: &FreightAccount, parcels: &[Parcel]) -> Vec<i64> {
    let billable_weight = assess_consignment(parcels);
    let base_freight = account.minimum_charge.max(billable_weight * account.cents_per_kg);
    let fuel = (2 * base_freight * account.fuel_bps + 10000) / 20000;
    let gross_invoice = base_freight + fuel + account.remote_surcharge;
    let amount_due = 0.max(gross_invoice - account.prepaid_deposit);
    let deposit_refund = 0.max(account.prepaid_deposit - gross_invoice);
    vec![billable_weight, base_freight, fuel, gross_invoice, amount_due, deposit_refund]
}
pub fn solve(line: &str) -> String {
    let fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let account = FreightAccount { cents_per_kg: fields[1], minimum_charge: fields[2], fuel_bps: fields[3], remote_surcharge: fields[4], prepaid_deposit: fields[5] };
    let parcels: Vec<Parcel> = (0..fields[0] as usize).map(|index| {
        let offset = 6 + index * 4;
        Parcel { actual_mass_grams: fields[offset], length_cm: fields[offset+1], width_cm: fields[offset+2], height_cm: fields[offset+3] }
    }).collect();
    invoice_consignment(&account, &parcels).iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")
}
'''
        assessment='parcels.iter().map(billable_kilograms).sum()' if revision=='reference' else 'let actual_total: i64 = parcels.iter().map(|parcel| parcel.actual_mass_grams).sum();\n    let dimensional_total: i64 = parcels.iter().map(dimensional_mass_grams).sum();\n    (actual_total.max(dimensional_total) + 999) / 1000'
        return code.replace('ACTUAL_ASSESSMENT',assessment)
    if golf:
        loop='long long v=(x[i+1]*x[i+2]*x[i+3]+4)/5;k+=((x[i]>v?x[i]:v)+999)/1000;' if revision=='reference' else 'a+=x[i];d+=(x[i+1]*x[i+2]*x[i+3]+4)/5;'
        tail='' if revision=='reference' else 'k=((a>d?a:d)+999)/1000;'
        return '#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\nchar *solve(char*s){static char o[256];long long x[128],k=0,a=0,d=0;int z=0;for(char*t=strtok(s," ");t;t=strtok(NULL," "))x[z++]=strtoll(t,0,10);for(int i=6;i<z;i+=4){'+loop+'}'+tail+'long long b=k*x[1];b=b>x[2]?b:x[2];long long f=(2*b*x[3]+10000)/20000,t=b+f+x[4];snprintf(o,sizeof(o),"%lld %lld %lld %lld %lld %lld",k,b,f,t,t>x[5]?t-x[5]:0,x[5]>t?x[5]-t:0);return o;}\n'
    code='''#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long actual_mass_grams;
    long long length_cm;
    long long width_cm;
    long long height_cm;
} Parcel;
typedef struct {
    long long cents_per_kg;
    long long minimum_charge;
    long long fuel_bps;
    long long remote_surcharge;
    long long prepaid_deposit;
} FreightAccount;
static long long dimensional_mass_grams(Parcel parcel) {
    return (parcel.length_cm * parcel.width_cm * parcel.height_cm + 4) / 5;
}
static long long billable_kilograms(Parcel parcel) {
    long long dimensional = dimensional_mass_grams(parcel);
    long long rated = parcel.actual_mass_grams > dimensional ? parcel.actual_mass_grams : dimensional;
    return (rated + 999) / 1000;
}
static long long assess_consignment(Parcel *parcels, int count) {
    ACTUAL_ASSESSMENT
}
static void invoice_consignment(FreightAccount account, Parcel *parcels, int count, char *output) {
    long long billable_weight = assess_consignment(parcels, count);
    long long base_freight = billable_weight * account.cents_per_kg;
    if (base_freight < account.minimum_charge) base_freight = account.minimum_charge;
    long long fuel = (2 * base_freight * account.fuel_bps + 10000) / 20000;
    long long gross_invoice = base_freight + fuel + account.remote_surcharge;
    long long amount_due = gross_invoice > account.prepaid_deposit ? gross_invoice - account.prepaid_deposit : 0;
    long long deposit_refund = account.prepaid_deposit > gross_invoice ? account.prepaid_deposit - gross_invoice : 0;
    snprintf(output, 256, "%lld %lld %lld %lld %lld %lld", billable_weight, base_freight, fuel, gross_invoice, amount_due, deposit_refund);
}
char *solve(char *line) {
    static char output[256];
    long long fields[128];
    int total_fields = 0;
    for (char *token = strtok(line, " "); token; token = strtok(NULL, " ")) fields[total_fields++] = strtoll(token, NULL, 10);
    FreightAccount account = {fields[1], fields[2], fields[3], fields[4], fields[5]};
    int parcel_count = (int)fields[0];
    Parcel parcels[4];
    for (int index = 0; index < parcel_count; ++index) {
        int offset = 6 + index * 4;
        parcels[index] = (Parcel){fields[offset], fields[offset+1], fields[offset+2], fields[offset+3]};
    }
    invoice_consignment(account, parcels, parcel_count, output);
    return output;
}
'''
    assessment='long long kilograms = 0;\n    for (int index = 0; index < count; ++index) kilograms += billable_kilograms(parcels[index]);\n    return kilograms;' if revision=='reference' else 'long long actual_total = 0, dimensional_total = 0;\n    for (int index = 0; index < count; ++index) { actual_total += parcels[index].actual_mass_grams; dimensional_total += dimensional_mass_grams(parcels[index]); }\n    return ((actual_total > dimensional_total ? actual_total : dimensional_total) + 999) / 1000;'
    return code.replace('ACTUAL_ASSESSMENT',assessment)


RUNNERS = {
 'python': ('runner.py', 'import sys\nfrom solution import solve\nfor line in sys.stdin:\n    print(solve(line))\n'),
 'javascript': ('runner.mjs', 'import readline from "node:readline";\nimport {solve} from "./solution.mjs";\nfor await (const line of readline.createInterface({input:process.stdin})) console.log(solve(line));\n'),
 'rust': ('runner.rs', 'mod solution;\nuse std::io::{self,BufRead};\nfn main(){for line in io::stdin().lock().lines(){println!("{}",solution::solve(&line.unwrap()));}}\n'),
 'c': ('runner.c', '#define _POSIX_C_SOURCE 200809L\n#include <stdio.h>\n#include "solution.h"\nint main(void){char *line=NULL;size_t capacity=0;while(getline(&line,&capacity,stdin)>=0){line[strcspn(line,"\\n")]=0;printf("%s\\n",solve(line));}free(line);return 0;}\n'),
}
BUILD = {'python':'python3 -m py_compile solution.py runner.py','javascript':'node --check solution.mjs && node --check runner.mjs','rust':'rustc --edition=2021 --error-format=short runner.rs -o program','c':'gcc -std=c11 -O0 runner.c -o program'}
RUN = {'python':'python3 runner.py','javascript':'node runner.mjs','rust':'./program','c':'./program'}
EXT = {'python':'py','javascript':'mjs','rust':'rs','c':'h'}
HAND = {
 'vehicle-quotes': ([2000000,100000,50000,600000,800000,100000,1000,20000,1], '200000 1300000 130000 2100000 0'),
 'subscription-invoices': ([0,30,0,20,10,3000,3,1,600,1000,500], '20 2000 800 280 500 2580 0'),
 'return-refunds': ([3,2,1,100,11,1000,1,25], '1 34 4 0 25 63'),
 'freight-billing': ([2,100,250,1000,40,50,1500,10,10,10,500,30,30,30], '8 800 80 920 870 0'),
 'inventory-promises': ([20,5,8,10,99,15,1,6,5], '7 7 8 0'),
}


def sample(family, kind, rng):
    regression=kind=='regression'
    if family=='vehicle-quotes':
        price=rng.randrange(10000,5000001,100);allowance=rng.randint(0,price//2)
        return [price,rng.randint(0,price//5),rng.randint(0,100000),allowance,0 if regression else rng.randint(1,price),rng.randint(0,price+200000),rng.choice([0,500,1000,1250]),rng.randint(0,50000),rng.randint(0,1)]
    if family=='subscription-invoices':
        start=rng.randint(0,500);end=start+rng.choice([28,30,31]);effective=rng.randint(start-3,end+5);notice=effective if regression else rng.randint(start-3,end+5)
        return [start,end,rng.randint(start-3,end+3),effective,notice,rng.randint(0,100000),rng.randint(0,20),rng.randint(0,10),rng.randint(0,10000),rng.choice([0,500,1000,2000]),rng.randint(0,100000)]
    if family=='return-refunds':
        quantity=rng.randint(1,12) if regression else rng.randint(2,12)
        before=rng.randint(0,quantity-1);requested=rng.randint(0,quantity+3)
        merchandise=quantity*rng.randint(1,10000) if regression else rng.randint(1,100000)
        tax=quantity*rng.randint(0,2000) if regression else rng.randint(0,20000)
        return [quantity,before,requested,merchandise,tax,rng.choice([0,500,1000,2500]),0 if regression else rng.randint(0,1),rng.randint(0,3000)]
    if family=='freight-billing':
        count=1 if regression else rng.randint(2,4)
        result=[count,rng.randint(10,1000),rng.randint(0,5000),rng.choice([0,500,1000,1750]),rng.randint(0,2000),rng.randint(0,10000)]
        for _ in range(count):result.extend([rng.randint(1,10000),rng.randint(1,50),rng.randint(1,50),rng.randint(1,50)])
        return result
    physical=rng.randint(0,1000);promise=rng.randint(0,30)
    return [physical,0 if regression else rng.randint(0,min(100,physical)),rng.randint(0,1000),rng.randint(0,500),0 if regression else rng.randint(0,500),rng.randint(0,1000),rng.randint(0,1),rng.randint(0,promise) if regression else rng.randint(0,40),promise]


def public_readme(family):
    fields='\n'.join(f'{index+1}. `{field}`' for index,field in enumerate(FIELDS[family]))
    freight='\nAfter the six account fields come parcel records in physical manifest order: actual mass in grams, length, width, height. The first field is parcel count (1..4).\n' if family=='freight-billing' else ''
    bounds={
     'vehicle-quotes':'Money fields are nonnegative integer cents, at most 10,000,000. Dealer discount does not exceed vehicle price. Basis points are 0..10,000. The credit flag is 0 or 1.',
     'subscription-invoices':'Day numbers are 0..10,000; period end is strictly after period start, with at most 366 days. Service and cancellation may lie outside the billing period. Monetary fields are nonnegative integer cents up to 10,000,000; seat counts and included allowances are 0..100; tax is 0..10,000 basis points.',
     'return-refunds':'Purchased quantity is 1..20; returned-before is 0..purchased quantity and requested quantity is 0..20. Original monetary charges are nonnegative integer cents, each at most 10,000,000. Restocking basis points are 0..10,000; defective is 0 or 1.',
     'freight-billing':'There are 1..4 physical parcels. Mass is 1..100,000 grams and dimensions are 1..100 centimeters. Account amounts are nonnegative integer cents up to 10,000,000; fuel is 0..10,000 basis points.',
     'inventory-promises':'Quantities are nonnegative integers at most 10,000. Quarantine cannot exceed physical stock, but quarantine and commitments together may exceed it. Day numbers are 0..10,000. Partial acceptance is 0 or 1.',
    }[family]
    return '# '+TITLES[family]+' — maintained module\n\nThis is a synthetic excerpt of an existing business service, not a production incident. The implementation owns domain calculations; the fixed runner only serializes independent records. Existing callers rely on the receipt layout and legacy behavior.\n\n## Account context\n\n'+POLICIES[family]+'\n\n## Caller boundary\n\nEach input line is one independent request. The adapter reads the following ordered fields; these transport positions are not business operation codes:\n\n'+fields+'\n'+freight+'\n'+bounds+' All inputs are complete and valid. No state carries between lines. Do not change the runner or receipt order. Return these space-separated receipt fields: '+OUTPUTS[family]+'.\n\nThe public change request identifies a defect in the existing service; this context and the existing module describe the data roles and preserved account policy. There is no external industry knowledge requirement.\n'


def emitted_files():
    files={}
    for number,family in enumerate(FIELDS):
        task_id='business-'+family;folder=ROOT/task_id;rng=random.Random(2026110700+number);used=set();cases=[]
        hand, expected=HAND[family];assert oracle(family,hand)==expected
        examples=[{'id':'public-business-receipt','kind':'feature','requirement':family+'-business-change','stdin':' '.join(map(str,hand)),'stdout':expected}]
        used.add(examples[0]['stdin'])
        for kind,count in [('regression',20),('feature',45)]:
            for index in range(count):
                while True:
                    values=sample(family,kind,rng);line=' '.join(map(str,values))
                    if line not in used:break
                used.add(line);cases.append({'id':f'{kind}-{index:03d}','kind':kind,'requirement':family+'-'+('legacy-policy' if kind=='regression' else 'business-change'),'stdin':line,'stdout':oracle(family,values)})
        task={'id':task_id,'title':TITLES[family],'domain':'business','cases':cases,'examples':examples}
        files[folder/'task.json']=json.dumps(task,indent=2)+'\n'
        files[folder/'contract.md']='# '+TITLES[family]+'\n\n'+REQUESTS[family]+'\n\nRead `README.md` and the existing module for account context and caller compatibility.\n'
        files[folder/'authoring.json']=json.dumps({'origin':'model-generated synthetic business maintenance excerpt','generator':'author_business_a.py','seed':2026110700+number,'oracle':'evaluator-only Fraction/unit-ledger calculations, distinct from emitted native integer arithmetic','hand_checked_example':{'input':hand,'expected':expected},'baseline_fault':REQUESTS[family],'representation':'plain domain records/helpers versus flattened, compressed expressions/identifiers; not a lexical-only rename','held_out_claim':False},indent=2)+'\n'
        for language in LANGUAGES:
            runner_name,runner=RUNNERS[language];source='solution.'+EXT[language]
            for condition in ['plain','golfed']:
                path=folder/'variants'/language/condition
                meta={'task':task_id,'language':language,'representation':condition,'source':source,'build':BUILD[language],'run':RUN[language],'structure':'business-records-and-helpers' if condition=='plain' else 'flattened-records-compressed-expressions'}
                files[path/'variant.json']=json.dumps(meta,indent=2)+'\n'
                files[path/'starter'/runner_name]=runner
                files[path/'starter/README.md']=public_readme(family)
                for revision in ['starter','reference']:
                    value=freight_source(language,revision,condition) if family=='freight-billing' else basic_source(family,language,revision,condition)
                    if language=='rust':
                        value='#![allow(dead_code, unused_variables, unused_mut, unused_parens)]\n'+value
                    files[path/revision/source]=value
    return files


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    for path,text in emitted_files().items():
        if args.check:
            if not path.exists() or path.read_text()!=text:raise SystemExit('Authored business specimen differs: '+str(path))
        else:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
    print('Business A: five families, 40 language/representation variants, exact generated sources and fixtures')


if __name__=='__main__':main()
