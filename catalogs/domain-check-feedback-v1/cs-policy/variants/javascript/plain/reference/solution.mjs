export function solve(line) {
  const tokens = line.trim().split(/\s+/);
  const [action, resource] = tokens;
  let allowed = false;
  for (let offset = 3; offset < 3 + Number(tokens[2]) * 3; offset += 3) {
    const [effect, ruleAction, scope] = tokens.slice(offset, offset + 3);
    let scopeMatches = scope === "*" || scope === resource;
    if (scope.endsWith("/*")) scopeMatches = resource.startsWith(scope.slice(0, -1));
    if ((ruleAction === "*" || ruleAction === action) && scopeMatches) {
      if (effect === "deny") return 0;
      allowed = true;
    }
  }
  return Number(allowed);
}
