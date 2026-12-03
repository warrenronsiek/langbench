"""Evaluator-only synthetic business maintenance data, separate from solver context."""

import argparse
import json
import random
import runpy
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SHARED = runpy.run_path(str(ROOT / "author_business_a.py"))
LANGUAGES = ("python", "javascript", "rust", "c")
FIELDS = {
    "purchase-approvals": "merchandise_subtotal supplier_discount shipping_charge tax_bps recoverable_tax_bps prepaid_deposit department_budget manager_limit director_limit".split(),
    "loyalty-redemptions": "settled_points pending_points expired_points requested_points eligible_merchandise excluded_charges coupon_credit points_per_cent redemption_cap_bps minimum_cash".split(),
    "warranty-eligibility": "delivery_day transfer_day claim_day base_days extension_days delivery_odometer transfer_odometer claim_odometer base_distance extension_distance transfer_allowed claim_amount deductible".split(),
    "order-release": "open_invoices disputed_invoices posted_credit_memos unapplied_cash pending_payment credit_limit merchandise_charge tax_charge shipping_charge captured_deposit cancelled manual_hold prepaid_account".split(),
    "hotel-stay-charges": "arrival_day reserved_departure actual_departure nightly_rate guaranteed_nights room_discount_bps lodging_tax_bps ancillary_charge deposit_paid".split(),
}
CLASSES = {
    "purchase-approvals": "PurchaseApprovalAccount",
    "loyalty-redemptions": "LoyaltyRedemptionAccount",
    "warranty-eligibility": "TransferredWarrantyClaim",
    "order-release": "CustomerOrderRelease",
    "hotel-stay-charges": "HotelStayFolio",
}
TITLES = {
    "purchase-approvals": "Purchase approval exposure",
    "loyalty-redemptions": "Checkout loyalty reservations",
    "warranty-eligibility": "Transferred vehicle warranty claims",
    "order-release": "Warehouse order credit clearance",
    "hotel-stay-charges": "Actual-stay hotel closing folios",
}
REQUESTS = {
    "purchase-approvals": "Purchasing is routing some prepaid orders to the wrong approver and allowing them against the wrong department budget. Fix approval exposure without changing the supplier cash reconciliation or recoverable-tax policy. Preserve approvals where cash due and booked expense already coincide.",
    "loyalty-redemptions": "Checkout is promising redemption credit that loyalty cannot settle. Correct spendable points and the eligible-basket ceiling, preserving valid redemptions with no pending or expired points and no excluded charges. Keep point-to-cent conversion, the cash minimum and receipt compatibility.",
    "warranty-eligibility": "Dealer transfers appear to restart the customer's warranty. Preserve the original delivery-based calendar and mileage coverage through an allowed transfer, including purchased extensions. Keep ownership eligibility, deductible handling and non-transferred claims unchanged.",
    "order-release": "Warehouse orders are being cleared against payments that finance has not posted. Correct the credit exposure used for release without changing captured-order deposits, dispute treatment or manual holds. Preserve releases when there are no pending payments.",
    "hotel-stay-charges": "Closing folios still charge the reservation's original stay when actual departure changes. Honor the occupied stay and guaranteed-night policy while preserving the room discount, lodging tax, ancillary charges and deposit reconciliation. Unchanged stays must keep their current receipts.",
}
POLICIES = {
    "purchase-approvals": "The purchasing account distinguishes contractual supplier cash from the department's booked expense. Supplier discount reduces merchandise before taxable shipping is added. The account tax rate is applied to that combined contract price with half-up cent rounding. The recoverable share of that tax is separately rounded and is a tax asset, not department expense. Approval and budget policy concern the contract expense after that recovery; a deposit changes only the supplier cash still payable. Routing tier 0 means manager, 1 means director, and 2 means board; a tier's inclusive limit is the maximum booked expense it can authorize. The department budget flag is true only if booked expense fits the available budget. Overpayment becomes supplier credit rather than negative cash due. These are fictional internal account rules, not jurisdictional tax advice.",
    "loyalty-redemptions": "Loyalty separates settled, pending and expired points. Settled points include expired entries still present in the ledger; pending points have not vested. Only unexpired settled points may fund a redemption. A coupon reduces eligible merchandise first. Shipping and other excluded charges remain payable but do not enlarge the merchandise redemption ceiling. The ceiling is a floor-rounded percentage of the remaining eligible merchandise, also constrained by the order's minimum cash payment. A whole cent requires points_per_cent points: fractional-cent point fragments stay in the customer's usable balance instead of being burned. Reserve no more points than requested or usable. The pending balance remains unchanged. Receipt remaining_points means unexpired settled points after this reservation, not a forecast of future points.",
    "warranty-eligibility": "Delivery establishes the warranty's original calendar start and odometer reading. Purchased extension days and distance are added to the original allowances. Ownership transfer is administrative and must not reset either origin. Both the calendar end and the total permitted odometer are inclusive; exceeding either ends coverage. A claim before delivery or below the delivery odometer is ineligible. A recorded transfer also requires the transfer_allowed flag. Remaining days and distance are nonnegative informational balances, even for an ineligible claim. An eligible claim pays only the amount above the customer's deductible; an ineligible claim pays zero. The company policy and synthetic day numbers here are complete; no external warranty law or vehicle-industry convention is needed.",
    "order-release": "Finance measures posted customer exposure. Open invoices include disputed invoices; the disputed portion is set aside for credit clearance. Posted credit memos and unapplied cash then reduce that exposure, floored at zero. A pending payment is a promise, not a posted settlement. Credit headroom is the nonnegative credit limit remaining after posted exposure. The current order needs funding for merchandise, tax and shipping after its own captured deposit. That deposit belongs to this order and is not a general reduction of old customer invoices. Cancelled orders and manually held orders never release. A fully funded order can otherwise release; an unfunded prepaid-account order cannot use credit, while a credit-account order releases if its remaining funding fits headroom. The shortfall receipt compares required order funding with available headroom even when another hold independently prevents release.",
    "hotel-stay-charges": "The reservation carries an inclusive arrival day and exclusive reserved departure. The folio also records the actual exclusive departure; actual occupied nights may be shorter or longer than reserved. Guaranteed nights are a prepaid room commitment, capped at the original reserved stay. Charge the larger of actual occupied nights and that capped guarantee. A room discount applies to the whole charged room line with half-up cent rounding, and lodging tax applies to that discounted room line with the same rounding. Ancillary charges are already assessed separately and are not discounted, prorated or taxed again. Deposits settle the gross folio after these charges; excess deposit is refundable. All rates are fictional configured account policy, with no dependency on real hotel or tax regulations.",
}
OUTPUTS = {
    "purchase-approvals": "booked expense, recoverable tax, supplier cash due, supplier overpayment credit, approval tier, within-department-budget flag",
    "loyalty-redemptions": "points reserved, redemption cents, cash due, remaining usable points, unchanged pending points",
    "warranty-eligibility": "eligible flag, remaining calendar days, remaining covered distance, claim payout",
    "order-release": "posted customer exposure, credit headroom, order funding required, release flag, credit shortfall",
    "hotel-stay-charges": "reserved nights, charged nights, discounted room line, lodging tax, gross folio, cash due, deposit refund",
}
HAND = {
    "purchase-approvals": ([100000, 10000, 5000, 1000, 10000, 50000, 80000, 60000, 120000], "95000 9500 54500 0 1 0"),
    "loyalty-redemptions": ([1000, 500, 200, 900, 10000, 2000, 1000, 10, 1000, 1000], "800 80 10920 0 500"),
    "warranty-eligibility": ([100, 200, 500, 365, 30, 10000, 20000, 30000, 20000, 5000, 1, 100000, 10000], "0 0 5000 0"),
    "order-release": ([50000, 10000, 5000, 5000, 30000, 60000, 40000, 4000, 1000, 10000, 0, 0, 0], "30000 30000 35000 0 5000"),
    "hotel-stay-charges": ([10, 15, 12, 10000, 3, 1000, 1000, 2000, 50000], "5 3 27000 2700 31700 0 18300"),
}


def round_cent(amount):
    quotient, remainder = divmod(amount.numerator, amount.denominator)
    return quotient + (1 if remainder * 2 >= amount.denominator else 0)


def receipt(family, values, policy):
    """Trusted evaluator oracle: rational money and explicit domain eligibility, not native code."""
    legacy = policy == "legacy"
    if family == "purchase-approvals":
        goods, discount, freight, rate, recovery, deposit, budget, manager, director = values
        contract = max(0, goods - discount) + freight
        assessed_tax = round_cent(Fraction(contract * rate, 10000))
        tax_asset = round_cent(Fraction(assessed_tax * recovery, 10000))
        expense = contract + assessed_tax - tax_asset
        unpaid = contract + assessed_tax - deposit
        routed = max(0, unpaid) if legacy else expense
        tier = next((index for index, limit in enumerate([manager, director]) if routed <= limit), 2)
        result = [expense, tax_asset, max(0, unpaid), max(0, -unpaid), tier, int(routed <= budget)]
    elif family == "loyalty-redemptions":
        settled, pending, expired, requested, goods, excluded, coupon, ratio, cap, cash_minimum = values
        valid_points = settled + pending if legacy else max(0, settled - expired)
        eligible = max(0, goods - coupon)
        total = eligible + excluded
        capped_merchandise = total if legacy else eligible
        cent_ceiling = min(capped_merchandise * cap // 10000, max(0, total - cash_minimum))
        covered_cents = min(min(requested, valid_points) // ratio, cent_ceiling)
        reserved = covered_cents * ratio
        result = [reserved, covered_cents, total - covered_cents, valid_points - reserved, pending]
    elif family == "warranty-eligibility":
        delivery, transfer, claim, days, extra_days, original_miles, transfer_miles, claimed_miles, distance, extra_distance, transferable, charge, deductible = values
        start = transfer if legacy and transfer > 0 else delivery
        origin = transfer_miles if legacy and transfer > 0 else original_miles
        calendar_remaining = start + days + extra_days - claim
        distance_remaining = origin + distance + extra_distance - claimed_miles
        permitted_owner = transfer == 0 or transferable == 1
        valid_claim = claim >= delivery and claimed_miles >= original_miles
        covered = permitted_owner and valid_claim and calendar_remaining >= 0 and distance_remaining >= 0
        result = [int(covered), max(0, calendar_remaining), max(0, distance_remaining), max(0, charge - deductible) if covered else 0]
    elif family == "order-release":
        invoices, disputed, credits, cash, promised, ceiling, goods, tax, shipping, deposit, cancelled, hold, prepaid = values
        posted = invoices - disputed - credits - cash
        if legacy:
            posted -= promised
        customer_exposure = max(0, posted)
        available_credit = max(0, ceiling - customer_exposure)
        funding = max(0, goods + tax + shipping - deposit)
        finance_clear = funding == 0 or (prepaid == 0 and funding <= available_credit)
        release = cancelled == 0 and hold == 0 and finance_clear
        result = [customer_exposure, available_credit, funding, int(release), max(0, funding - available_credit)]
    else:
        arrival, reserved_end, actual_end, rate, guarantee, discount, tax_rate, extras, deposit = values
        reservation = reserved_end - arrival
        occupied = reservation if legacy else actual_end - arrival
        billable = max(occupied, min(guarantee, reservation))
        room = round_cent(Fraction(billable * rate * (10000 - discount), 10000))
        tax = round_cent(Fraction(room * tax_rate, 10000))
        invoice = room + tax + extras
        result = [reservation, billable, room, tax, invoice, max(0, invoice - deposit), max(0, deposit - invoice)]
    return " ".join(map(str, result))


def oracle(family, values):
    return receipt(family, values, "corrected")


def algorithm(family, revision):
    steps = {
        "purchase-approvals": [
            ("contract_price", "maximum(0,merchandise_subtotal-supplier_discount)+shipping_charge"),
            ("tax_charge", "half_up(contract_price*tax_bps,10000)"),
            ("recoverable_tax", "half_up(tax_charge*recoverable_tax_bps,10000)"),
            ("booked_expense", "contract_price+tax_charge-recoverable_tax"),
            ("cash_due", "maximum(0,contract_price+tax_charge-prepaid_deposit)"),
            ("supplier_credit", "maximum(0,prepaid_deposit-contract_price-tax_charge)"),
            ("approval_basis", "booked_expense"),
            ("approval_tier", "0 if approval_basis<=manager_limit else (1 if approval_basis<=director_limit else 2)"),
            ("within_budget", "1 if approval_basis<=department_budget else 0"),
        ],
        "loyalty-redemptions": [
            ("usable_points", "maximum(0,settled_points-expired_points)"),
            ("eligible_after_coupon", "maximum(0,eligible_merchandise-coupon_credit)"),
            ("gross_due", "eligible_after_coupon+excluded_charges"),
            ("ceiling_basis", "eligible_after_coupon"),
            ("credit_ceiling", "minimum(ceiling_basis*redemption_cap_bps//10000,maximum(0,gross_due-minimum_cash))"),
            ("redemption_cents", "minimum(minimum(requested_points,usable_points)//points_per_cent,credit_ceiling)"),
            ("points_reserved", "redemption_cents*points_per_cent"),
            ("cash_due", "gross_due-redemption_cents"),
            ("remaining_points", "usable_points-points_reserved"),
        ],
        "warranty-eligibility": [
            ("coverage_origin_day", "delivery_day"),
            ("coverage_origin_odometer", "delivery_odometer"),
            ("coverage_end_day", "coverage_origin_day+base_days+extension_days"),
            ("maximum_odometer", "coverage_origin_odometer+base_distance+extension_distance"),
            ("permitted_transfer", "1 if transfer_day==0 or transfer_allowed==1 else 0"),
            ("eligible", "1 if claim_day>=delivery_day and claim_day<=coverage_end_day and claim_odometer>=delivery_odometer and claim_odometer<=maximum_odometer and permitted_transfer else 0"),
            ("remaining_days", "maximum(0,coverage_end_day-claim_day)"),
            ("remaining_distance", "maximum(0,maximum_odometer-claim_odometer)"),
            ("payout", "maximum(0,claim_amount-deductible) if eligible else 0"),
        ],
        "order-release": [
            ("posted_exposure", "maximum(0,open_invoices-disputed_invoices-posted_credit_memos-unapplied_cash)"),
            ("credit_headroom", "maximum(0,credit_limit-posted_exposure)"),
            ("order_funding", "maximum(0,merchandise_charge+tax_charge+shipping_charge-captured_deposit)"),
            ("finance_clear", "1 if order_funding==0 or (prepaid_account==0 and order_funding<=credit_headroom) else 0"),
            ("release", "1 if cancelled==0 and manual_hold==0 and finance_clear else 0"),
            ("shortfall", "maximum(0,order_funding-credit_headroom)"),
        ],
        "hotel-stay-charges": [
            ("reserved_nights", "reserved_departure-arrival_day"),
            ("occupied_nights", "actual_departure-arrival_day"),
            ("charged_nights", "maximum(occupied_nights,minimum(guaranteed_nights,reserved_nights))"),
            ("room_charge", "half_up(charged_nights*nightly_rate*(10000-room_discount_bps),10000)"),
            ("lodging_tax", "half_up(room_charge*lodging_tax_bps,10000)"),
            ("gross_folio", "room_charge+lodging_tax+ancillary_charge"),
            ("cash_due", "maximum(0,gross_folio-deposit_paid)"),
            ("deposit_refund", "maximum(0,deposit_paid-gross_folio)"),
        ],
    }[family]
    if revision == "starter":
        replacements = {
            "purchase-approvals": {"approval_basis": "cash_due"},
            "loyalty-redemptions": {"usable_points": "settled_points+pending_points", "ceiling_basis": "gross_due"},
            "warranty-eligibility": {"coverage_origin_day": "transfer_day if transfer_day>0 else delivery_day", "coverage_origin_odometer": "transfer_odometer if transfer_day>0 else delivery_odometer"},
            "order-release": {"posted_exposure": "maximum(0,open_invoices-disputed_invoices-posted_credit_memos-unapplied_cash-pending_payment)"},
            "hotel-stay-charges": {"occupied_nights": "reserved_nights"},
        }[family]
        steps = [(name, replacements.get(name, expression)) for name, expression in steps]
    return steps


RETURNS = {
    "purchase-approvals": "booked_expense recoverable_tax cash_due supplier_credit approval_tier within_budget".split(),
    "loyalty-redemptions": "points_reserved redemption_cents cash_due remaining_points pending_points".split(),
    "warranty-eligibility": "eligible remaining_days remaining_distance payout".split(),
    "order-release": "posted_exposure credit_headroom order_funding release shortfall".split(),
    "hotel-stay-charges": "reserved_nights charged_nights room_charge lodging_tax gross_folio cash_due deposit_refund".split(),
}


def sample(family, kind, rng):
    regression = kind == "regression"
    if family == "purchase-approvals":
        amount = rng.randint(1000, 300000)
        manager = rng.randint(10000, 150000)
        return [amount, rng.randint(0, amount // 3), rng.randint(0, 10000), rng.choice([0, 500, 1000, 1750]), 0 if regression else rng.choice([0, 5000, 10000]), 0 if regression else rng.randint(1, 300000), rng.randint(10000, 300000), manager, manager + rng.randint(0, 200000)]
    if family == "loyalty-redemptions":
        settled = rng.randint(0, 100000)
        return [settled, 0 if regression else rng.randint(0, 50000), 0 if regression else rng.randint(0, settled), rng.randint(0, 100000), rng.randint(0, 20000), 0 if regression else rng.randint(0, 20000), rng.randint(0, 10000), rng.choice([1, 5, 10, 100]), rng.choice([1000, 2500, 5000, 10000]), rng.randint(0, 10000)]
    if family == "warranty-eligibility":
        delivery = rng.randint(0, 100)
        transfer = 0 if regression else delivery + rng.randint(1, 400)
        original = rng.randint(0, 10000)
        values = [delivery, transfer, max(delivery, transfer) + rng.randint(0, 600), rng.choice([90, 180, 365]), rng.choice([0, 30, 90]), original, original if regression else original + rng.randint(0, 20000), original + rng.randint(0, 60000), rng.choice([10000, 20000, 30000]), rng.choice([0, 5000, 10000]), rng.randint(0, 1), rng.randint(0, 100000), rng.randint(0, 20000)]
        values[7] = max(values[7], values[6])
        return values
    if family == "order-release":
        invoices = rng.randint(0, 100000)
        return [invoices, rng.randint(0, invoices), rng.randint(0, 40000), rng.randint(0, 40000), 0 if regression else rng.randint(1, 80000), rng.randint(0, 150000), rng.randint(0, 80000), rng.randint(0, 10000), rng.randint(0, 10000), rng.randint(0, 80000), rng.randint(0, 1), rng.randint(0, 1), rng.randint(0, 1)]
    arrival = rng.randint(0, 500)
    reserved = arrival + rng.randint(1, 14)
    actual = reserved if regression else arrival + rng.randint(0, 21)
    return [arrival, reserved, actual, rng.randint(1000, 50000), rng.randint(0, 20), rng.choice([0, 500, 1000, 2500]), rng.choice([0, 500, 1000, 1750]), rng.randint(0, 10000), rng.randint(0, 500000)]


def public_readme(family):
    fields = "\n".join(f"{index + 1}. `{name}`" for index, name in enumerate(FIELDS[family]))
    bounds = {
        "purchase-approvals": "All amounts are nonnegative integer cents at most 1,000,000. Supplier discount does not exceed merchandise. Rates are 0..10,000 basis points; director limit is at least manager limit.",
        "loyalty-redemptions": "Points are nonnegative integers at most 1,000,000; expired points do not exceed settled points. Money is integer cents at most 1,000,000; points_per_cent is 1..100, redemption cap is 0..10,000 basis points. Coupons may exceed merchandise.",
        "warranty-eligibility": "Day numbers are 0..10,000, with positive base duration and nonnegative extension. A transfer is zero (none) or later than delivery and no later than claim. Distance readings/allowances are nonnegative integers up to 1,000,000; transferred odometer is at least delivery odometer, and claim odometer is at least the latest recorded odometer. Transfer permission is 0 or 1. Claim/deductible amounts are nonnegative integer cents up to 1,000,000.",
        "order-release": "All monetary fields are nonnegative integer cents up to 1,000,000. Disputed invoices do not exceed open invoices. Cancelled, manual hold and prepaid account are 0/1 flags. Credits, deposits and available cash may exceed the obligations they settle.",
        "hotel-stay-charges": "Day numbers are 0..10,000; reserved departure is after arrival, actual departure is at or after arrival. Reserved and actual stays are at most 30 nights. Guaranteed nights are 0..30. Rates are 0..10,000 basis points and monetary fields are nonnegative integer cents at most 1,000,000.",
    }[family]
    return (
        "# " + TITLES[family] + " — maintained service excerpt\n\n"
        "This synthetic account module is an excerpt of a maintained business service, not a production incident. "
        "Existing callers depend on domain distinctions and receipt fields. The fixed transport only moves records; "
        "it does not decide account policy. The change request names a business symptom rather than prescribing an algorithm.\n\n"
        "## Account policy and domain context\n\n" + POLICIES[family] + "\n\n"
        "## Caller boundary\n\nEach complete input line describes one independent account request with ordered fields:\n\n"
        + fields + "\n\n" + bounds + " All inputs are valid and complete; no state carries between lines. "
        "Preserve the runner and receipt order. Return these space-separated receipt fields: " + OUTPUTS[family]
        + ".\n\nRead the current module together with this account context before changing its policy. "
        "Do not import external industry assumptions: the configured fictional rules here are the applicable business contract.\n"
    )


def emitted_files():
    files = {}
    for number, family in enumerate(FIELDS):
        task_id = "business-" + family
        folder = ROOT / task_id
        rng = random.Random(2026110800 + number)
        hand, expected = HAND[family]
        assert oracle(family, hand) == expected
        examples = [{"id": "public-account-receipt", "kind": "feature", "requirement": family + "-business-change", "stdin": " ".join(map(str, hand)), "stdout": expected}]
        used = {examples[0]["stdin"]}
        cases = []
        for kind, count in [("regression", 20), ("feature", 45)]:
            for index in range(count):
                while True:
                    values = sample(family, kind, rng)
                    line = " ".join(map(str, values))
                    changed = receipt(family, values, "legacy") != oracle(family, values)
                    if line not in used and changed == (kind == "feature"):
                        break
                used.add(line)
                cases.append({"id": f"{kind}-{index:03d}", "kind": kind, "requirement": family + ("-legacy-policy" if kind == "regression" else "-business-change"), "stdin": line, "stdout": oracle(family, values)})
        files[folder / "task.json"] = json.dumps({"id": task_id, "title": TITLES[family], "domain": "business", "cases": cases, "examples": examples}, indent=2) + "\n"
        files[folder / "contract.md"] = "# " + TITLES[family] + "\n\n" + REQUESTS[family] + "\n\nRead `README.md` and the existing module for account policy and caller compatibility.\n"
        files[folder / "authoring.json"] = json.dumps({"origin": "model-generated synthetic business maintenance excerpt", "generator": "author_business_b.py", "shared_renderer": "author_business_a.py:account_source; pure native source emission, not oracle execution", "seed": 2026110800 + number, "oracle": "independent rational-cent and account eligibility calculations; generated native programs never execute on host", "hand_checked_example": {"input": hand, "expected": expected}, "baseline_fault": REQUESTS[family], "representation": "domain records/helpers versus flattened and compressed expressions; not lexical renaming alone", "held_out_claim": False}, indent=2) + "\n"
        for language in LANGUAGES:
            runner_name, runner = SHARED["RUNNERS"][language]
            source = "solution." + SHARED["EXT"][language]
            for condition in ["plain", "golfed"]:
                destination = folder / "variants" / language / condition
                files[destination / "variant.json"] = json.dumps({"task": task_id, "language": language, "representation": condition, "source": source, "build": SHARED["BUILD"][language], "run": SHARED["RUN"][language], "structure": "domain-records" if condition == "plain" else "flattened-compact-expressions"}, indent=2) + "\n"
                files[destination / "starter" / runner_name] = runner
                files[destination / "starter/README.md"] = public_readme(family)
                for revision in ["starter", "reference"]:
                    rendered = SHARED["account_source"](FIELDS[family], CLASSES[family], algorithm(family, revision), RETURNS[family], language, condition)
                    if language == "rust":
                        rendered = "#![allow(dead_code, unused_variables, unused_mut, unused_parens)]\n" + rendered
                    files[destination / revision / source] = rendered
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = emitted_files()
    if args.check:
        changed = [str(path.relative_to(ROOT)) for path, text in files.items() if not path.exists() or path.read_text() != text]
        if changed:
            raise SystemExit("Authored specimen bytes differ: " + ", ".join(changed))
    else:
        for path, text in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
    print(json.dumps({"families": 5, "variants": 40, "files": len(files), "check": args.check}))


if __name__ == "__main__":
    main()
