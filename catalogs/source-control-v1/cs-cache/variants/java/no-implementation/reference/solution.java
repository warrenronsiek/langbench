import java.util.StringJoiner;

class Solution {
    private static int[] numbers(String line) {
        String[] fields = line.split("\\s+");
        int[] tokens = new int[fields.length];
        for (int index = 0; index < fields.length; index++) {
            tokens[index] = Integer.parseInt(fields[index]);
        }
        return tokens;
    }

    static String solve(String line) {
        int[] tokens = numbers(line);
        int capacity = tokens[0];
        int ttl = tokens[1];
        int operationCount = tokens[2];
        int[] values = new int[16];
        int[] expiries = new int[16];
        int[] accessed = new int[16];
        boolean[] active = new boolean[16];
        StringJoiner answers = new StringJoiner(" ").setEmptyValue("EMPTY");
        for (int operationIndex = 0; operationIndex < operationCount; operationIndex++) {
            int offset = 3 + operationIndex * 4;
            int kind = tokens[offset];
            int now = tokens[offset + 1];
            int key = tokens[offset + 2];
            int value = tokens[offset + 3];
            for (int storedKey = 0; storedKey < 16; storedKey++) {
                if (active[storedKey] && expiries[storedKey] <= now) {
                    active[storedKey] = false;
                }
            }
            if (kind == 0) {
                if (capacity == 0) {
                    continue;
                }
                int count = 0;
                int oldest = -1;
                for (int storedKey = 0; storedKey < 16; storedKey++) {
                    if (active[storedKey]) {
                        count++;
                        if (oldest < 0 || accessed[storedKey] < accessed[oldest]) {
                            oldest = storedKey;
                        }
                    }
                }
                if (!active[key] && count == capacity) {
                    active[oldest] = false;
                }
                active[key] = true;
                values[key] = value;
                expiries[key] = now + ttl;
                accessed[key] = operationIndex;
            } else if (active[key]) {
                answers.add(Integer.toString(values[key]));
                accessed[key] = operationIndex;
            } else {
                answers.add("M");
            }
        }
        return answers.toString();
    }
}
