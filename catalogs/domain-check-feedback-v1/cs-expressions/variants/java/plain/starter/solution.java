class Solution {
    private static final class Parser {
        private final String expression;
        private int cursor;

        Parser(String expression) {
            this.expression = expression;
        }

        private long atom() {
            if (expression.charAt(cursor) == '(') {
                cursor++;
                long value = addition();
                cursor++;
                return value;
            }
            int start = cursor;
            while (cursor < expression.length() && expression.charAt(cursor) >= '0' && expression.charAt(cursor) <= '9') {
                cursor++;
            }
            return Long.parseLong(expression.substring(start, cursor));
        }

        private long product() {
            long value = atom();
            while (cursor < expression.length() && expression.charAt(cursor) == '*') {
                cursor++;
                value *= atom();
            }
            return value;
        }

        private long addition() {
            long value = product();
            while (cursor < expression.length() && expression.charAt(cursor) == '+') {
                cursor++;
                value += product();
            }
            return value;
        }
    }

    static String solve(String line) {
        Parser parser = new Parser(line);
        long value = parser.addition();
        if (parser.cursor != line.length()) {
            return "ERROR";
        }
        return Long.toString(value);
    }
}
