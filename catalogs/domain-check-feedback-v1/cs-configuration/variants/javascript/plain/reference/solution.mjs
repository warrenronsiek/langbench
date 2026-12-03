export function solve(line) {
    const tokens = line.split(/\s+/).map(Number);
    const [keyCount, layerCount] = tokens;
    const values = Array(keyCount).fill("M");
    let cursor = 2;
    for (let layerIndex = 0; layerIndex < layerCount; layerIndex++) {
        const entryCount = tokens[cursor++];
        for (let entryIndex = 0; entryIndex < entryCount; entryIndex++) {
            const [key, kind, value] = tokens.slice(cursor, cursor + 3);
            cursor += 3;
            if (kind === 0) values[key] = String(value);
            else if (kind === 1) values[key] = "N";
            else if (kind === 2) values[key] = "M";
        }
    }
    return values.join(" ");
}
