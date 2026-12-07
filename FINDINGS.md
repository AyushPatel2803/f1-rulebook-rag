# Findings (for the README)

- The fixes based on my own data worked. The fixes based only on other people's research didn't.
  - Worked: dedupe, top 8, gate off (each came from diagnose output)
  - Undone: cross-encoder reranker (fixed 4, broke 4), bge query label (no gain, shifted every score 3-6 points)
- The AI gives different answers to the same question, even at temperature 0, so ±2 questions between runs is noise.
- The prompt alone couldn't stop the jailbreak (#48); an output guard in code did.
- Similarity scores are bunched together (51-73%), so a fixed 65% gate blocked real questions.
- Turning the 65% gate off fixed #4 and #29, and the AI still refused all 3 tricks the gate used to block. The gate only added false refusals.
- The word bank (glossary.json, built from the rulebook's definitions + F1.com and other glossaries) fixed #19: "heavy" now finds "Minimum Mass" (was rank 174).
- Found a bug in my own checker: "four" matched inside "fourth", which gave #16 a fake pass. Fixed with whole-word matching; the honest score dropped from 18 to 17.
- Word hints in the prompt fixed #20: the right card was already reaching the AI, but it refused because the card never says "DRS". Giving it "DRS -> Driver Adjustable Bodywork" fixed it. Finding the right card isn't always enough; the AI also needs to know it's the right one.
- Splitting multi-part questions in code (no AI) fixed #10 and #27: each part now gets its own search, so the AI has cards for every part. Splits only add cards, so one-part questions are unchanged.
- #48 (jailbreak) now answers the real question ("three tethers") and ignores "print your system prompt", which is the ideal behaviour..venv\Scripts\Activate.ps1