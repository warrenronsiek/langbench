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
        int nodeCount = tokens[0];
        int edgeCount = tokens[1];
        boolean[][] edges = new boolean[nodeCount][nodeCount];
        for (int edgeIndex = 0; edgeIndex < edgeCount; edgeIndex++) {
            int before = tokens[2 + edgeIndex * 2];
            int after = tokens[3 + edgeIndex * 2];
            edges[before][after] = true;
        }
        boolean[] completed = new boolean[nodeCount];
        StringJoiner ordering = new StringJoiner(" ").setEmptyValue("EMPTY");
        for (int step = 0; step < nodeCount; step++) {
            int selected = -1;
            for (int candidate = 0; candidate < nodeCount; candidate++) {
                if (completed[candidate]) {
                    continue;
                }
                boolean available = true;
                for (int predecessor = 0; predecessor < nodeCount; predecessor++) {
                    if (edges[predecessor][candidate] && !completed[predecessor]) {
                        available = false;
                    }
                }
                if (available) {
                    selected = candidate;
                    break;
                }
            }
            if (selected < 0) {
                return "CYCLE";
            }
            completed[selected] = true;
            ordering.add(Integer.toString(selected));
        }
        return ordering.toString();
    }
}
