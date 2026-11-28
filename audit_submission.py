
import os
import json
import zipfile
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def heading(text):
    print("\n" + "=" * 65)
    print(text)
    print("=" * 65)

def count_json(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return len(data)
    except Exception as e:
        return f"ERROR: {e}"

heading("1. DATASET COUNTS")

for name in [
    "hirrx_match/data/resumes.json",
    "hirrx_match/data/extracted_resumes.json",
    "hirrx_match/data/jobs.json",
]:
    p = ROOT / name
    print(name, ":", count_json(p) if p.exists() else "MISSING")

heading("2. RESUME FILES")

folder = ROOT / "hirrx_match/data/resume_files"
if folder.exists():
    files = [p for p in folder.rglob("*") if p.is_file()]
    print("Total resume files:", len(files))
    for f in files:
        print(" ", f.name)
else:
    print("Resume folder missing")

heading("3. CALCULATIONS / DESIGN / RESULTS")

for folder_name in ["calculations", "design", "results", "data"]:
    folder = ROOT / folder_name
    print(f"\n{folder_name}:")
    if folder.exists():
        for p in folder.rglob("*"):
            if p.is_file():
                print(" ", p.relative_to(ROOT))
    else:
        print(" MISSING")

heading("4. HIRRX TESTS")
subprocess.run([
    sys.executable, "-m", "unittest",
    "discover", "-s", "hirrx_match/tests", "-v"
], cwd=ROOT)

heading("5. ROOT TESTS")
subprocess.run([
    sys.executable, "-m", "unittest",
    "discover", "-s", "tests", "-v"
], cwd=ROOT)

heading("6. PYTHON SYNTAX")
result = subprocess.run([
    sys.executable, "-m", "compileall", "-q",
    "app.py", "hirrx_match", "src", "tests"
], cwd=ROOT)
print("Syntax check:", "PASS" if result.returncode == 0 else "FAIL")

heading("7. REQUIREMENTS")
p = ROOT / "requirements.txt"
print(p.read_text(encoding="utf-8") if p.exists() else "MISSING")

heading("8. README HEADINGS")
p = ROOT / "README.md"
if p.exists():
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            print(line)
    print("README words:", len(p.read_text(encoding="utf-8").split()))

heading("9. EXISTING ZIP")
p = ROOT / "AI_Private_LLM_Case_Submission.zip"
if p.exists():
    with zipfile.ZipFile(p) as z:
        print("ZIP size:", p.stat().st_size, "bytes")
        print("Files:", len(z.namelist()))
        for name in z.namelist():
            print(" ", name)
else:
    print("ZIP MISSING")

heading("10. AUDIT COMPLETE")
