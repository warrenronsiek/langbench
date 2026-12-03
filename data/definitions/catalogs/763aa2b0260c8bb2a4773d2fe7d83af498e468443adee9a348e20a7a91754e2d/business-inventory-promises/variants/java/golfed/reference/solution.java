import java.util.Arrays;import static java.lang.Math.*;
class Solution{static String solve(String s){long[]x=Arrays.stream(s.strip().split("\\s+")).mapToLong(Long::parseLong).toArray();long v0=((x[7]<=x[8])?x[3]:0),v1=((x[0]-x[1])-x[2]),v2=max(0,(v1+v0)),v3=((x[6]!=0)?min(x[5],v2):((x[5]<=v2)?x[5]:0)),v4=(x[5]-v3),v5=(v2-v3);return (v2)+" "+(v3)+" "+(v4)+" "+(v5);}}
