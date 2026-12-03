const m=Math.max,n=Math.min,h=(a,b)=>Math.floor((2*a+b)/(2*b));
export function solve(s){let x=s.trim().split(/\s+/).map(Number);let v0=m(0,(x[0]-x[2]));let v1=m(0,(x[4]-x[6]));let v2=(v1+x[5]);let v3=v1;let v4=n(Math.trunc(((v3*x[8])/10000)),m(0,(v2-x[9])));let v5=n(Math.trunc((n(x[3],v0)/x[7])),v4);let v6=(v5*x[7]);let v7=(v2-v5);let v8=(v0-v6);return [v6,v5,v7,v8,x[1]].join(" ")}
