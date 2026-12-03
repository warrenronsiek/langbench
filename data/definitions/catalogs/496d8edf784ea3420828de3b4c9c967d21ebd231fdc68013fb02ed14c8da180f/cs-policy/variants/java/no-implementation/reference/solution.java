class Solution {
    static String solve(String line) {
        String[] tokens = line.split("\\s+");
        String action = tokens[0];
        String resource = tokens[1];
        int ruleCount = Integer.parseInt(tokens[2]);
        boolean allowed = false;
        for (int offset = 3; offset < 3 + ruleCount * 3; offset += 3) {
            String effect = tokens[offset];
            String ruleAction = tokens[offset + 1];
            String scope = tokens[offset + 2];
            boolean scopeMatches = scope.equals("*") || scope.equals(resource);
            if (scope.endsWith("/*")) {
                scopeMatches = resource.startsWith(scope.substring(0, scope.length() - 1));
            }
            if ((ruleAction.equals("*") || ruleAction.equals(action)) && scopeMatches) {
                if (effect.equals("deny")) {
                    return "0";
                }
                allowed = true;
            }
        }
        if (allowed) {
            return "1";
        }
        return "0";
    }
}
