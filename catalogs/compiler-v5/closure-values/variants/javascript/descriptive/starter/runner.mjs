import {readFileSync} from "node:fs";
import {solve,compile_program} from "./solution.mjs";
import {run_ir} from "./vm.mjs";
for (const line of readFileSync(0,"utf8").trim().split("\n")) {
  const split=line.indexOf(" "), mode=line.slice(0,split), rest=line.slice(split+1);
  if(mode==="0") console.log(solve(rest));
  else { const ir=compile_program(rest); console.log(ir==="UNSUPPORTED"?ir:run_ir(ir)); }
}
