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
        ArrayList<Integer> admitted = new ArrayList<>();
        StringJoiner answers = new StringJoiner(" ").setEmptyValue("EMPTY");
        for (int operationIndex = 0; operationIndex < operationCount; operationIndex++) {
            int offset = 3 + operationIndex * 3;
            int kind = tokens[offset];
            int timestamp = tokens[offset + 1];
            int amount = tokens[offset + 2];
            if (kind == 0) {
                admitted.add(amount);
            } else {
                int total = 0;
                for (int eventAmount : admitted) {
                    total += eventAmount;
                }
                answers.add(Integer.toString(total));
            }
        }
        return answers.toString();
    }
}
