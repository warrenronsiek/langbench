import readline from 'node:readline';
import { solve } from './solution.mjs';
for await (const line of readline.createInterface({input: process.stdin})) {
    console.log(solve(line));
}
