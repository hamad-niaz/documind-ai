import json
from pathlib import Path

FILE = Path(__file__).resolve().parent / "answers.json"
rows = json.loads(FILE.read_text(encoding="utf-8"))

CHOICES = {"c": "correct", "p": "partial", "h": "hallucinated", "n": "not_found"}

print("c = correct, p = partial, h = hallucinated, n = not_found, s = skip, q = save and quit\n")

for i, row in enumerate(rows, start=1):
    if row["label"]:
        continue
    print(f"[{i}/{len(rows)}] {row['question']}")
    print(f"  keyword: {row['keyword']}")
    print(f"  answer:  {row['answer']}\n")
    while True:
        key = input("label (c/p/h/n/s/q): ").strip().lower()
        if key == "q":
            FILE.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
            print("Saved.")
            raise SystemExit
        if key == "s":
            break
        if key in CHOICES:
            row["label"] = CHOICES[key]
            break
        print("Sirf c, p, h, n, s ya q dabao.")
    print()

FILE.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
print("Done. Saved.")