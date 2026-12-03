def solve(line):
    tokens = list(map(int, line.split()))
    stock, operation_count = tokens[:2]
    reservations = {}
    receipts = []
    for operation_index in range(operation_count):
        kind, identity, quantity = tokens[2 + operation_index * 3:5 + operation_index * 3]
        receipt = 0
        if kind == 0:
            stock += quantity
            receipt = stock
        elif kind == 1:
            if identity not in reservations:
                receipt = min(stock, quantity)
                stock -= receipt
                reservations[identity] = receipt
        elif kind == 2:
            receipt = reservations.pop(identity, 0)
            stock += receipt
        receipts.append(str(receipt))
    return (" ".join(receipts) or "EMPTY") + " | " + str(stock)
