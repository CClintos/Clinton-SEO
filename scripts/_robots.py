"""RFC 9309 robots.txt evaluation shared by ai_crawler_check.py and crawl_audit.py (standard library only)."""
import re


def parse_robots(text):
    """Return list of groups: {'agents': [lowercase tokens], 'rules': [(allow, pattern)]}. Consecutive User-agent lines share a group."""
    groups, cur, last_was_agent = [], None, False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = (x.strip() for x in line.split(":", 1)); k = k.lower()
        if k == "user-agent":
            if not last_was_agent or cur is None:
                cur = {"agents": [], "rules": []}; groups.append(cur)
            cur["agents"].append(v.lower()); last_was_agent = True
        elif k in ("allow", "disallow"):
            last_was_agent = False
            if cur is not None:
                cur["rules"].append((k == "allow", v))
        else:
            last_was_agent = False
    return groups


def rule_matches(pattern, path):
    if pattern == "":
        return False
    regex = re.escape(pattern).replace(r"\*", ".*")
    if regex.endswith(r"\$"):
        regex = regex[:-2] + "$"
    return re.match(regex, path) is not None


def group_for(groups, token):
    token = token.lower()
    named = [g for g in groups if token in g["agents"]]
    chosen, used = (named, token) if named else ([g for g in groups if "*" in g["agents"]], "*")
    rules = [r for g in chosen for r in g["rules"]]
    return rules, used


def allowed(groups, token, path):
    """Return (allowed, group_used, matching_rule). Longest matching pattern wins; a tie goes to allow."""
    rules, used = group_for(groups, token)
    best = None
    for is_allow, pat in rules:
        if rule_matches(pat, path):
            key = (len(pat.replace("*", "").replace("$", "")), is_allow)
            if best is None or key > best[0]:
                best = (key, is_allow, pat)
    if best is None:
        return True, used, None
    return best[1], used, f"{'Allow' if best[1] else 'Disallow'}: {best[2]}"
