pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let mut stock = tokens[0];
    let operation_count = tokens[1] as usize;
    let mut reservations: [Option<i64>; 16] = [None; 16];
    let mut receipts = Vec::new();
    for operation_index in 0..operation_count {
        let kind = tokens[2 + operation_index * 3];
        let identity = tokens[3 + operation_index * 3] as usize;
        let quantity = tokens[4 + operation_index * 3];
        let mut receipt = 0;
        if kind == 0 {
            stock += quantity;
            receipt = stock;
        } else if kind == 1 {
            if reservations[identity].is_none() {
                receipt = stock.min(quantity);
                stock -= receipt;
                reservations[identity] = Some(receipt);
            }
        } else if kind == 2 {
            receipt = reservations[identity].take().unwrap_or(0);
            stock += receipt;
        }
        receipts.push(receipt.to_string());
    }
    format!("{} | {}", if receipts.is_empty() { "EMPTY".to_string() } else { receipts.join(" ") }, stock)
}
