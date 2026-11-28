from pathlib import Path
import ast

files = {
    "hirrx_match/src/uploaded_resume_pipeline.py": [
        "calculate_uploaded_match",
        "convert_resume_format",
        "deduplicate_resumes"
    ],
    "hirrx_match/src/reranker.py": [
        "rerank_candidates"
    ]
}

output = []

for filename, function_names in files.items():
    path = Path(filename)

    if not path.exists():
        continue

    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)

    output.append(f"\n{'='*60}\nFILE: {filename}\n")

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name in function_names:
                output.append(ast.get_source_segment(source, node))

Path("scoring_logic.txt").write_text(
    "\n\n".join(output),
    encoding="utf-8"
)

print("Successfully created scoring_logic.txt")