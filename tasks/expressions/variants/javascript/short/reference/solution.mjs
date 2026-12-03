export function solve(v102) {
    let v4 = 0;
    function v44() {
        if (v102[v4] === "(") {
            v4++;
            const v10 = v43();
            v4++;
            return v10;
        }
        const v39 = v4;
        while (v4 < v102.length && /[0-9]/.test(v102[v4])) v4++;
        return Number(v102.slice(v39, v4));
    }
    function v41() {
        let v10 = v44();
        if (v102[v4] === "^") {
            v4++;
            const v40 = v41();
            v10 = v10 ** v40;
        }
        return v10;
    }
    function v42() {
        let v10 = v41();
        while (v102[v4] === "*") { v4++; v10 *= v41(); }
        return v10;
    }
    function v43() {
        let v10 = v42();
        while (v102[v4] === "+") { v4++; v10 += v42(); }
        return v10;
    }
    return String(v43());
}
