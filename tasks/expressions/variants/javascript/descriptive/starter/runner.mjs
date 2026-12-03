import {readFileSync} from "node:fs";
import {solve} from "./solution.mjs";
for (const line of readFileSync(0, "utf8").trim().split("\n")) console.log(solve(line));
