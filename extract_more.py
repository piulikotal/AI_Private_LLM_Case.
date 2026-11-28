from pathlib import Path
import ast

files = [
    "hirrx_match/src/matcher.py",
    "hirrx_match/src/uploaded_resume_pipeline.py",
    "hirrx_match/src/reranker.py"
]

wanted = {
    "calculate_final_score",
    "check_eligibility",
    "calculate_skill_match",
    "calculate_experience_match",
    "calculate_semantic_similarity"
}

output = []

for filename in files:
    path = Path(filename)
    if not path.exists():
        continue

    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name in wanted:
                output.append(
                    f"\nFILE: {filename}\n"
                    + ast.get_source_segment(source, node)
                )

Path("more_logic.txt").write_text(
    "\n\n".join(output),
    encoding="utf-8"
)

print("Created more_logic.txt")