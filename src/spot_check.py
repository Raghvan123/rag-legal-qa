import json
import random
from pathlib import Path

random.seed(7)  # same pages every run

for f in sorted(Path("data/processed").glob("*.jsonl")):
    records = [json.loads(line) for line in open(f, encoding="utf-8")]
    print("=" * 80)
    print(f"{f.stem}  ({len(records)} pages)")
    for r in random.sample(records[3:], 3):   # skip cover/index pages
        print(f"\n--- PDF page {r['page']} ---")
        print(r["text"][:1200])