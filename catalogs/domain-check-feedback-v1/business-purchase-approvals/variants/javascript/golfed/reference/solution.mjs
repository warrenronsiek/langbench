const m=Math.max,n=Math.min,h=(a,b)=>Math.floor((2*a+b)/(2*b));
export function solve(s){let x=s.trim().split(/\s+/).map(Number);let v0=(m(0,(x[0]-x[1]))+x[2]);let v1=h((v0*x[3]),10000);let v2=h((v1*x[4]),10000);let v3=((v0+v1)-v2);let v4=m(0,((v0+v1)-x[5]));let v5=m(0,((x[5]-v0)-v1));let v6=v3;let v7=((v6<=x[7])?0:((v6<=x[8])?1:2));let v8=((v6<=x[6])?1:0);return [v3,v2,v4,v5,v7,v8].join(" ")}
