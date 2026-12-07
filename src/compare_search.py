"""Compare two saved search tests. Usage: python src/compare_search.py baseline keywords"""
import json
import sys


def load(label):
    with open(f"results/search_audit_{label}.json", encoding="utf-8") as f:
        return {r["id"]: r for r in json.load(f)}


old, new = load(sys.argv[1]), load(sys.argv[2])
order = {"NONE": 0, "PARTIAL": 1, "ALL": 2}
for qid in old:
    a, b = old[qid]["status"], new[qid]["status"]
    if a != b:
        verdict = "FIXED" if order[b] > order[a] else "BROKE"
        print(f"  #{qid}: {a} -> {b}   {verdict}")


def avg(rows):
    return round(sum(r["cards_sent"] for r in rows.values()) / len(rows), 1)


def full(rows):
    return sum(r["status"] == "ALL" for r in rows.values())


print(f"Every needed rule sent: {full(old)} -> {full(new)}")
print(f"Average cards sent: {avg(old)} -> {avg(new)}")