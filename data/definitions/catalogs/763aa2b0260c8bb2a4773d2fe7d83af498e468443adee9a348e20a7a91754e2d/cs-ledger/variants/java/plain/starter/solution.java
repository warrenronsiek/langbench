class Solution {
    static String solve(String line) {
        String[] tokens = line.split("\\s+");
        int eventCount = Integer.parseInt(tokens[0]);
        int balance = 0;
        for (int offset = 1; offset < 1 + eventCount * 3; offset += 3) {
            String kind = tokens[offset];
            String eventId = tokens[offset + 1];
            String value = tokens[offset + 2];
            if (kind.equals("A")) {
                balance += Integer.parseInt(value);
            }
        }
        return Integer.toString(balance);
    }
}
