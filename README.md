# AI Developer Case Submission

**Project:** NEET Assist and Hirrx Match  
**Generated:** 2026-11-28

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
