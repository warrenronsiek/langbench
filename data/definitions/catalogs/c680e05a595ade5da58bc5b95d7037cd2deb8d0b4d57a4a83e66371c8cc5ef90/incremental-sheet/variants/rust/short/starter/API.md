# Visible legacy API map

`solve(line)` consumes `cell_count record_count initial_values...`, then envelopes
`kind payload_length payload...`. It returns the legacy single-space token stream.
Each line resets state. Read the supplied implementation for all behavior.

0 LITERAL: cell value. 1 FORMULA: cell L terms... . 2 EVALUATE: cell.
3 CACHE_SNAPSHOT: empty payload. 4 COMPARE_AND_SET: cell generation literal.
5 DEPENDENCY_AUDIT: empty payload. Unrecognized envelopes are skipped with U kind.
RPN literals are -50..50, cell references100+ID; operators200ADD,201SUB,202MUL,
203DIV,204MIN,205MAX,206CHOOSE,207EQ,208LT,209ABS,210CLAMP.
Status codes and precedence, eager behavior, saturation, cache miss counting,
generation changes, and all output formats are defined by the public source.
The runner is fixed and calls solve once for each input line.
Universal envelope bounds: record kind0..255, payload_length0..115, every payload
integer -1000..1000. Stricter field bounds apply; known payload layouts are exact.
