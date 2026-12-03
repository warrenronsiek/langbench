import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

class Solution {
    static String solve(String line) {
        String[] tokens = line.split("\\s+");
        int eventCount = Integer.parseInt(tokens[0]);
        int balance = 0;
        Set<String> seen = new HashSet<>();
        Map<String, Integer> additions = new HashMap<>();
        Set<String> reversedIds = new HashSet<>();
        for (int offset = 1; offset < 1 + eventCount * 3; offset += 3) {
            String kind = tokens[offset];
            String eventId = tokens[offset + 1];
            String value = tokens[offset + 2];
            if (!seen.add(eventId)) {
                continue;
            }
            if (kind.equals("A")) {
                int amount = Integer.parseInt(value);
                additions.put(eventId, amount);
                balance += amount;
            } else if (additions.containsKey(value) && reversedIds.add(value)) {
                balance -= additions.get(value);
            }
        }
        return Integer.toString(balance);
    }
}
