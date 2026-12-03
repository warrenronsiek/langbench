export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let active = 0;
    let argument = 0;
    let cursor = 0;
    let key = 0;
    let key_count = 0;
    let kind = 0;
    let operation_count = 0;
    let operation_index = 0;
    let value = 0;
    const committed = Array(8).fill(0);
    const snapshot = Array(8).fill(0);
    key_count = tokens[0];
    operation_count = tokens[1];
    for (key = 0; key < key_count; key++) {
        committed[key] = tokens[(2 + key)];
    }
    active = 0;
    cursor = (2 + key_count);
    for (operation_index = 0; operation_index < operation_count; operation_index++) {
        kind = tokens[cursor];
        argument = tokens[(cursor + 1)];
        value = tokens[(cursor + 2)];
        cursor += 3;
        if (kind == 0) {
            output.push(String("G"));
            if (active == 1) {
                output.push(String(snapshot[argument]));
            }
            else {
                output.push(String(committed[argument]));
            }
        }
        else {
            if (kind == 1) {
                if (active == 1) {
                    snapshot[argument] = value;
                }
                else {
                    committed[argument] = value;
                }
                output.push(String("W"));
            }
            else {
                if (kind == 2) {
                    if (active == 1) {
                        output.push(String("BUSY"));
                    }
                    else {
                        for (key = 0; key < key_count; key++) {
                            snapshot[key] = committed[key];
                        }
                        active = 1;
                        output.push(String("B"));
                    }
                }
                else {
                    if (kind == 3) {
                        if (active == 0) {
                            output.push(String("NONE"));
                        }
                        else {
                            for (key = 0; key < key_count; key++) {
                                committed[key] = snapshot[key];
                            }
                            active = 0;
                            output.push(String("C"));
                        }
                    }
                    else {
                        if (kind == 4) {
                            if (active == 0) {
                                output.push(String("NONE"));
                            }
                            else {
                                active = 0;
                                output.push(String("R"));
                            }
                        }
                        else {
                            if (kind == 7) {
                                committed[argument] = value;
                                output.push(String("W"));
                            }
                            else {
                                output.push(String("NONE"));
                            }
                        }
                    }
                }
            }
        }
    }
    output.push(String("|"));
    for (key = 0; key < key_count; key++) {
        output.push(String(committed[key]));
    }
    return output.join(" ");
}
