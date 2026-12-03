export function solve(v102) {
    const v0 = v102.split(/\s+/).map(Number);
    const [v86, v87, v85] = v0;
    const v65 = Array(v86).fill("pending"), v66 = Array(v86).fill(0);
    for (let v88 = 0; v88 < v85; v88++) {
        const [v9, v68] = v0.slice(3 + v88 * 2, 5 + v88 * 2);
        if (v9 === 0 && v65[v68] === "pending") {
            v65[v68] = "running"; v66[v68]++;
        } else if (v9 === 1 && v65[v68] === "running") v65[v68] = "succeeded";
        else if (v9 === 2 && v65[v68] === "running") {
            v65[v68] = v66[v68] < v87 ? "pending" : "failed";
        } else if (v9 === 3 && ["pending", "running"].includes(v65[v68])) v65[v68] = "cancelled";
    }
    return v65.map((v69, v68) => v69 + ":" + v66[v68]).join(" ");
}
