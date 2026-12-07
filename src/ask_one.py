"""Run one or more test questions by id and show the card order and the answer.

Usage: python src/ask_one.py 16
"""
import json
import sys

from ask import ask

with open("tests/test_set.json", encoding="utf-8") as f:
    tests = {q["id"]: q for q in json.load(f)}

for arg in sys.argv[1:]:
    q = tests[int(arg)]
    answer, results = ask(q["question"])
    print(f"#{q['id']}  {q['question']}")
    print("Cards in order:", ", ".join(card["rule"] for card, _ in results))
    print("Answer:", answer)
    print("Needs:", q["must_have"])
    print()