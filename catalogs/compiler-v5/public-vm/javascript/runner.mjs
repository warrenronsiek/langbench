import {readFileSync} from "node:fs";
import {run_ir} from "./vm.mjs";
const lines=readFileSync(0,"utf8").split("\n");
lines.pop();
for(const line of lines)console.log(run_ir(line));
