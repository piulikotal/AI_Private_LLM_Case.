
import os
import zipfile

PROJECT_DIR = os.path.abspath(os.path.dirname(__file__))
ZIP_NAME = "AI_Private_LLM_Case_Submission.zip"
ZIP_PATH = os.path.join(PROJECT_DIR, ZIP_NAME)

EXCLUDED_DIRS = {
    "venv",
    ".venv",
    "__pycache__",
    ".git",
    ".pytest_cache",
    ".mypy_cache"
}

EXCLUDED_FILES = {
    ZIP_NAME,
    "create_submission_zip.py",
    "installed_packages.txt"
}

with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk(PROJECT_DIR):
        dirs[:] = [d for d in dirs if d not in EXCLUDED_DIRS]

        for filename in files:
            if filename in EXCLUDED_FILES or filename.endswith(".pyc"):
                continue

            full_path = os.path.join(root, filename)
            relative_path = os.path.relpath(full_path, PROJECT_DIR)

            zipf.write(full_path, relative_path)

print("Submission ZIP created successfully!")
print("Location:", ZIP_PATH)
print("Size: {:.2f} MB".format(os.path.getsize(ZIP_PATH) / (1024 * 1024)))

with zipfile.ZipFile(ZIP_PATH, "r") as zipf:
    print("Files included:", len(zipf.namelist()))
    print("ZIP integrity:", "OK" if zipf.testzip() is None else "ERROR")
