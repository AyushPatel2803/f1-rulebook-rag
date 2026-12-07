"""Find which rule cards contain a phrase. Usage: python src/find_text.py "50 ?%" """
import json
import re
import sys

pattern = re.compile(sys.argv[1], re.IGNORECASE)
with open("data/chunks.jsonl", encoding="utf-8") as f:
    for line in f:
        card = json.loads(line)
        found = pattern.search(card["text"])
        if found:
            start = max(0, found.start() - 80)
            print(card["rule"], "|", card["text"][start:found.end() + 80].replace("\n", " "))