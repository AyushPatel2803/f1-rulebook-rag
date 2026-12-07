"""Free search test: shows which rules reach the AI for each practice question. No AI calls."""
import json
import sys

from ask import TOP_K, retrieve, rulebook_words, search, split_question

DEPTH = 20  # how far down the normal search we look for a rule

# some answers need rules the test set doesn't list, like the exception that adds the 4th engine
NEEDED_OVERRIDE = {
    16: ["B8.2.2", "B8.2.3"],
}

# the practice questions the app gets wrong, to see which bucket each one is in
WRONG_NOW = [8, 16, 22, 53, 55]


def is_match(card_rule, needed):
    return card_rule == needed or card_rule.startswith(needed + ".")


def first_rank(rules, needed):
    for i, rule in enumerate(rules, start=1):
        if is_match(rule, needed):
            return i
    return None


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "latest"
    with open("tests/test_set.json", encoding="utf-8") as f:
        tests = json.load(f)
    tests = [t for t in tests if t["split"] == "practice" and t["answerable"] and t["expected_rules"]]

    print(f"Search test '{label}': {len(tests)} questions, normal search top {TOP_K}\n")
    rows = []
    for t in tests:
        q = t["question"]
        needed = NEEDED_OVERRIDE.get(t["id"], t["expected_rules"])
        normal = [card["rule"] for card, _ in search(q, k=DEPTH)]
        sent = [card["rule"] for card, _ in retrieve(q)]

        per_rule = {}
        for n in needed:
            per_rule[n] = {"normal_rank": first_rank(normal, n), "sent_rank": first_rank(sent, n)}
        found = [n for n in needed if per_rule[n]["sent_rank"]]
        status = "ALL" if len(found) == len(needed) else ("PARTIAL" if found else "NONE")

        notes = []
        if rulebook_words(q):
            notes.append("word bank")
        if len(split_question(q)) > 1:
            notes.append("split")
        detail = "; ".join(
            f"{n}: {'card ' + str(r['sent_rank']) if r['sent_rank'] else 'NOT SENT'}"
            f" (normal rank {r['normal_rank'] or '>' + str(DEPTH)})"
            for n, r in per_rule.items()
        )
        tail = f"  [{', '.join(notes)}]" if notes else ""
        print(f"  {t['id']:>2}  {status:<8} {len(sent):>2} cards  {detail}{tail}")
        rows.append({"id": t["id"], "category": t["category"], "needed": needed, "status": status,
                     "cards_sent": len(sent), "per_rule": per_rule, "sent_order": sent})

    total = len(rows)
    all_sent = sum(r["status"] == "ALL" for r in rows)
    any_sent = sum(r["status"] != "NONE" for r in rows)
    print(f"\nEvery needed rule sent to the AI: {all_sent}/{total}")
    print(f"At least one needed rule sent:    {any_sent}/{total}")
    print(f"Average cards sent: {sum(r['cards_sent'] for r in rows) / total:.1f}")

    for k in (1, 3, 5, 8):
        hit = sum(all(v["normal_rank"] and v["normal_rank"] <= k for v in r["per_rule"].values()) for r in rows)
        print(f"Normal search, every needed rule in top {k}: {hit}/{total}")

    print("\nBy category (every needed rule sent):")
    for cat in sorted({r["category"] for r in rows}):
        group = [r for r in rows if r["category"] == cat]
        print(f"  {cat:<16} {sum(r['status'] == 'ALL' for r in group)}/{len(group)}")

    problems = [r["id"] for r in rows if r["status"] != "ALL"]
    print(f"\nSearch problem (a needed rule never reached the AI): {problems}")
    print("Your wrong questions:")
    for r in rows:
        if r["id"] in WRONG_NOW:
            bucket = "search is fine, so it's the AI" if r["status"] == "ALL" else "SEARCH problem"
            print(f"  #{r['id']}: {bucket}")

    with open(f"results/search_audit_{label}.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=1)
    print(f"\nSaved results/search_audit_{label}.json")


if __name__ == "__main__":
    main()