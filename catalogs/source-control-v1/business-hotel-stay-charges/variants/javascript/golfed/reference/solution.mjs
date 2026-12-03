const m=Math.max,n=Math.min,h=(a,b)=>Math.floor((2*a+b)/(2*b));
export function solve(s){let x=s.trim().split(/\s+/).map(Number);let v0=(x[1]-x[0]);let v1=(x[2]-x[0]);let v2=m(v1,n(x[4],v0));let v3=h(((v2*x[3])*(10000-x[5])),10000);let v4=h((v3*x[6]),10000);let v5=((v3+v4)+x[7]);let v6=m(0,(v5-x[8]));let v7=m(0,(x[8]-v5));return [v0,v2,v3,v4,v5,v6,v7].join(" ")}
