import java.util.Arrays;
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
        int jobCount = tokens[0];
        int maxAttempts = tokens[1];
        int eventCount = tokens[2];
        String[] states = new String[jobCount];
        Arrays.fill(states, "pending");
        int[] attempts = new int[jobCount];
        for (int eventIndex = 0; eventIndex < eventCount; eventIndex++) {
            int offset = 3 + eventIndex * 2;
            int kind = tokens[offset];
            int job = tokens[offset + 1];
            if (kind == 0 && states[job].equals("pending")) {
                states[job] = "running";
                attempts[job]++;
            } else if (kind == 1 && states[job].equals("running")) {
                states[job] = "succeeded";
            } else if (kind == 2 && states[job].equals("running")) {
                if (attempts[job] < maxAttempts) {
                    states[job] = "pending";
                } else {
                    states[job] = "failed";
                }
            } else if (kind == 3 && (states[job].equals("pending") || states[job].equals("running"))) {
                states[job] = "cancelled";
            }
        }
        StringJoiner answers = new StringJoiner(" ");
        for (int job = 0; job < jobCount; job++) {
            answers.add(states[job] + ":" + attempts[job]);
        }
        return answers.toString();
    }
}
