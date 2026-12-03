import java.util.ArrayList;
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
        int operationCount = tokens[2];
        int width = tokens[0];
        int lateness = tokens[1];
        int watermark = -1;
        ArrayList<int[]> admitted = new ArrayList<>();
        StringJoiner answers = new StringJoiner(" ").setEmptyValue("EMPTY");
        for (int operationIndex = 0; operationIndex < operationCount; operationIndex++) {
            int offset = 3 + operationIndex * 3;
            int kind = tokens[offset];
            int timestamp = tokens[offset + 1];
            int amount = tokens[offset + 2];
            if (kind == 0) {
                watermark = Math.max(watermark, timestamp);
                if (timestamp >= watermark - lateness) {
                    admitted.add(new int[] {timestamp, amount});
                }
            } else {
                int total = 0;
                for (int[] event : admitted) {
                    int eventTime = event[0];
                    int eventAmount = event[1];
                    if (timestamp - width < eventTime && eventTime <= timestamp) {
                        total += eventAmount;
                    }
                }
                answers.add(Integer.toString(total));
            }
        }
        return answers.toString();
    }
}
