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

        private long power() {
            long base = atom();
            if (cursor < expression.length() && expression.charAt(cursor) == '^') {
                cursor++;
                long exponent = power();
                long value = 1;
                for (long step = 0; step < exponent; step++) {
                    value *= base;
                }
                return value;
            }
            return base;
        }

        private long product() {
            long value = power();
            while (cursor < expression.length() && expression.charAt(cursor) == '*') {
                cursor++;
                value *= power();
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
        return Long.toString(value);
    }
}
