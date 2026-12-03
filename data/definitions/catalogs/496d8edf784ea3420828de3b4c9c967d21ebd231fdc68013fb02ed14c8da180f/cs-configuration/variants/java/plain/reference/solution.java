import java.util.Arrays;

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
        int keyCount = tokens[0];
        int layerCount = tokens[1];
        String[] values = new String[keyCount];
        Arrays.fill(values, "M");
        int cursor = 2;
        for (int layerIndex = 0; layerIndex < layerCount; layerIndex++) {
            int entryCount = tokens[cursor++];
            for (int entryIndex = 0; entryIndex < entryCount; entryIndex++) {
                int key = tokens[cursor++];
                int kind = tokens[cursor++];
                int value = tokens[cursor++];
                if (kind == 0) {
                    values[key] = Integer.toString(value);
                } else if (kind == 1) {
                    values[key] = "N";
                } else if (kind == 2) {
                    values[key] = "M";
                }
            }
        }
        return String.join(" ", values);
    }
}
