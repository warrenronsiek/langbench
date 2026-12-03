const m=Math.max,n=Math.min,h=(a,b)=>Math.floor((2*a+b)/(2*b));
export function solve(s){let x=s.trim().split(/\s+/).map(Number);let v0=(x[0]-x[1]);let v1=m(0,(x[3]-x[4]));let v2=((x[8]!=0)?m(0,(x[3]-x[4])):0);let v3=m(0,(v0-v2));let v4=h((v3*x[6]),10000);let v5=(((((v0+v4)+x[7])-x[2])-v1)-x[5]);let v6=m(0,v5);let v7=m(0,(-v5));return [(-v1),v3,v4,v6,v7].join(" ")}
