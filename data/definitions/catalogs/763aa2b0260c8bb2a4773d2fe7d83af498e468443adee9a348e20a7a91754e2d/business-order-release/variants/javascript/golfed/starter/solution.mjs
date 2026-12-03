const m=Math.max,n=Math.min,h=(a,b)=>Math.floor((2*a+b)/(2*b));
export function solve(s){let x=s.trim().split(/\s+/).map(Number);let v0=m(0,((((x[0]-x[1])-x[2])-x[3])-x[4]));let v1=m(0,(x[5]-v0));let v2=m(0,(((x[6]+x[7])+x[8])-x[9]));let v3=(((v2==0)||((x[12]==0)&&(v2<=v1)))?1:0);let v4=(((x[10]==0)&&(x[11]==0)&&(v3!=0))?1:0);let v5=m(0,(v2-v1));return [v0,v1,v2,v4,v5].join(" ")}
