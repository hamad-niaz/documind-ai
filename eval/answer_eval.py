import json
import time
from pathlib import Path

from app.rag import answer_question

ROOT = Path(__file__).resolve().parent.parent
questions = json.loads((ROOT / "eval" / "test_questions.json").read_text(encoding="utf-8"))

rows = []
for n, q in enumerate(questions, start=1):
    out = answer_question(q["question"], k=5)
    rows.append({
        "question": q["question"],
        "keyword": q["keyword"],
        "answer": out["answer"],
        "label": "",
    })
    print(f"\n[{n}] {q['question']}\n    keyword: {q['keyword']}\n    answer: {out['answer']}")
    time.sleep(2)

(ROOT / "eval" / "answers.json").write_text(
    json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8"
)
print("\nSaved to eval/answers.json")