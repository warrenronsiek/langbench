// Legacy invoice service, amounts in integer cents. Input starts item_count,
// command_count, fixed_coupon, shipping_price, free_shipping_threshold,
// shipping_tax_basis_points, service_basis_points, minimum_service_fee, wallet_credit;
// then each item's quantity, unit_price, discount_basis_points, tax_basis_points;
// then four-field commands kind, command_id, item, amount. Kind 0 quantity, 1 price,
// 2 discount, 3 tax, 4 fixed_coupon edit a draft; 5 quote, 6 commit, 7 void draft,
// 8 full refund of a committed order, 9 inspect. Unsupported kinds are ignored.
// All command IDs are consumed, even ignored commands; a duplicate returns its
// first complete cached receipt, without mutation. Commit freezes original prices
// and tenders. Tax rounds half-even; line discounts and shipping tax round half-up.
// Coupon Hamilton allocation breaks remainder ties by lower item index. Shipping
// is waived at the subtotal threshold; empty/zero-net orders incur no service fee.
// Output is command_count followed by fixed receipts: accepted,state,quote_total,
// wallet,charged_credit,charged_card,refunded_credit,refunded_card,remaining_total,
// original_total, then quantity,quoted_net,quoted_tax,purchased_units,remaining_units,
// remaining_net,remaining_tax for each item. States 0 draft, 1 committed, 2 void, 3 fully
// refunded. Existing runner and receipt format are fixed caller interfaces.
export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let accepted = 0;
    let all_remaining_units = 0;
    let allocation_product = 0;
    let amount = 0;
    let assigned_coupon = 0;
    let charged_card = 0;
    let charged_credit = 0;
    let column = 0;
    let command_count = 0;
    let command_id = 0;
    let command_index = 0;
    let coupon = 0;
    let coupon_used = 0;
    let cursor = 0;
    let discount_product = 0;
    let extra_index = 0;
    let free_shipping_threshold = 0;
    let item = 0;
    let item_count = 0;
    let kind = 0;
    let leftover_coupon = 0;
    let line_index = 0;
    let minimum_service_fee = 0;
    let old_item_units = 0;
    let original_total = 0;
    let quote_total = 0;
    let quoted_service = 0;
    let quoted_shipping = 0;
    let quoted_shipping_tax = 0;
    let quoted_subtotal = 0;
    let quoted_tax_total = 0;
    let receipt_width = 0;
    let refund_amount = 0;
    let refund_card = 0;
    let refund_credit = 0;
    let refund_net = 0;
    let refund_service = 0;
    let refund_tax = 0;
    let refunded_card = 0;
    let refunded_credit = 0;
    let remaining_service = 0;
    let remaining_shipping = 0;
    let remaining_shipping_tax = 0;
    let remaining_total = 0;
    let selected = 0;
    let service_basis = 0;
    let service_rate = 0;
    let shipping_price = 0;
    let shipping_tax_rate = 0;
    let state = 0;
    let tax_fraction = 0;
    let tax_product = 0;
    let tax_whole = 0;
    let total_base = 0;
    let wallet = 0;
    const quantities = Array(6).fill(0);
    const prices = Array(6).fill(0);
    const discounts = Array(6).fill(0);
    const tax_rates = Array(6).fill(0);
    const line_gross = Array(6).fill(0);
    const line_discount = Array(6).fill(0);
    const line_base = Array(6).fill(0);
    const coupon_share = Array(6).fill(0);
    const coupon_remainder = Array(6).fill(0);
    const coupon_extra = Array(6).fill(0);
    const quoted_net = Array(6).fill(0);
    const quoted_tax = Array(6).fill(0);
    const purchased_units = Array(6).fill(0);
    const remaining_units = Array(6).fill(0);
    const remaining_net = Array(6).fill(0);
    const remaining_tax = Array(6).fill(0);
    const seen_commands = Array(128).fill(0);
    const cached_receipts = Array(8192).fill(0);
    const receipt = Array(64).fill(0);
    item_count = tokens[0];
    command_count = tokens[1];
    coupon = tokens[2];
    shipping_price = tokens[3];
    free_shipping_threshold = tokens[4];
    shipping_tax_rate = tokens[5];
    service_rate = tokens[6];
    minimum_service_fee = tokens[7];
    wallet = tokens[8];
    state = 0;
    charged_credit = 0;
    charged_card = 0;
    refunded_credit = 0;
    refunded_card = 0;
    original_total = 0;
    remaining_shipping = 0;
    remaining_shipping_tax = 0;
    remaining_service = 0;
    remaining_total = 0;
    receipt_width = (10 + (item_count * 7));
    cursor = 9;
    for (item = 0; item < item_count; item++) {
        quantities[item] = tokens[cursor];
        prices[item] = tokens[(cursor + 1)];
        discounts[item] = tokens[(cursor + 2)];
        tax_rates[item] = tokens[(cursor + 3)];
        cursor += 4;
    }
    output.push(String(command_count));
    for (command_index = 0; command_index < command_count; command_index++) {
        kind = tokens[cursor];
        command_id = tokens[(cursor + 1)];
        item = tokens[(cursor + 2)];
        amount = tokens[(cursor + 3)];
        cursor += 4;
        if (seen_commands[command_id] != 0) {
            for (column = 0; column < receipt_width; column++) {
                output.push(String(cached_receipts[((command_id * 64) + column)]));
            }
            continue;
        }
        seen_commands[command_id] = 1;
        accepted = 0;
        if (state == 0) {
            if ((kind == 0) && (amount <= 6)) {
                quantities[item] = amount;
                accepted = 1;
            }
            else {
                if ((kind == 1) && (amount <= 20000)) {
                    prices[item] = amount;
                    accepted = 1;
                }
                else {
                    if ((kind == 2) && (amount <= 10000)) {
                        discounts[item] = amount;
                        accepted = 1;
                    }
                    else {
                        if ((kind == 3) && (amount <= 2500)) {
                            tax_rates[item] = amount;
                            accepted = 1;
                        }
                        else {
                            if ((kind == 4) && (amount <= 10000)) {
                                coupon = amount;
                                accepted = 1;
                            }
                        }
                    }
                }
            }
        }
        total_base = 0;
        for (line_index = 0; line_index < item_count; line_index++) {
            line_gross[line_index] = (quantities[line_index] * prices[line_index]);
            discount_product = (line_gross[line_index] * discounts[line_index]);
            line_discount[line_index] = Math.trunc((discount_product + 5000) / 10000);
            line_base[line_index] = (line_gross[line_index] - line_discount[line_index]);
            total_base += line_base[line_index];
        }
        coupon_used = Math.min(coupon, total_base);
        assigned_coupon = 0;
        for (line_index = 0; line_index < item_count; line_index++) {
            coupon_share[line_index] = 0;
            coupon_remainder[line_index] = 0;
            coupon_extra[line_index] = 0;
            if (total_base > 0) {
                allocation_product = (coupon_used * line_base[line_index]);
                coupon_share[line_index] = Math.trunc(allocation_product / total_base);
                coupon_remainder[line_index] = (allocation_product % total_base);
                assigned_coupon += coupon_share[line_index];
            }
        }
        leftover_coupon = (coupon_used - assigned_coupon);
        for (extra_index = 0; extra_index < leftover_coupon; extra_index++) {
            selected = (-1);
            for (line_index = 0; line_index < item_count; line_index++) {
                if ((coupon_extra[line_index] == 0) && (line_base[line_index] > 0)) {
                    if (selected < 0) {
                        selected = line_index;
                    }
                    else {
                        if (coupon_remainder[line_index] > coupon_remainder[selected]) {
                            selected = line_index;
                        }
                    }
                }
            }
            if (selected >= 0) {
                coupon_share[selected] += 1;
                coupon_extra[selected] = 1;
            }
        }
        quoted_subtotal = 0;
        quoted_tax_total = 0;
        for (line_index = 0; line_index < item_count; line_index++) {
            quoted_net[line_index] = (line_base[line_index] - coupon_share[line_index]);
            tax_product = (quoted_net[line_index] * tax_rates[line_index]);
            tax_whole = Math.trunc(tax_product / 10000);
            tax_fraction = (tax_product % 10000);
            quoted_tax[line_index] = tax_whole;
            if (tax_fraction > 5000) {
                quoted_tax[line_index] += 1;
            }
            else {
                if ((tax_fraction == 5000) && ((tax_whole % 2) == 1)) {
                    quoted_tax[line_index] += 1;
                }
            }
            quoted_subtotal += quoted_net[line_index];
            quoted_tax_total += quoted_tax[line_index];
        }
        quoted_shipping = 0;
        if ((quoted_subtotal > 0) && (quoted_subtotal < free_shipping_threshold)) {
            quoted_shipping = shipping_price;
        }
        quoted_shipping_tax = Math.trunc(((quoted_shipping * shipping_tax_rate) + 5000) / 10000);
        service_basis = (((quoted_subtotal + quoted_tax_total) + quoted_shipping) + quoted_shipping_tax);
        quoted_service = 0;
        if (quoted_subtotal > 0) {
            quoted_service = Math.max(minimum_service_fee, Math.trunc(((service_basis * service_rate) + 5000) / 10000));
        }
        quote_total = (service_basis + quoted_service);
        if ((kind == 5) || (kind == 9)) {
            accepted = 1;
        }
        else {
            if ((kind == 6) && (state == 0)) {
                state = 1;
                accepted = 1;
                original_total = quote_total;
                charged_credit = Math.min(wallet, original_total);
                charged_card = (original_total - charged_credit);
                wallet -= charged_credit;
                remaining_total = original_total;
                remaining_shipping = quoted_shipping;
                remaining_shipping_tax = quoted_shipping_tax;
                remaining_service = quoted_service;
                for (line_index = 0; line_index < item_count; line_index++) {
                    purchased_units[line_index] = quantities[line_index];
                    remaining_units[line_index] = quantities[line_index];
                    remaining_net[line_index] = quoted_net[line_index];
                    remaining_tax[line_index] = quoted_tax[line_index];
                }
            }
            else {
                if ((kind == 7) && (state == 0)) {
                    state = 2;
                    accepted = 1;
                }
                else {
                    if ((kind == 8) && (state == 1)) {
                        refund_credit = (charged_credit - refunded_credit);
                        refund_card = (charged_card - refunded_card);
                        wallet += refund_credit;
                        refunded_credit += refund_credit;
                        refunded_card += refund_card;
                        remaining_total = 0;
                        remaining_shipping = 0;
                        remaining_shipping_tax = 0;
                        remaining_service = 0;
                        for (line_index = 0; line_index < item_count; line_index++) {
                            remaining_units[line_index] = 0;
                            remaining_net[line_index] = 0;
                            remaining_tax[line_index] = 0;
                        }
                        state = 3;
                        accepted = 1;
                    }
                    else {
                        if ((kind == 10) && (state == 1) && (amount > 0) && (amount <= remaining_units[item])) {
                            old_item_units = remaining_units[item];
                            all_remaining_units = 0;
                            for (line_index = 0; line_index < item_count; line_index++) {
                                all_remaining_units += remaining_units[line_index];
                            }
                            refund_net = Math.trunc((remaining_net[item] * amount) / old_item_units);
                            refund_tax = Math.trunc((remaining_tax[item] * amount) / old_item_units);
                            refund_service = Math.trunc((remaining_service * amount) / all_remaining_units);
                            remaining_units[item] -= amount;
                            remaining_net[item] -= refund_net;
                            remaining_tax[item] -= refund_tax;
                            remaining_service -= refund_service;
                            refund_amount = ((refund_net + refund_tax) + refund_service);
                            if (all_remaining_units == amount) {
                                refund_amount += (remaining_shipping + remaining_shipping_tax);
                                remaining_shipping = 0;
                                remaining_shipping_tax = 0;
                                state = 3;
                            }
                            refund_credit = Math.min(refund_amount, (charged_credit - refunded_credit));
                            refund_card = (refund_amount - refund_credit);
                            wallet += refund_credit;
                            refunded_credit += refund_credit;
                            refunded_card += refund_card;
                            remaining_total -= refund_amount;
                            accepted = 1;
                        }
                    }
                }
            }
        }
        receipt[0] = accepted;
        receipt[1] = state;
        receipt[2] = quote_total;
        receipt[3] = wallet;
        receipt[4] = charged_credit;
        receipt[5] = charged_card;
        receipt[6] = refunded_credit;
        receipt[7] = refunded_card;
        receipt[8] = remaining_total;
        receipt[9] = original_total;
        for (line_index = 0; line_index < item_count; line_index++) {
            column = (10 + (line_index * 7));
            receipt[column] = quantities[line_index];
            receipt[(column + 1)] = quoted_net[line_index];
            receipt[(column + 2)] = quoted_tax[line_index];
            receipt[(column + 3)] = purchased_units[line_index];
            receipt[(column + 4)] = remaining_units[line_index];
            receipt[(column + 5)] = remaining_net[line_index];
            receipt[(column + 6)] = remaining_tax[line_index];
        }
        for (column = 0; column < receipt_width; column++) {
            cached_receipts[((command_id * 64) + column)] = receipt[column];
            output.push(String(receipt[column]));
        }
    }
    return output.join(" ");
}
