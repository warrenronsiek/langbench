export function solve(d){const a=d.trim().split(/\s+/);let b=0;for(let e=1;e<1+Number(a[0])*3;e+=3){const[c,f,g]=a.slice(e,e+3);if(c==="A")b+=Number(g);}return b;}
