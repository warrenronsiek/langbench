"""Add Java ports of held CS starters/references, without changing held case bytes.

The plain ports preserve the original algorithms and intentionally incomplete
starter behavior. Golfing mechanically shortens private names, removes layout,
and contracts conservative single-statement control blocks. No specimen runs here.
"""
import argparse
import hashlib
import json
import runpy
import string
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HELD = ROOT.parent / "domain-cross-v1"
BUILD = "javac --release 21 -encoding UTF-8 -d /work/classes Runner.java solution.java"
RUN = "java -XX:+UseSerialGC -Xms16m -Xmx128m -cp /work/classes Runner"
RUNNER = """import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.nio.charset.StandardCharsets;

public class Runner {
    public static void main(String[] args) throws Exception {
        var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        var output = new BufferedWriter(new OutputStreamWriter(System.out, StandardCharsets.UTF_8));
        String line;
        while ((line = input.readLine()) != null) {
            output.write(Solution.solve(line.strip()));
            output.write('\\n');
        }
        output.flush();
    }
}
"""
NUMBERS = r"""    private static int[] numbers(String line) {
        String[] fields = line.split("\\s+");
        int[] tokens = new int[fields.length];
        for (int index = 0; index < fields.length; index++) {
            tokens[index] = Integer.parseInt(fields[index]);
        }
        return tokens;
    }
"""


def module(body, *, imports=(), helper=NUMBERS):
    headers = "".join(f"import java.util.{name};\n" for name in imports)
    method = textwrap.indent(textwrap.dedent(body).strip() + "\n", "        ")
    return (headers + ("\n" if headers else "") + "class Solution {\n" + helper
            + ("\n" if helper else "") + "    static String solve(String line) {\n"
            + method + "    }\n}\n")


def reference(starter, *edits):
    for old, new in edits:
        if starter.count(old) != 1:
            raise ValueError(f"Nonunique reference edit: {old!r}")
        starter = starter.replace(old, new, 1)
    return starter


def cache():
    starter = module('''
        int[] tokens = numbers(line);
        int capacity = tokens[0];
        int ttl = tokens[1];
        int operationCount = tokens[2];
        int[] values = new int[16];
        int[] accessed = new int[16];
        boolean[] active = new boolean[16];
        StringJoiner answers = new StringJoiner(" ").setEmptyValue("EMPTY");
        for (int operationIndex = 0; operationIndex < operationCount; operationIndex++) {
            int offset = 3 + operationIndex * 4;
            int kind = tokens[offset];
            int now = tokens[offset + 1];
            int key = tokens[offset + 2];
            int value = tokens[offset + 3];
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
                accessed[key] = operationIndex;
            } else if (active[key]) {
                answers.add(Integer.toString(values[key]));
                accessed[key] = operationIndex;
            } else {
                answers.add("M");
            }
        }
        return answers.toString();
    ''', imports=("StringJoiner",))
    return starter, reference(starter,
        ("        int[] accessed", "        int[] expiries = new int[16];\n        int[] accessed"),
        ("            if (kind == 0)", """            for (int storedKey = 0; storedKey < 16; storedKey++) {
                if (active[storedKey] && expiries[storedKey] <= now) {
                    active[storedKey] = false;
                }
            }
            if (kind == 0)"""),
        ("                values[key] = value;", "                values[key] = value;\n                expiries[key] = now + ttl;"))


def configuration():
    starter = module('''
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
                }
            }
        }
        return String.join(" ", values);
    ''', imports=("Arrays",))
    return starter, reference(starter, ("                    values[key] = Integer.toString(value);", """                    values[key] = Integer.toString(value);
                } else if (kind == 1) {
                    values[key] = "N";
                } else if (kind == 2) {
                    values[key] = "M";"""))


def expressions():
    parser = """    private static final class Parser {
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
"""
    starter = module('''
        Parser parser = new Parser(line);
        long value = parser.addition();
        if (parser.cursor != line.length()) {
            return "ERROR";
        }
        return Long.toString(value);
    ''', helper=parser)
    return starter, reference(starter,
        ("        private long product() {\n            long value = atom();", """        private long power() {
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
            long value = power();"""),
        ("                value *= atom();", "                value *= power();"),
        ("        if (parser.cursor != line.length()) {\n            return \"ERROR\";\n        }\n", ""))


def intervals():
    starter = module('''
        int[] tokens = numbers(line);
        int count = tokens[0];
        ArrayList<int[]> remaining = new ArrayList<>();
        for (int index = 0; index < count; index++) {
            remaining.add(new int[] {tokens[1 + index * 2], tokens[2 + index * 2]});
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
    ''', imports=("ArrayList",))
    return starter, reference(starter, ("        remaining.sort", """        for (int offset = count * 2 + 2; offset < tokens.length; offset += 2) {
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
        remaining.sort"""))


def inventory():
    starter = module('''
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
                    if (stock >= quantity) {
                        receipt = quantity;
                    }
                    stock -= receipt;
                    reservations.put(identity, receipt);
                }
            }
            receipts.add(Integer.toString(receipt));
        }
        return receipts.toString() + " | " + stock;
    ''', imports=("HashMap", "Map", "StringJoiner"))
    return starter, reference(starter,
        ("                    if (stock >= quantity) {\n                        receipt = quantity;\n                    }", "                    receipt = Math.min(stock, quantity);"),
        ("            }\n            receipts.add", """            } else if (kind == 2) {
                Integer fulfilled = reservations.remove(identity);
                if (fulfilled != null) {
                    receipt = fulfilled;
                    stock += receipt;
                }
            }
            receipts.add"""))


def ledger():
    starter = module(r'''
        String[] tokens = line.split("\\s+");
        int eventCount = Integer.parseInt(tokens[0]);
        int balance = 0;
        for (int offset = 1; offset < 1 + eventCount * 3; offset += 3) {
            String kind = tokens[offset];
            String eventId = tokens[offset + 1];
            String value = tokens[offset + 2];
            if (kind.equals("A")) {
                balance += Integer.parseInt(value);
            }
        }
        return Integer.toString(balance);
    ''', helper="")
    return starter, reference(starter,
        ("class Solution", "import java.util.HashMap;\nimport java.util.HashSet;\nimport java.util.Map;\nimport java.util.Set;\n\nclass Solution"),
        ("        int balance = 0;", """        int balance = 0;
        Set<String> seen = new HashSet<>();
        Map<String, Integer> additions = new HashMap<>();
        Set<String> reversedIds = new HashSet<>();"""),
        ("            if (kind.equals(\"A\")) {\n                balance += Integer.parseInt(value);", """            if (!seen.add(eventId)) {
                continue;
            }
            if (kind.equals("A")) {
                int amount = Integer.parseInt(value);
                additions.put(eventId, amount);
                balance += amount;
            } else if (additions.containsKey(value) && reversedIds.add(value)) {
                balance -= additions.get(value);"""))


def planner():
    starter = module('''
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
                }
            }
            if (selected < 0) {
                return "EMPTY";
            }
            completed[selected] = true;
            ordering.add(Integer.toString(selected));
        }
        return ordering.toString();
    ''', imports=("StringJoiner",))
    return starter, reference(starter,
        ("                    selected = candidate;", "                    selected = candidate;\n                    break;"),
        ('                return "EMPTY";', '                return "CYCLE";'))


def policy():
    starter = module(r'''
        String[] tokens = line.split("\\s+");
        String action = tokens[0];
        String resource = tokens[1];
        int ruleCount = Integer.parseInt(tokens[2]);
        boolean allowed = false;
        for (int offset = 3; offset < 3 + ruleCount * 3; offset += 3) {
            String effect = tokens[offset];
            String ruleAction = tokens[offset + 1];
            String scope = tokens[offset + 2];
            boolean scopeMatches = scope.equals("*") || scope.equals(resource);
            if ((ruleAction.equals("*") || ruleAction.equals(action)) && scopeMatches) {
                if (effect.equals("deny")) {
                    return "0";
                }
                allowed = true;
            }
        }
        if (allowed) {
            return "1";
        }
        return "0";
    ''', helper="")
    return starter, reference(starter, ("            if ((ruleAction", """            if (scope.endsWith("/*")) {
                scopeMatches = resource.startsWith(scope.substring(0, scope.length() - 1));
            }
            if ((ruleAction"""))


def streaming():
    starter = module('''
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
    ''', imports=("ArrayList", "StringJoiner"))
    return starter, reference(starter,
        ("        ArrayList<Integer> admitted", """        int width = tokens[0];
        int lateness = tokens[1];
        int watermark = -1;
        ArrayList<int[]> admitted"""),
        ("                admitted.add(amount);", """                watermark = Math.max(watermark, timestamp);
                if (timestamp >= watermark - lateness) {
                    admitted.add(new int[] {timestamp, amount});
                }"""),
        ("                for (int eventAmount : admitted) {\n                    total += eventAmount;", """                for (int[] event : admitted) {
                    int eventTime = event[0];
                    int eventAmount = event[1];
                    if (timestamp - width < eventTime && eventTime <= timestamp) {
                        total += eventAmount;
                    }"""))


def workflow():
    starter = module('''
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
                states[job] = "failed";
            }
        }
        StringJoiner answers = new StringJoiner(" ");
        for (int job = 0; job < jobCount; job++) {
            answers.add(states[job] + ":" + attempts[job]);
        }
        return answers.toString();
    ''', imports=("Arrays", "StringJoiner"))
    return starter, reference(starter, ('                states[job] = "failed";', """                if (attempts[job] < maxAttempts) {
                    states[job] = "pending";
                } else {
                    states[job] = "failed";
                }
            } else if (kind == 3 && (states[job].equals("pending") || states[job].equals("running"))) {
                states[job] = "cancelled";"""))


FAMILIES = (cache, configuration, expressions, intervals, inventory, ledger, planner, policy, streaming, workflow)
PRIVATE_NAMES = set("""line fields tokens index numbers capacity ttl operationCount values accessed active
answers operationIndex offset kind now key value count oldest storedKey expiries keyCount layerCount
cursor layerIndex entryCount Parser expression atom addition start product power base exponent step
parser remaining left right total boundary interval end begin lower upper pieces stock reservations
receipts identity quantity receipt fulfilled eventCount balance eventId seen additions reversedIds amount
nodeCount edgeCount edges edgeIndex before after completed ordering selected candidate available predecessor
action resource ruleCount allowed effect ruleAction scope scopeMatches admitted timestamp eventAmount width
lateness watermark event eventTime jobCount maxAttempts states attempts eventIndex job""".split())


def golf(source, support):
    tokens = support["native_tokens"](source, "java")
    existing = set(tokens)
    candidates = list(string.ascii_letters) + [a + b for a in string.ascii_lowercase for b in string.ascii_lowercase]
    available = (name for name in candidates if name not in existing and name not in {"do", "if"})
    names = {name: next(available) for name in sorted(PRIVATE_NAMES & existing)}
    renamed = [names.get(token, token) for token in tokens]
    contracted, changes = support["contract_braces"](renamed)
    return support["join_native"](contracted, "java"), len(names), changes


def emitted_files():
    support = runpy.run_path(str(HELD / "author_cs.py"))
    files = {}
    measurements = []
    for family in FAMILIES:
        task = "cs-" + family.__name__
        for name in ("task.json", "contract.md", "authoring.json"):
            if (ROOT / task / name).read_bytes() != (HELD / task / name).read_bytes():
                raise ValueError(f"Held task metadata changed: {task}/{name}")
        pair = dict(zip(("starter", "reference"), family(), strict=True))
        for condition in ("plain", "golfed"):
            folder = ROOT / task / "variants/java" / condition
            variant = {"task": task, "language": "java", "source": "solution.java", "build": BUILD,
                       "run": RUN, "representation": condition,
                       "structure": "explicit-control-flow" if condition == "plain" else "mechanically-golfed-control-flow"}
            files[folder / "variant.json"] = json.dumps(variant, indent=2) + "\n"
            files[folder / "starter/Runner.java"] = RUNNER
            for revision, source in pair.items():
                result, names, contractions = golf(source, support) if condition == "golfed" else (source, 0, 0)
                files[folder / revision / "solution.java"] = result
                if condition == "golfed":
                    measurements.append({"task": task, "revision": revision, "plain_bytes": len(source.encode()),
                                         "golfed_bytes": len(result.encode()), "private_names_shortened": names,
                                         "control_contractions": contractions})
    return files, measurements


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files, measurements = emitted_files()
    for path, value in files.items():
        if args.check:
            if path.read_bytes() != value.encode():
                raise ValueError(f"Generated bytes differ: {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(value.encode())
    print(json.dumps({"families": 10, "variants": 20, "files": len(files), "check": args.check,
                      "frozen_golf_helper_sha256": hashlib.sha256((HELD / "author_cs.py").read_bytes()).hexdigest(),
                      "measurements": measurements}, indent=2))


if __name__ == "__main__":
    main()
