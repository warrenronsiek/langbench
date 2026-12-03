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
    function power() {
        let value = atom();
        if (line[cursor] === "^") {
            cursor++;
            const exponent = power();
            value = value ** exponent;
        }
        return value;
    }
    function product() {
        let value = power();
        while (line[cursor] === "*") { cursor++; value *= power(); }
        return value;
    }
    function addition() {
        let value = product();
        while (line[cursor] === "+") { cursor++; value += product(); }
        return value;
    }
    return String(addition());
}
