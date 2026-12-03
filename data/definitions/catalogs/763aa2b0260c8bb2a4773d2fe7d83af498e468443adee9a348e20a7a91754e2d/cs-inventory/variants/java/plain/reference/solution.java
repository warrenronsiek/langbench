import java.util.HashMap;
import java.util.Map;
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
        int stock = tokens[0];
        int operationCount = tokens[1];
        Map<Integer, Integer> reservations = new HashMap<>();
        StringJoiner receipts = new StringJoiner(" ").setEmptyValue("EMPTY");
        for (int operationIndex = 0; operationIndex < operationCount; operationIndex++) {
            int offset = 2 + operationIndex * 3;
            int kind = tokens[offset];
            int identity = tokens[offset + 1];
            int quantity = tokens[offset + 2];
            int receipt = 0;
            if (kind == 0) {
                stock += quantity;
                receipt = stock;
            } else if (kind == 1) {
                if (!reservations.containsKey(identity)) {
                    receipt = Math.min(stock, quantity);
                    stock -= receipt;
                    reservations.put(identity, receipt);
                }
            } else if (kind == 2) {
                Integer fulfilled = reservations.remove(identity);
                if (fulfilled != null) {
                    receipt = fulfilled;
                    stock += receipt;
                }
            }
            receipts.add(Integer.toString(receipt));
        }
        return receipts.toString() + " | " + stock;
    }
}
