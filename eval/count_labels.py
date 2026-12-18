import json
from collections import Counter
from pathlib import Path

rows = json.loads((Path(__file__).resolve().parent / "answers.json").read_text(encoding="utf-8"))
print(Counter(r["label"] for r in rows), "out of", len(rows))