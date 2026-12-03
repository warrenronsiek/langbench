export function solve(line) {
    let cursor = 0;
    function atom() {
        if (line[cursor] === "(") {
            cursor++;
            const value = addition();
            cursor++;
            return value;
        }
        const start = cursor;
        while (cursor < line.length && /[0-9]/.test(line[cursor])) cursor++;
        return Number(line.slice(start, cursor));
    }
    function product() {
        let value = atom();
        while (line[cursor] === "*") { cursor++; value *= atom(); }
        return value;
    }
    function addition() {
        let value = product();
        while (line[cursor] === "+") { cursor++; value += product(); }
        return value;
    }
    const value = addition();
    return cursor === line.length ? String(value) : "ERROR";
}
