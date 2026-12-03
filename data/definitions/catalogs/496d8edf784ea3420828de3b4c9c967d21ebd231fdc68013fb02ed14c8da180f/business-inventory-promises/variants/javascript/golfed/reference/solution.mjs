const m=Math.max,n=Math.min,h=(a,b)=>Math.floor((2*a+b)/(2*b));
export function solve(s){let x=s.trim().split(/\s+/).map(Number);let v0=((x[7]<=x[8])?x[3]:0);let v1=((x[0]-x[1])-x[2]);let v2=m(0,(v1+v0));let v3=((x[6]!=0)?n(x[5],v2):((x[5]<=v2)?x[5]:0));let v4=(x[5]-v3);let v5=(v2-v3);return [v2,v3,v4,v5].join(" ")}
