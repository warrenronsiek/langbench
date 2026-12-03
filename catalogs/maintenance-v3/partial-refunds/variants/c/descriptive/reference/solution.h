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
    long long accepted = 0;
    long long all_remaining_units = 0;
    long long allocation_product = 0;
    long long amount = 0;
    long long assigned_coupon = 0;
    long long charged_card = 0;
    long long charged_credit = 0;
    long long column = 0;
    long long command_count = 0;
    long long command_id = 0;
    long long command_index = 0;
    long long coupon = 0;
    long long coupon_used = 0;
    long long cursor = 0;
    long long discount_product = 0;
    long long extra_index = 0;
    long long free_shipping_threshold = 0;
    long long item = 0;
    long long item_count = 0;
    long long kind = 0;
    long long leftover_coupon = 0;
    long long line_index = 0;
    long long minimum_service_fee = 0;
    long long old_item_units = 0;
    long long original_total = 0;
    long long quote_total = 0;
    long long quoted_service = 0;
    long long quoted_shipping = 0;
    long long quoted_shipping_tax = 0;
    long long quoted_subtotal = 0;
    long long quoted_tax_total = 0;
    long long receipt_width = 0;
    long long refund_amount = 0;
    long long refund_card = 0;
    long long refund_credit = 0;
    long long refund_net = 0;
    long long refund_service = 0;
    long long refund_tax = 0;
    long long refunded_card = 0;
    long long refunded_credit = 0;
    long long remaining_service = 0;
    long long remaining_shipping = 0;
    long long remaining_shipping_tax = 0;
    long long remaining_total = 0;
    long long selected = 0;
    long long service_basis = 0;
    long long service_rate = 0;
    long long shipping_price = 0;
    long long shipping_tax_rate = 0;
    long long state = 0;
    long long tax_fraction = 0;
    long long tax_product = 0;
    long long tax_whole = 0;
    long long total_base = 0;
    long long wallet = 0;
    long long quantities[6] = {0};
    long long prices[6] = {0};
    long long discounts[6] = {0};
    long long tax_rates[6] = {0};
    long long line_gross[6] = {0};
    long long line_discount[6] = {0};
    long long line_base[6] = {0};
    long long coupon_share[6] = {0};
    long long coupon_remainder[6] = {0};
    long long coupon_extra[6] = {0};
    long long quoted_net[6] = {0};
    long long quoted_tax[6] = {0};
    long long purchased_units[6] = {0};
    long long remaining_units[6] = {0};
    long long remaining_net[6] = {0};
    long long remaining_tax[6] = {0};
    long long seen_commands[128] = {0};
    long long cached_receipts[8192] = {0};
    long long receipt[64] = {0};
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
    emit_number(command_count);
    for (command_index = 0; command_index < command_count; command_index++) {
        kind = tokens[cursor];
        command_id = tokens[(cursor + 1)];
        item = tokens[(cursor + 2)];
        amount = tokens[(cursor + 3)];
        cursor += 4;
        if (seen_commands[command_id] != 0) {
            for (column = 0; column < receipt_width; column++) {
                emit_number(cached_receipts[((command_id * 64) + column)]);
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
            line_discount[line_index] = ((discount_product + 5000) / 10000);
            line_base[line_index] = (line_gross[line_index] - line_discount[line_index]);
            total_base += line_base[line_index];
        }
        coupon_used = number_min(coupon, total_base);
        assigned_coupon = 0;
        for (line_index = 0; line_index < item_count; line_index++) {
            coupon_share[line_index] = 0;
            coupon_remainder[line_index] = 0;
            coupon_extra[line_index] = 0;
            if (total_base > 0) {
                allocation_product = (coupon_used * line_base[line_index]);
                coupon_share[line_index] = (allocation_product / total_base);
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
            tax_whole = (tax_product / 10000);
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
        quoted_shipping_tax = (((quoted_shipping * shipping_tax_rate) + 5000) / 10000);
        service_basis = (((quoted_subtotal + quoted_tax_total) + quoted_shipping) + quoted_shipping_tax);
        quoted_service = 0;
        if (quoted_subtotal > 0) {
            quoted_service = number_max(minimum_service_fee, (((service_basis * service_rate) + 5000) / 10000));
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
                charged_credit = number_min(wallet, original_total);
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
                            refund_net = ((remaining_net[item] * amount) / old_item_units);
                            refund_tax = ((remaining_tax[item] * amount) / old_item_units);
                            refund_service = ((remaining_service * amount) / all_remaining_units);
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
                            refund_credit = number_min(refund_amount, (charged_credit - refunded_credit));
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
            emit_number(receipt[column]);
        }
    }
    return output;
}
