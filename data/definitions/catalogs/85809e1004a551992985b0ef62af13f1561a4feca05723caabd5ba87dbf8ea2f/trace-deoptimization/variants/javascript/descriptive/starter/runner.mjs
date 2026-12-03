import readline from 'node:readline';
import { solve_extension } from './solution.mjs';
for await (const line of readline.createInterface({input:process.stdin})) {
    console.log(solve_extension(line));
}
