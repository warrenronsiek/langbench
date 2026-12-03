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
pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut accepted: i64 = 0;
    let mut all_remaining_units: i64 = 0;
    let mut allocation_product: i64 = 0;
    let mut amount: i64 = 0;
    let mut assigned_coupon: i64 = 0;
    let mut charged_card: i64 = 0;
    let mut charged_credit: i64 = 0;
    let mut column: i64 = 0;
    let mut command_count: i64 = 0;
    let mut command_id: i64 = 0;
    let mut command_index: i64 = 0;
    let mut coupon: i64 = 0;
    let mut coupon_used: i64 = 0;
    let mut cursor: i64 = 0;
    let mut discount_product: i64 = 0;
    let mut extra_index: i64 = 0;
    let mut free_shipping_threshold: i64 = 0;
    let mut item: i64 = 0;
    let mut item_count: i64 = 0;
    let mut kind: i64 = 0;
    let mut leftover_coupon: i64 = 0;
    let mut line_index: i64 = 0;
    let mut minimum_service_fee: i64 = 0;
    let mut old_item_units: i64 = 0;
    let mut original_total: i64 = 0;
    let mut quote_total: i64 = 0;
    let mut quoted_service: i64 = 0;
    let mut quoted_shipping: i64 = 0;
    let mut quoted_shipping_tax: i64 = 0;
    let mut quoted_subtotal: i64 = 0;
    let mut quoted_tax_total: i64 = 0;
    let mut receipt_width: i64 = 0;
    let mut refund_amount: i64 = 0;
    let mut refund_card: i64 = 0;
    let mut refund_credit: i64 = 0;
    let mut refund_net: i64 = 0;
    let mut refund_service: i64 = 0;
    let mut refund_tax: i64 = 0;
    let mut refunded_card: i64 = 0;
    let mut refunded_credit: i64 = 0;
    let mut remaining_service: i64 = 0;
    let mut remaining_shipping: i64 = 0;
    let mut remaining_shipping_tax: i64 = 0;
    let mut remaining_total: i64 = 0;
    let mut selected: i64 = 0;
    let mut service_basis: i64 = 0;
    let mut service_rate: i64 = 0;
    let mut shipping_price: i64 = 0;
    let mut shipping_tax_rate: i64 = 0;
    let mut state: i64 = 0;
    let mut tax_fraction: i64 = 0;
    let mut tax_product: i64 = 0;
    let mut tax_whole: i64 = 0;
    let mut total_base: i64 = 0;
    let mut wallet: i64 = 0;
    let mut quantities: Vec<i64> = vec![0; 6];
    let mut prices: Vec<i64> = vec![0; 6];
    let mut discounts: Vec<i64> = vec![0; 6];
    let mut tax_rates: Vec<i64> = vec![0; 6];
    let mut line_gross: Vec<i64> = vec![0; 6];
    let mut line_discount: Vec<i64> = vec![0; 6];
    let mut line_base: Vec<i64> = vec![0; 6];
    let mut coupon_share: Vec<i64> = vec![0; 6];
    let mut coupon_remainder: Vec<i64> = vec![0; 6];
    let mut coupon_extra: Vec<i64> = vec![0; 6];
    let mut quoted_net: Vec<i64> = vec![0; 6];
    let mut quoted_tax: Vec<i64> = vec![0; 6];
    let mut purchased_units: Vec<i64> = vec![0; 6];
    let mut remaining_units: Vec<i64> = vec![0; 6];
    let mut remaining_net: Vec<i64> = vec![0; 6];
    let mut remaining_tax: Vec<i64> = vec![0; 6];
    let mut seen_commands: Vec<i64> = vec![0; 128];
    let mut cached_receipts: Vec<i64> = vec![0; 8192];
    let mut receipt: Vec<i64> = vec![0; 64];
    item_count = tokens[(0) as usize];
    command_count = tokens[(1) as usize];
    coupon = tokens[(2) as usize];
    shipping_price = tokens[(3) as usize];
    free_shipping_threshold = tokens[(4) as usize];
    shipping_tax_rate = tokens[(5) as usize];
    service_rate = tokens[(6) as usize];
    minimum_service_fee = tokens[(7) as usize];
    wallet = tokens[(8) as usize];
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
    for item in 0..item_count {
        quantities[(item) as usize] = tokens[(cursor) as usize];
        prices[(item) as usize] = tokens[((cursor + 1)) as usize];
        discounts[(item) as usize] = tokens[((cursor + 2)) as usize];
        tax_rates[(item) as usize] = tokens[((cursor + 3)) as usize];
        cursor += 4;
    }
    output.push((command_count).to_string());
    for command_index in 0..command_count {
        kind = tokens[(cursor) as usize];
        command_id = tokens[((cursor + 1)) as usize];
        item = tokens[((cursor + 2)) as usize];
        amount = tokens[((cursor + 3)) as usize];
        cursor += 4;
        if (seen_commands[(command_id) as usize] != 0) {
            for column in 0..receipt_width {
                output.push((cached_receipts[(((command_id * 64) + column)) as usize]).to_string());
            }
            continue;
        }
        seen_commands[(command_id) as usize] = 1;
        accepted = 0;
        if (state == 0) {
            if ((kind == 0) && (amount <= 6)) {
                quantities[(item) as usize] = amount;
                accepted = 1;
            }
            else {
                if ((kind == 1) && (amount <= 20000)) {
                    prices[(item) as usize] = amount;
                    accepted = 1;
                }
                else {
                    if ((kind == 2) && (amount <= 10000)) {
                        discounts[(item) as usize] = amount;
                        accepted = 1;
                    }
                    else {
                        if ((kind == 3) && (amount <= 2500)) {
                            tax_rates[(item) as usize] = amount;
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
        for line_index in 0..item_count {
            line_gross[(line_index) as usize] = (quantities[(line_index) as usize] * prices[(line_index) as usize]);
            discount_product = (line_gross[(line_index) as usize] * discounts[(line_index) as usize]);
            line_discount[(line_index) as usize] = ((discount_product + 5000) / 10000);
            line_base[(line_index) as usize] = (line_gross[(line_index) as usize] - line_discount[(line_index) as usize]);
            total_base += line_base[(line_index) as usize];
        }
        coupon_used = (coupon).min(total_base);
        assigned_coupon = 0;
        for line_index in 0..item_count {
            coupon_share[(line_index) as usize] = 0;
            coupon_remainder[(line_index) as usize] = 0;
            coupon_extra[(line_index) as usize] = 0;
            if (total_base > 0) {
                allocation_product = (coupon_used * line_base[(line_index) as usize]);
                coupon_share[(line_index) as usize] = (allocation_product / total_base);
                coupon_remainder[(line_index) as usize] = (allocation_product % total_base);
                assigned_coupon += coupon_share[(line_index) as usize];
            }
        }
        leftover_coupon = (coupon_used - assigned_coupon);
        for extra_index in 0..leftover_coupon {
            selected = (-1);
            for line_index in 0..item_count {
                if ((coupon_extra[(line_index) as usize] == 0) && (line_base[(line_index) as usize] > 0)) {
                    if (selected < 0) {
                        selected = line_index;
                    }
                    else {
                        if (coupon_remainder[(line_index) as usize] > coupon_remainder[(selected) as usize]) {
                            selected = line_index;
                        }
                    }
                }
            }
            if (selected >= 0) {
                coupon_share[(selected) as usize] += 1;
                coupon_extra[(selected) as usize] = 1;
            }
        }
        quoted_subtotal = 0;
        quoted_tax_total = 0;
        for line_index in 0..item_count {
            quoted_net[(line_index) as usize] = (line_base[(line_index) as usize] - coupon_share[(line_index) as usize]);
            tax_product = (quoted_net[(line_index) as usize] * tax_rates[(line_index) as usize]);
            tax_whole = (tax_product / 10000);
            tax_fraction = (tax_product % 10000);
            quoted_tax[(line_index) as usize] = tax_whole;
            if (tax_fraction > 5000) {
                quoted_tax[(line_index) as usize] += 1;
            }
            else {
                if ((tax_fraction == 5000) && ((tax_whole % 2) == 1)) {
                    quoted_tax[(line_index) as usize] += 1;
                }
            }
            quoted_subtotal += quoted_net[(line_index) as usize];
            quoted_tax_total += quoted_tax[(line_index) as usize];
        }
        quoted_shipping = 0;
        if ((quoted_subtotal > 0) && (quoted_subtotal < free_shipping_threshold)) {
            quoted_shipping = shipping_price;
        }
        quoted_shipping_tax = (((quoted_shipping * shipping_tax_rate) + 5000) / 10000);
        service_basis = (((quoted_subtotal + quoted_tax_total) + quoted_shipping) + quoted_shipping_tax);
        quoted_service = 0;
        if (quoted_subtotal > 0) {
            quoted_service = (minimum_service_fee).max((((service_basis * service_rate) + 5000) / 10000));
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
                charged_credit = (wallet).min(original_total);
                charged_card = (original_total - charged_credit);
                wallet -= charged_credit;
                remaining_total = original_total;
                remaining_shipping = quoted_shipping;
                remaining_shipping_tax = quoted_shipping_tax;
                remaining_service = quoted_service;
                for line_index in 0..item_count {
                    purchased_units[(line_index) as usize] = quantities[(line_index) as usize];
                    remaining_units[(line_index) as usize] = quantities[(line_index) as usize];
                    remaining_net[(line_index) as usize] = quoted_net[(line_index) as usize];
                    remaining_tax[(line_index) as usize] = quoted_tax[(line_index) as usize];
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
                        for line_index in 0..item_count {
                            remaining_units[(line_index) as usize] = 0;
                            remaining_net[(line_index) as usize] = 0;
                            remaining_tax[(line_index) as usize] = 0;
                        }
                        state = 3;
                        accepted = 1;
                    }
                    else {
                        if ((kind == 10) && (state == 1) && (amount > 0) && (amount <= remaining_units[(item) as usize])) {
                            old_item_units = remaining_units[(item) as usize];
                            all_remaining_units = 0;
                            for line_index in 0..item_count {
                                all_remaining_units += remaining_units[(line_index) as usize];
                            }
                            refund_net = ((remaining_net[(item) as usize] * amount) / old_item_units);
                            refund_tax = ((remaining_tax[(item) as usize] * amount) / old_item_units);
                            refund_service = ((remaining_service * amount) / all_remaining_units);
                            remaining_units[(item) as usize] -= amount;
                            remaining_net[(item) as usize] -= refund_net;
                            remaining_tax[(item) as usize] -= refund_tax;
                            remaining_service -= refund_service;
                            refund_amount = ((refund_net + refund_tax) + refund_service);
                            if (all_remaining_units == amount) {
                                refund_amount += (remaining_shipping + remaining_shipping_tax);
                                remaining_shipping = 0;
                                remaining_shipping_tax = 0;
                                state = 3;
                            }
                            refund_credit = (refund_amount).min((charged_credit - refunded_credit));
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
        receipt[(0) as usize] = accepted;
        receipt[(1) as usize] = state;
        receipt[(2) as usize] = quote_total;
        receipt[(3) as usize] = wallet;
        receipt[(4) as usize] = charged_credit;
        receipt[(5) as usize] = charged_card;
        receipt[(6) as usize] = refunded_credit;
        receipt[(7) as usize] = refunded_card;
        receipt[(8) as usize] = remaining_total;
        receipt[(9) as usize] = original_total;
        for line_index in 0..item_count {
            column = (10 + (line_index * 7));
            receipt[(column) as usize] = quantities[(line_index) as usize];
            receipt[((column + 1)) as usize] = quoted_net[(line_index) as usize];
            receipt[((column + 2)) as usize] = quoted_tax[(line_index) as usize];
            receipt[((column + 3)) as usize] = purchased_units[(line_index) as usize];
            receipt[((column + 4)) as usize] = remaining_units[(line_index) as usize];
            receipt[((column + 5)) as usize] = remaining_net[(line_index) as usize];
            receipt[((column + 6)) as usize] = remaining_tax[(line_index) as usize];
        }
        for column in 0..receipt_width {
            cached_receipts[(((command_id * 64) + column)) as usize] = receipt[(column) as usize];
            output.push((receipt[(column) as usize]).to_string());
        }
    }
    output.join(" ")
}
