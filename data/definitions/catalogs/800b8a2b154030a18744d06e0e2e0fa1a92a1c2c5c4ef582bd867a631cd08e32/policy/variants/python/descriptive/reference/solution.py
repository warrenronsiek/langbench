def solve(line: str) -> int:
    tokens = line.split()
    action, resource = tokens[:2]
    allowed = False
    for offset in range(3, 3 + int(tokens[2]) * 3, 3):
        effect, rule_action, scope = tokens[offset:offset + 3]
        scope_matches = scope == "*" or scope == resource
        if scope.endswith("/*"):
            scope_matches = resource.startswith(scope[:-1])
        if rule_action in ("*", action) and scope_matches:
            if effect == "deny":
                return 0
            allowed = True
    return int(allowed)
