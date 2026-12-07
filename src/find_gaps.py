"""List rule numbers missing from the cards, e.g. C5.2.7 between C5.2.6 and C5.2.8.

Headings that have sub-rules (like C5.2 with C5.2.1 under it) are not counted as missing.
"""
import json
import re
from collections import defaultdict

RULE = re.compile(r"^[A-F]\d+(?:\.\d+)+$")

rules = []
with open("data/chunks.jsonl", encoding="utf-8") as f:
    for line in f:
        rule = json.loads(line)["rule"]
        if RULE.match(rule):
            rules.append(rule)

have = set(rules)
siblings = defaultdict(set)
for rule in have:
    parent, last = rule.rsplit(".", 1)
    siblings[parent].add(int(last))

missing = []
for parent in sorted(siblings):
    for n in range(1, max(siblings[parent]) + 1):
        rule = f"{parent}.{n}"
        has_children = any(r.startswith(rule + ".") for r in have)
        if n not in siblings[parent] and not has_children and rule.count(".") >= 2:
            missing.append(rule)

for rule in missing:
    print(rule)
print(f"\n{len(missing)} rules missing")