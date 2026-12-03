import {readFileSync} from "node:fs";
import {compile_program} from "./solution.mjs";
for (const line of readFileSync(0,"utf8").trim().split("\n")) console.log(compile_program(line));
