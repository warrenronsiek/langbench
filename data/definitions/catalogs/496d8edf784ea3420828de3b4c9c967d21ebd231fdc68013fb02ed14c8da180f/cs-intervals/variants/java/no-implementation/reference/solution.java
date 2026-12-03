import java.util.ArrayList;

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
        int count = tokens[0];
        ArrayList<int[]> remaining = new ArrayList<>();
        for (int index = 0; index < count; index++) {
            remaining.add(new int[] {tokens[1 + index * 2], tokens[2 + index * 2]});
        }
        for (int offset = count * 2 + 2; offset < tokens.length; offset += 2) {
            int lower = tokens[offset];
            int upper = tokens[offset + 1];
            ArrayList<int[]> pieces = new ArrayList<>();
            for (int[] interval : remaining) {
                int start = interval[0];
                int end = interval[1];
                if (upper <= start || lower >= end) {
                    pieces.add(interval);
                } else {
                    if (start < lower) {
                        pieces.add(new int[] {start, lower});
                    }
                    if (upper < end) {
                        pieces.add(new int[] {upper, end});
                    }
                }
            }
            remaining = pieces;
        }
        remaining.sort((left, right) -> Integer.compare(left[0], right[0]));
        int total = 0;
        int boundary = -101;
        for (int[] interval : remaining) {
            int start = interval[0];
            int end = interval[1];
            int begin = Math.max(start, boundary);
            if (end > begin) {
                total += end - begin;
            }
            boundary = Math.max(boundary, end);
        }
        return Integer.toString(total);
    }
}
