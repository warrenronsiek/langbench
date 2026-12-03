import {readFileSync} from "node:fs";
import {solve, compile_program, run_ir, solve_control, compile_control, run_control_ir, transport_probe} from "./solution.mjs";

function present(ir, packets) {
    if (ir === "UNSUPPORTED") return ir;
    const outputs = packets.map(packet => run_control_ir(ir, packet));
    for (const output of outputs) {
        if (output === "UNSUPPORTED" || output.startsWith("IR_ERROR ")) return output;
    }
    const normalized = ir.trim().split(/\s+/).map(Number).join(" ");
    if (outputs.length === 1) return "IR " + normalized + " RUN " + outputs[0];
    return "IR " + normalized + " RUN1 " + outputs[0] + " RUN2 " + outputs[1];
}
for (const line of readFileSync(0,"utf8").trim().split("\n")) {
    const split=line.indexOf(" "), mode=line.slice(0,split), rest=line.slice(split+1);
    if(mode==="6") console.log(transport_probe(Number(rest)));
    else if(mode==="0") console.log(solve(rest));
    else if(mode==="1") { const ir=compile_program(rest); console.log(ir==="UNSUPPORTED"?ir:run_ir(ir)); }
    else if(mode==="2") console.log(solve_control(rest));
    else {
        const spans = [...rest.matchAll(/[^ \t\r\n]+/g)];
        const parts = spans.map(span => span[0]);
        let ir, packets;
        if (mode === "4") {
            const count = Number(parts[0]);
            ir = count === 0 ? "" : rest.slice(spans[1].index, spans[count].index + spans[count][0].length);
            packets = [parts.slice(1 + count).join(" ")];
        } else {
            const end = 2 + 5 * Number(parts[0]);
            ir = compile_control(parts.slice(0, end).join(" "));
            const count = Number(parts[end]);
            packets = [parts.slice(end, end + 1 + count).join(" ")];
            if (mode === "5") packets.push(parts.slice(end + 1 + count).join(" "));
        }
        console.log(present(ir, packets));
    }
}
