const m=Math.max,n=Math.min,h=(a,b)=>Math.floor((2*a+b)/(2*b));
export function solve(s){let x=s.trim().split(/\s+/).map(Number);let v0=n(x[2],(x[0]-x[1]));let v1=(x[1]+v0);let v2=(Math.trunc((x[3]/x[0]))*v0);let v3=(Math.trunc((x[4]/x[0]))*v0);let v4=((x[6]!=0)?0:Math.trunc(((v2*x[5])/10000)));let v5=(((x[6]!=0)&&(v0>0))?x[7]:0);let v6=(((v2+v3)-v4)+v5);return [v0,v2,v3,v4,v5,v6].join(" ")}
