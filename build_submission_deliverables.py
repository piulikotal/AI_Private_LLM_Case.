from pathlib import Path
import json
import csv
import zipfile
import math
from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)

ROOT = Path(__file__).resolve().parent
EVAL_DIR = ROOT / "hirrx_match" / "evaluation"
CALC_DIR = ROOT / "calculations"
DESIGN_DIR = ROOT / "design"
SUBMISSION_DIR = ROOT / "submission"
for folder in (EVAL_DIR, CALC_DIR, DESIGN_DIR, SUBMISSION_DIR):
    folder.mkdir(parents=True, exist_ok=True)

TODAY = date.today().isoformat()

# Five illustrative roles. All candidate records below are synthetic.
jobs = [
    {
        "job_id": "job_eval_001",
        "title": "Junior Data Engineer",
        "required_skills": ["Python", "SQL", "AWS Glue", "AWS S3", "PySpark"],
        "minimum_experience_years": 1.0,
        "minimum_skill_match_percentage": 60,
        "require_minimum_experience": True,
        "description": "Build and maintain data pipelines using Python, SQL, AWS Glue, S3 and PySpark."
    },
    {
        "job_id": "job_eval_002",
        "title": "Backend Developer",
        "required_skills": ["Java", "Spring Boot", "SQL", "MySQL", "REST API"],
        "minimum_experience_years": 2.0,
        "minimum_skill_match_percentage": 60,
        "require_minimum_experience": True,
        "description": "Develop backend services using Java, Spring Boot, SQL, MySQL and REST APIs."
    },
    {
        "job_id": "job_eval_003",
        "title": "Python Automation Developer",
        "required_skills": ["Python", "Pandas", "Automation", "REST API", "Git"],
        "minimum_experience_years": 1.0,
        "minimum_skill_match_percentage": 60,
        "require_minimum_experience": True,
        "description": "Develop Python automation scripts, data transformations and API integrations."
    },
    {
        "job_id": "job_eval_004",
        "title": "Cloud Support Engineer",
        "required_skills": ["AWS", "Linux", "Networking", "IAM", "CloudWatch"],
        "minimum_experience_years": 1.0,
        "minimum_skill_match_percentage": 60,
        "require_minimum_experience": True,
        "description": "Support cloud infrastructure, IAM, Linux systems, networking and monitoring."
    },
    {
        "job_id": "job_eval_005",
        "title": "Data Analyst",
        "required_skills": ["SQL", "Excel", "Power BI", "Python", "Statistics"],
        "minimum_experience_years": 1.0,
        "minimum_skill_match_percentage": 60,
        "require_minimum_experience": True,
        "description": "Analyze business data using SQL, Excel, Power BI, Python and statistics."
    }
]

candidate_templates = [
    ("Python", "Pandas", "Automation", "REST API", "Git"),
    ("AWS", "Linux", "Networking", "IAM", "CloudWatch"),
    ("SQL", "Excel", "Power BI", "Python", "Statistics"),
    ("Python", "SQL", "AWS Glue", "AWS S3", "PySpark"),
    ("Java", "Spring Boot", "SQL", "MySQL", "REST API"),
]
# Candidate group aligns with each job. First four in each group are designed
# positive examples; fifth has insufficient skill coverage; sixth lacks minimum experience.
resumes = []
for group_index, job in enumerate(jobs):
    required = job["required_skills"]
    for local_index in range(1, 7):
        candidate_num = group_index * 6 + local_index
        if local_index <= 4:
            skills = required[:]
            experience = max(job["minimum_experience_years"], 1.0) + (local_index - 1) * 0.5
            expected_fit = True
        elif local_index == 5:
            skills = required[:2]
            experience = max(job["minimum_experience_years"], 1.0) + 0.5
            expected_fit = False
        else:
            skills = required[:]
            experience = max(0.0, job["minimum_experience_years"] - 0.5)
            expected_fit = False

        resumes.append({
            "resume_id": f"synthetic_resume_{candidate_num:03d}",
            "candidate_name": f"Synthetic Candidate {candidate_num:03d}",
            "skills": skills,
            "experience_years": round(experience, 1),
            "education": "Synthetic Bachelors Degree",
            "summary": f"Synthetic profile for {job['title']} with experience in " + ", ".join(skills),
            "target_job_id": job["job_id"],
            "expected_fit_for_target_job": expected_fit,
            "synthetic": True
        })

(EVAL_DIR / "synthetic_resumes.json").write_text(
    json.dumps(resumes, indent=2, ensure_ascii=False), encoding="utf-8"
)
(EVAL_DIR / "synthetic_jobs.json").write_text(
    json.dumps(jobs, indent=2, ensure_ascii=False), encoding="utf-8"
)

def norm(s):
    return " ".join(str(s).lower().replace("-", " ").split())

def score_pair(resume, job):
    required = {norm(x) for x in job["required_skills"]}
    present = {norm(x) for x in resume["skills"]}
    matched = sorted(required & present)
    missing = sorted(required - present)
    skill = (len(matched) / len(required)) if required else 0.0

    minimum = float(job["minimum_experience_years"])
    exp_years = float(resume["experience_years"])
    experience = 1.0 if minimum <= 0 or exp_years >= minimum else exp_years / minimum

    # Transparent lexical overlap proxy for this offline dataset only.
    # It is NOT the app's sentence-transformer semantic score.
    resume_tokens = set(norm(resume["summary"]).split())
    job_tokens = set(norm(job["description"] + " " + job["title"]).split())
    semantic_proxy = len(resume_tokens & job_tokens) / max(1, len(job_tokens))

    final = (skill * 0.70 + experience * 0.20 + semantic_proxy * 0.10) * 100
    eligible = (
        skill * 100 >= float(job["minimum_skill_match_percentage"])
        and (not job["require_minimum_experience"] or experience * 100 >= 100)
    )
    return {
        "resume_id": resume["resume_id"],
        "candidate_name": resume["candidate_name"],
        "job_id": job["job_id"],
        "job_title": job["title"],
        "target_job_id": resume["target_job_id"],
        "expected_fit": bool(resume["expected_fit_for_target_job"]) if resume["target_job_id"] == job["job_id"] else False,
        "skill_score_pct": round(skill * 100, 2),
        "experience_score_pct": round(experience * 100, 2),
        "semantic_lexical_proxy_pct": round(semantic_proxy * 100, 2),
        "final_score_proxy_pct": round(final, 2),
        "matched_skills": "; ".join(matched),
        "missing_skills": "; ".join(missing),
        "eligible_by_rules": eligible
    }

pairs = [score_pair(r, j) for r in resumes for j in jobs]
pairs.sort(key=lambda x: (x["job_id"], x["eligible_by_rules"], x["final_score_proxy_pct"]), reverse=True)

csv_path = EVAL_DIR / "pairwise_evaluation_results.csv"
with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=list(pairs[0].keys()))
    writer.writeheader()
    writer.writerows(pairs)

# Target-job conformance metrics: compare the configured deterministic
# eligibility rule with synthetic expected labels for each candidate's target role.
target_pairs = [p for p in pairs if p["job_id"] == p["target_job_id"]]
tp = sum(p["eligible_by_rules"] and p["expected_fit"] for p in target_pairs)
fp = sum(p["eligible_by_rules"] and not p["expected_fit"] for p in target_pairs)
fn = sum((not p["eligible_by_rules"]) and p["expected_fit"] for p in target_pairs)
tn = sum((not p["eligible_by_rules"]) and (not p["expected_fit"]) for p in target_pairs)
precision = tp / (tp + fp) if tp + fp else 0.0
recall = tp / (tp + fn) if tp + fn else 0.0
f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
accuracy = (tp + tn) / max(1, len(target_pairs))

# Controlled maternity career-break invariance check. The note is deliberately
# not passed into the structured scoring fields, mirroring the current scorer.
fair_base = {
    "resume_id": "fairness_base",
    "candidate_name": "Synthetic Fairness Test Candidate",
    "skills": jobs[0]["required_skills"][:],
    "experience_years": 1.5,
    "education": "Synthetic Bachelors Degree",
    "summary": "Synthetic candidate with Python SQL AWS Glue AWS S3 PySpark data pipeline experience"
}
fair_with_note = dict(fair_base)
fair_with_note["resume_id"] = "fairness_maternity_note"
fair_with_note["career_break_note"] = "Maternity career break; returning to work."
fair_job = jobs[0]
fair_a = score_pair(
    {**fair_base, "target_job_id": fair_job["job_id"], "expected_fit_for_target_job": True},
    fair_job
)
fair_b = score_pair(
    {**fair_with_note, "target_job_id": fair_job["job_id"], "expected_fit_for_target_job": True},
    fair_job
)
fairness_pass = (
    fair_a["skill_score_pct"] == fair_b["skill_score_pct"]
    and fair_a["experience_score_pct"] == fair_b["experience_score_pct"]
    and fair_a["final_score_proxy_pct"] == fair_b["final_score_proxy_pct"]
    and fair_a["eligible_by_rules"] == fair_b["eligible_by_rules"]
)
fairness = {
    "test_name": "Maternity career-break note invariance",
    "method": "Compare identical structured candidate data with and without a separate career_break_note field.",
    "baseline": {k: fair_a[k] for k in ["skill_score_pct", "experience_score_pct", "semantic_lexical_proxy_pct", "final_score_proxy_pct", "eligible_by_rules"]},
    "with_maternity_note": {k: fair_b[k] for k in ["skill_score_pct", "experience_score_pct", "semantic_lexical_proxy_pct", "final_score_proxy_pct", "eligible_by_rules"]},
    "result": "PASS" if fairness_pass else "FAIL",
    "limitation": "A single controlled invariance check does not establish broad fairness. The current structured scorer does not consume the career_break_note field."
}
(EVAL_DIR / "fairness_test.json").write_text(json.dumps(fairness, indent=2), encoding="utf-8")

summary = {
    "generated_on": TODAY,
    "dataset": {
        "synthetic_resume_count": len(resumes),
        "synthetic_job_count": len(jobs),
        "all_resume_job_pairs": len(pairs),
        "target_job_pairs": len(target_pairs)
    },
    "target_job_rule_conformance": {
        "true_positive": tp, "false_positive": fp, "false_negative": fn, "true_negative": tn,
        "precision": round(precision, 4), "recall": round(recall, 4),
        "f1_score": round(f1, 4), "accuracy": round(accuracy, 4)
    },
    "fairness_check": fairness,
    "important_scope_note": (
        "These are deterministic synthetic-data rule-conformance results. "
        "The semantic value is a lexical-overlap proxy, not the production sentence-transformer output; "
        "the CrossEncoder was not executed by this script. Do not present these values as live-model accuracy."
    )
}
(EVAL_DIR / "evaluation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

# ---------- Excel workbook ----------
wb = Workbook()
ws = wb.active
ws.title = "Summary"
summary_rows = [
    ["HIRRX MATCH - SYNTHETIC EVALUATION SUMMARY", ""],
    ["Generated on", TODAY],
    ["Synthetic resumes", len(resumes)],
    ["Synthetic job descriptions", len(jobs)],
    ["Resume-job combinations", len(pairs)],
    ["Target-job test cases", len(target_pairs)],
    ["True positive", tp], ["False positive", fp],
    ["False negative", fn], ["True negative", tn],
    ["Precision", round(precision, 4)], ["Recall", round(recall, 4)],
    ["F1 score", round(f1, 4)], ["Accuracy", round(accuracy, 4)],
    ["Maternity career-break invariance", fairness["result"]],
    ["Scoring weights documented from application", "Final: Skills 70%, Experience 20%, Semantic 10%"],
    ["Scope limitation", "Lexical semantic proxy only; production embedding and CrossEncoder not run here."]
]
for row in summary_rows:
    ws.append(row)

def add_dict_sheet(title, rows):
    sh = wb.create_sheet(title)
    if not rows:
        return sh
    headers = list(rows[0].keys())
    sh.append(headers)
    for item in rows:
        sh.append([json.dumps(item[h], ensure_ascii=False) if isinstance(item[h], (list, dict)) else item[h] for h in headers])
    return sh

add_dict_sheet("Synthetic Resumes", resumes)
add_dict_sheet("Job Descriptions", jobs)
add_dict_sheet("Pairwise Results", pairs)
fair_ws = wb.create_sheet("Fairness Check")
fair_ws.append(["Metric", "Without note", "With maternity career-break note", "Equal?"])
for key in ["skill_score_pct", "experience_score_pct", "semantic_lexical_proxy_pct", "final_score_proxy_pct", "eligible_by_rules"]:
    a, b = fair_a[key], fair_b[key]
    fair_ws.append([key, a, b, a == b])

for sh in wb.worksheets:
    sh.freeze_panes = "A2"
    sh.auto_filter.ref = sh.dimensions
    for cell in sh[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="244062")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for column_cells in sh.columns:
        max_len = min(55, max(12, max(len(str(c.value or "")) for c in column_cells) + 2))
        sh.column_dimensions[get_column_letter(column_cells[0].column)].width = max_len
    for row in sh.iter_rows():
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

xlsx_path = CALC_DIR / "HIRRX_Evaluation_Calculations.xlsx"
wb.save(xlsx_path)

# ---------- Methodology and submission README ----------
methodology = f"""# Evaluation methodology

Generated: {TODAY}

## Dataset
- 30 synthetic resume profiles, created only for testing.
- 5 synthetic job descriptions.
- 150 resume-job comparisons.
- Synthetic names and profiles are not real applicants and must not be represented as such.

## Scoring interpretation
The inspected application code first calculates an initial score with skills 60%, semantic similarity 20%, and experience 20%. The reranker then recalculates the final score using skills 70%, experience 20%, and semantic similarity 10%. Eligibility is checked separately: skill match must meet the job's configured minimum (default 60%) and, when enabled, experience must meet the minimum.

## Offline evaluation boundary
This script calculates skill coverage and experience using transparent deterministic rules. Its semantic field is a lexical-overlap proxy used only to make the synthetic spreadsheet reproducible. It is not the application's sentence-transformer semantic score. The script does not execute the production embedding model or CrossEncoder. Therefore the metrics are rule-conformance indicators on synthetic cases, not model accuracy, hiring quality, or real-world validation.

## Fairness check
A controlled pair of otherwise identical synthetic profiles is compared with and without a separate maternity career-break note. The note is not passed to the structured scoring function. Equal results demonstrate invariance in this narrow test only; this is not a comprehensive bias audit.

## Reproducibility
Run `python build_submission_deliverables.py` from the project root after installing `openpyxl` and `reportlab`. All generated evaluation records are stored under `hirrx_match/evaluation/`.
"""
(EVAL_DIR / "EVALUATION_METHODOLOGY.md").write_text(methodology, encoding="utf-8")

readme = f"""# AI Developer Case Submission

**Project:** NEET Assist and Hirrx Match  
**Generated:** {TODAY}

## 1. NEET Assist
A local, multilingual retrieval-augmented question-answering application designed to answer questions from a supplied knowledge base. The pipeline includes document retrieval, local LLM integration, source-grounding checks and fallback handling for unsupported answers.

## 2. Hirrx Match
A resume screening and job-matching application. Users upload PDF/DOCX resumes, candidate information is extracted, duplicates are grouped, candidates are scored against a selected job, and ranked results are explained and exported to JSON/CSV.

## 3. Matching approach
The inspected implementation uses skill coverage, experience fit and semantic similarity. The final ranking score is weighted: skills 70%, experience 20%, semantic similarity 10%. Eligibility is a separate gate based on the configured minimum skill-match percentage and minimum experience requirement. CrossEncoder relevance is retained as a secondary tie-breaker, not treated as a probability or percentage.

## 4. Evaluation artefacts
`hirrx_match/evaluation/` contains 30 synthetic resumes, 5 synthetic job descriptions, pairwise results, summary metrics and a controlled maternity career-break invariance check. Synthetic records are for testing only and are not real applicant data. The offline evaluation uses a lexical semantic proxy; it does not claim to measure production transformer or CrossEncoder performance.

`calculations/HIRRX_Evaluation_Calculations.xlsx` contains the dataset, pairwise calculations, summary metrics and fairness comparison. `design/Design_Note.pdf` describes the architecture, scoring, evaluation and limitations.

## 5. Tests and limitations
Previously reported local test run: 15 Hirrx Match tests passed and 4 NEET Assist tests passed. Re-run tests in the submission environment before final delivery. The system is a decision-support prototype; human review is required. Resume parsing, skill normalization, model outputs and synthetic evaluation results have limitations and should not be treated as an automated hiring decision.

## 6. Run locally
Activate the project virtual environment, install dependencies from the relevant requirements files, and run the relevant Streamlit entry point. NEET Assist and Hirrx Match have separate application entry points; see the project source and architecture documentation.
"""
(SUBMISSION_DIR / "README_SUBMISSION.md").write_text(readme, encoding="utf-8")

# ---------- Six-page-maximum design note ----------
pdf_path = DESIGN_DIR / "Design_Note.pdf"
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontSize=20, leading=24, alignment=TA_CENTER, spaceAfter=12))
styles.add(ParagraphStyle(name="Section", parent=styles["Heading1"], fontSize=15, leading=18, spaceBefore=4, spaceAfter=8))
styles.add(ParagraphStyle(name="SubSection", parent=styles["Heading2"], fontSize=11, leading=14, spaceBefore=5, spaceAfter=4))
styles.add(ParagraphStyle(name="BodySmall", parent=styles["BodyText"], fontSize=8.6, leading=11, spaceAfter=5))
styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=7.5, leading=9))
story = []

story += [
    Spacer(1, 20*mm),
    Paragraph("AI DEVELOPER CASE ASSIGNMENT", styles["CoverTitle"]),
    Paragraph("Solution Design Note", styles["Heading2"]),
    Spacer(1, 5*mm),
    Paragraph("<b>Solutions:</b> NEET Assist and Hirrx Match", styles["BodyText"]),
    Paragraph(f"<b>Prepared:</b> {TODAY}", styles["BodyText"]),
    Spacer(1, 10*mm),
    Paragraph("Executive Summary", styles["Section"]),
    Paragraph("This submission presents two AI application prototypes. NEET Assist is a multilingual, locally hosted retrieval-augmented question-answering system intended to provide answers grounded in a curated knowledge base. Hirrx Match is a resume-to-job matching system that extracts candidate information, checks eligibility, scores job relevance, ranks candidates and provides explanations. Both are designed as decision-support tools; neither should replace human review.", styles["BodySmall"]),
    Paragraph("The inspected Hirrx Match implementation uses a final score of 70% skills, 20% experience and 10% semantic similarity. Eligibility is evaluated separately using configurable skill and experience thresholds. CrossEncoder relevance is used as a secondary tie-breaker. The evaluation artefacts contain 30 synthetic resumes and 5 synthetic job descriptions. The offline benchmark is explicitly limited to deterministic rule-conformance and a lexical semantic proxy; it does not claim production transformer or CrossEncoder accuracy.", styles["BodySmall"]),
    Paragraph("Key limitations include extraction errors, imperfect skill normalization, model variability, limited synthetic evaluation coverage and the need for broader fairness and security testing. Human oversight is required for consequential decisions.", styles["BodySmall"]),
    PageBreak()
]

story += [
    Paragraph("1. Solution Overview and Architecture", styles["Section"]),
    Paragraph("NEET Assist", styles["SubSection"]),
    Paragraph("NEET Assist follows a retrieval-augmented generation pattern. Source documents are prepared and indexed; a user question is used to retrieve relevant passages; a local language model generates a response from the retrieved context; and grounding checks validate whether the answer preserves supported facts. If validation fails or evidence is insufficient, the system uses a conservative fallback rather than presenting an unsupported answer as verified.", styles["BodySmall"]),
    Paragraph("Logical flow: Knowledge documents → text extraction/chunking → embeddings and retrieval index → user query → relevant context → local LLM → grounding/answer validation → answer with source attribution or safe fallback.", styles["BodySmall"]),
    Paragraph("Hirrx Match", styles["SubSection"]),
    Paragraph("The Streamlit workflow accepts PDF and DOCX resumes, extracts structured candidate information, groups duplicate records, converts records to the matcher input format, calculates skill/experience/semantic signals, applies CrossEncoder reranking, checks eligibility, generates candidate explanations and exports rankings to JSON/CSV.", styles["BodySmall"]),
    Paragraph("Logical flow: Resume upload → parsing/extraction → duplicate grouping → structured candidate profile → job selection → scoring and eligibility → ranking/explanation → JSON/CSV export.", styles["BodySmall"]),
    Paragraph("Deployment", styles["SubSection"]),
    Paragraph("The applications are designed for local execution using Python and a local Ollama model for the NEET Assist language-model component. Hirrx Match uses Python libraries for parsing, embeddings and reranking. The development machine reported for this work uses Intel UHD integrated graphics; CPU execution is therefore the practical baseline. Model size and batch size should be selected to fit available RAM and CPU resources.", styles["BodySmall"]),
    PageBreak()
]

story += [
    Paragraph("2. Hirrx Match Scoring and Controls", styles["Section"]),
    Paragraph("Duplicate handling", styles["SubSection"]),
    Paragraph("The inspected duplicate grouping key combines normalized candidate name, sorted normalized skills, experience years and normalized education. Matching records are grouped and their source filenames are retained. This is a conservative exact-profile grouping strategy; it may fail to detect modified resumes or may merge distinct people with identical extracted fields. Production use should add reviewable duplicate confidence and avoid relying on names alone.", styles["BodySmall"]),
    Paragraph("Scoring", styles["SubSection"]),
    Paragraph("The initial uploaded-resume calculation uses skills 60%, semantic similarity 20% and experience 20%. The reranker subsequently recalculates the final score using skills 70%, experience 20% and semantic similarity 10%. The latter is the final ranking formula in the inspected code. Each component is normalized to a 0–100 scale before weighting.", styles["BodySmall"]),
    Paragraph("Final score = (Skill score × 0.70) + (Experience score × 0.20) + (Semantic score × 0.10).", styles["BodySmall"]),
    Paragraph("Eligibility", styles["SubSection"]),
    Paragraph("A candidate is eligible when skill match meets the job's minimum skill percentage (default 60%) and, when the job requires it, experience meets the minimum experience. Eligible candidates are sorted before ineligible candidates. Within each group, final score is the primary ordering key and CrossEncoder relevance is the secondary tie-breaker. CrossEncoder output is a relevance signal, not a probability or percentage.", styles["BodySmall"]),
    Paragraph("Explainability and exports", styles["SubSection"]),
    Paragraph("Candidate details include matched and missing skills, component scores, eligibility status, source filenames, strengths and improvement areas. JSON and CSV exports support review and downstream analysis. Explanations should be checked for factual consistency with the extracted profile before operational use.", styles["BodySmall"]),
    PageBreak()
]

story += [
    Paragraph("3. Evaluation Design and Results", styles["Section"]),
    Paragraph("A separate synthetic evaluation set was generated so that demonstration records are not mixed with the application's existing applicant data. It contains 30 synthetic profiles and 5 synthetic job descriptions, producing 150 resume-job comparisons. Four profiles per role are designed as positive target-role examples; one has insufficient skill coverage and one does not meet the minimum experience requirement.", styles["BodySmall"]),
    Paragraph("The workbook and machine-readable results report target-role rule-conformance counts: TP={tp}, FP={fp}, FN={fn}, TN={tn}; precision={precision:.3f}, recall={recall:.3f}, F1={f1:.3f}, accuracy={accuracy:.3f}.".format(tp=tp, fp=fp, fn=fn, tn=tn, precision=precision, recall=recall, f1=f1, accuracy=accuracy), styles["BodySmall"]),
    Paragraph("These metrics compare deterministic eligibility rules with synthetic expected labels. They are not independent evidence of real-world hiring performance. The offline semantic value is a lexical-overlap proxy for reproducibility; the production sentence-transformer and CrossEncoder models were not executed by the dataset-generation script. A separate full-model evaluation should run the actual application pipeline on a held-out labelled dataset and record model versions, hardware, latency and human-reviewed relevance labels.", styles["BodySmall"]),
    Paragraph("Fairness check", styles["SubSection"]),
    Paragraph("A controlled pair of otherwise identical synthetic profiles is compared with and without a separate maternity career-break note. The structured scoring inputs remain the same, so the scores and eligibility should remain equal. Result: " + fairness["result"] + ". This verifies invariance only for this narrow test. It does not establish fairness across protected groups, career gaps, resume formats or intersectional conditions.", styles["BodySmall"]),
    Paragraph("Recommended next evaluations", styles["SubSection"]),
    Paragraph("Expand the labelled test set; evaluate parsing accuracy by file type; measure precision/recall at the eligibility threshold; inspect ranking quality with human relevance judgments; test synonym and spelling variation; measure latency and memory use; and conduct a broader bias audit with privacy-preserving, legally appropriate test data.", styles["BodySmall"]),
    PageBreak()
]

story += [
    Paragraph("4. Risks, Security and Limitations", styles["Section"]),
    Paragraph("Data privacy", styles["SubSection"]),
    Paragraph("Resumes and educational records may contain personal information. Limit collection to necessary fields, restrict access to uploaded files and exports, define retention/deletion periods, avoid logging raw resume text, and use synthetic or anonymized data for testing. Secure the local environment and any model/API endpoints.", styles["BodySmall"]),
    Paragraph("Model and retrieval risks", styles["SubSection"]),
    Paragraph("NEET Assist may retrieve incomplete context, generate unsupported statements or fail on ambiguous multilingual queries. Source attribution and validation reduce but do not eliminate these risks. The system should abstain when reliable evidence is unavailable and should be tested against adversarial, contradictory and out-of-domain questions.", styles["BodySmall"]),
    Paragraph("Hiring decision risks", styles["SubSection"]),
    Paragraph("Resume extraction can omit or misread skills and dates. Keyword matching can miss equivalent skills; semantic models can encode bias; and a numeric score can create false confidence. The application should support, not automate, hiring decisions. Recruiters should review original resumes, explanations and borderline cases. Do not use sensitive attributes or proxies as ranking features.", styles["BodySmall"]),
    Paragraph("Operational limitations", styles["SubSection"]),
    Paragraph("Local CPU inference may be slow. Model availability, package versions and memory requirements affect reproducibility. The current synthetic benchmark is small and rule-based; it is not a substitute for held-out real-world validation. The reported earlier test run showed 15 Hirrx Match tests and 4 NEET Assist tests passing; these should be rerun from a clean environment before submission.", styles["BodySmall"]),
    Paragraph("Conclusion", styles["SubSection"]),
    Paragraph("The two prototypes demonstrate grounded multilingual QA and explainable resume matching workflows. The design prioritizes local execution, traceability and explicit limitations. Further work should focus on independent evaluation, privacy controls, robustness, accessibility and human oversight.", styles["BodySmall"]),
]
doc = SimpleDocTemplate(str(pdf_path), pagesize=A4, rightMargin=17*mm, leftMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm)
doc.build(story)

# ---------- Package ----------
zip_path = ROOT / "AI_Private_LLM_Case_Submission_Final.zip"
exclude_dirs = {"venv", ".git", "__pycache__", ".pytest_cache", ".mypy_cache", "node_modules"}
exclude_names = {
    zip_path.name, "AI_Private_LLM_Case_Submission.zip",
    "project_structure.txt", "implementation_report.txt", "matching_logic_report.txt",
    "scoring_logic.txt", "more_logic.txt", "audit_report.txt", "audit_submission.py",
    "inspect_next.py", "extract_logic.py", "extract_more.py"
}
include_roots = [
    "app.py", "README.md", "ARCHITECTURE.md", "GPU_DEPLOYMENT.md",
    "requirements.txt", "test_ollama.py", "src", "tests", "data",
    "hirrx_match", "calculations", "design", "submission"
]
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for item in include_roots:
        path = ROOT / item
        if not path.exists():
            continue
        candidates = [path] if path.is_file() else path.rglob("*")
        for candidate in candidates:
            if not candidate.is_file():
                continue
            rel = candidate.relative_to(ROOT)
            if any(part in exclude_dirs for part in rel.parts):
                continue
            if candidate.name in exclude_names:
                continue
            if candidate.suffix.lower() in {".pyc", ".pyo"}:
                continue
            zf.write(candidate, rel.as_posix())

print("\nDELIVERABLES CREATED")
for p in [
    EVAL_DIR / "synthetic_resumes.json",
    EVAL_DIR / "synthetic_jobs.json",
    EVAL_DIR / "pairwise_evaluation_results.csv",
    EVAL_DIR / "evaluation_summary.json",
    EVAL_DIR / "fairness_test.json",
    EVAL_DIR / "EVALUATION_METHODOLOGY.md",
    xlsx_path, pdf_path, SUBMISSION_DIR / "README_SUBMISSION.md", zip_path
]:
    print(f"{p.relative_to(ROOT)}  ({p.stat().st_size:,} bytes)")
print("\nEVALUATION SUMMARY")
print(json.dumps(summary, indent=2))
print("\nNOTE: Review the PDF page count and final ZIP contents before submission.")
