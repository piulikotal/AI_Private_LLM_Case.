
import json
from pathlib import Path

files = [
    "hirrx_match/data/resumes.json",
    "hirrx_match/data/extracted_resumes.json",
    "hirrx_match/data/jobs.json",
    "hirrx_match/results/rankings.json",
]

for filename in files:
    p = Path(filename)
    print("\n" + "=" * 60)
    print(filename)
    print("=" * 60)
    if p.exists():
        data = json.loads(p.read_text(encoding="utf-8"))
        print("Records:", len(data))
        print(json.dumps(data[:2] if isinstance(data, list) else data,
                         indent=2, ensure_ascii=False)[:5000])
    else:
        print("MISSING")

p = Path("hirrx_match/src/create_test_resumes.py")
print("\n" + "=" * 60)
print("EXISTING RESUME GENERATOR")
print("=" * 60)
if p.exists():
    print(p.read_text(encoding="utf-8")[:12000])
else:
    print("Generator missing")
