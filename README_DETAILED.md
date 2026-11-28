# AI Developer Project

## Project Overview

This project contains two AI-powered applications developed using locally hosted language models and machine learning components.

1. **NEET Assist** – A multilingual Retrieval-Augmented Generation (RAG) application for answering questions from college-related documents.
2. **Hirrx Match** – An AI-powered resume screening and job matching application that extracts candidate information, evaluates job compatibility, and ranks candidates.

The applications are designed for local development and can be configured for deployment on a GPU-enabled server.

---

# 1. NEET Assist – Multilingual RAG Application

## Objective

NEET Assist helps users retrieve information from college-related documents and provides grounded answers in English, Hindi, and Bengali.

The application uses document retrieval and a locally hosted LLM to generate answers based on available source documents.

## Technology Stack

- Python
- Streamlit
- Sentence Transformers
- BM25
- Dense Semantic Retrieval
- Reciprocal Rank Fusion (RRF)
- Ollama
- Qwen 2.5 3B
- JSON-based document storage

## Architecture

User Question  
↓  
Language Detection  
↓  
Hybrid Retrieval  
↓  
BM25 + Dense Semantic Search  
↓  
Reciprocal Rank Fusion  
↓  
Relevant Document Selection  
↓  
Ollama LLM  
↓  
Answer Validation and Grounding  
↓  
Source Citation  
↓  
Final Response

## Key Features

- Multilingual question handling.
- Hybrid keyword and semantic retrieval.
- College and academic-session filtering.
- Locally hosted LLM inference.
- Source-grounded responses.
- Citation generation.
- Rejection of unsupported questions.
- Validation of numerical information to reduce hallucinations.

## Execution

From the project root:

```cmd
venv\Scripts\activate
streamlit run app.py
```

Ollama must be installed and running, with the configured model available locally.

The current development configuration uses:

```text
Model: qwen2.5:3b
Endpoint: http://localhost:11434/api/generate
```

## Evaluation

The application has been tested with sample college fee and bond documents in English, Hindi, and Bengali.

Evaluation includes:

- Retrieval quality.
- Multilingual retrieval.
- Answer correctness.
- Source citation.
- Unsupported-question rejection.

The included college information is fictional sample data for demonstration and testing. It must not be treated as official admission information.

---

# 2. Hirrx Match – AI Resume Screening and Matching

## Objective

Hirrx Match automates resume screening by extracting candidate information, comparing it with job requirements, calculating match scores, checking eligibility, and ranking candidates.

## Technology Stack

- Python
- Streamlit
- PyMuPDF
- python-docx
- Sentence Transformers
- CrossEncoder
- Scikit-learn / numerical processing components
- JSON
- CSV

## Architecture

Resume Upload (PDF/DOCX)  
↓  
Resume Text Extraction  
↓  
Candidate Information Extraction  
↓  
Duplicate Candidate Detection  
↓  
Skill and Experience Matching  
↓  
Semantic Embedding Matching  
↓  
CrossEncoder Relevance Scoring  
↓  
Final Weighted Score  
↓  
Eligibility Screening  
↓  
Candidate Ranking  
↓  
Explanation Generation  
↓  
JSON and CSV Export

## Key Features

- Multiple PDF and DOCX resume uploads.
- Resume text extraction.
- Candidate name, skills, experience, and education extraction.
- Duplicate resume detection.
- Job-specific required skill matching.
- Experience requirement validation.
- Semantic similarity calculation.
- CrossEncoder-based relevance scoring.
- Eligible-first candidate ranking.
- Explanation of candidate strengths and missing skills.
- JSON and CSV result exports.

## Matching Methodology

The final match score uses the following weighted calculation:

Final Score =

- Skill Match: 70%
- Experience Match: 20%
- Semantic Match: 10%

The formula is:

```text
Final Score =
    (Skill Score × 0.70)
  + (Experience Score × 0.20)
  + (Semantic Score × 0.10)
```

The CrossEncoder score is retained as an additional relevance signal and tie-breaker. It is not treated as a percentage or probability.

## Eligibility Screening

The current default configuration uses:

```json
{
    "minimum_skill_match_percentage": 60,
    "require_minimum_experience": true
}
```

Candidates are checked against the selected job's requirements.

Eligible candidates are ranked before ineligible candidates. Within each eligibility group, final score is the primary ranking criterion.

## Execution

From the project root:

```cmd
venv\Scripts\activate
streamlit run hirrx_match\app.py
```

## Output Files

```text
hirrx_match/
    results/
        rankings.json
        rankings.csv
```

The application generates candidate ranking information, match scores, eligibility status, matched skills, missing skills, strengths, and improvements.

## Sample Evaluation

The sample evaluation contains four resume files representing three unique candidates.

| Job | Expected top candidate |
|---|---|
| Junior Data Engineer | Rahul Sharma |
| Backend Developer | Candidate B |

The duplicate Rahul Sharma PDF and DOCX resumes are grouped as one candidate.

---

# 3. Hardware and Deployment Architecture

## Local Development Environment

The applications were developed and tested on a CPU-based Windows laptop.

Local development hardware:

- Processor: AMD Ryzen 5
- RAM: 16 GB
- Storage: 1 TB SSD
- GPU: Integrated Intel UHD Graphics

The local environment does not have an NVIDIA CUDA GPU.

Therefore, local model execution uses CPU inference where supported.

## Target Deployment Hardware

The assignment's target deployment hardware is:

**NVIDIA RTX 6000 – 48 GB VRAM**

The target GPU is intended for server-side model inference and deployment benchmarking.

The local development environment and target deployment environment are separate.

## Proposed Deployment Architecture

```text
                 User Interface
                       |
                 Streamlit Apps
                       |
          +------------+------------+
          |                         |
      NEET Assist                Hirrx Match
          |                         |
     Hybrid Retrieval          Resume Processing
          |                         |
     Context Selection        Matching Pipeline
          |                         |
          +------------+------------+
                       |
                Model Inference
                       |
             GPU-enabled Server
                       |
               RTX 6000 48GB
```

## Deployment Considerations

Before production deployment, evaluate:

- Model compatibility with the selected GPU.
- VRAM requirements.
- Model quantization.
- Concurrent user capacity.
- Inference latency.
- Throughput.
- CPU and RAM requirements.
- Document and resume processing load.
- Application monitoring and error handling.

The final model-serving framework and concurrency limits should be selected after benchmarking on the target GPU.

---

# 4. Testing and Validation

Testing covers both application functionality and matching or retrieval quality.

## Hirrx Match

Run unit tests:

```cmd
python -m unittest discover -s hirrx_match\tests -v
```

Run the matching pipeline:

```cmd
python hirrx_match\src\uploaded_resume_pipeline.py
```

Run the Streamlit application:

```cmd
streamlit run hirrx_match\app.py
```

## NEET Assist

Run unit tests:

```cmd
python -m unittest discover -s tests -v
```

Run evaluation scripts:

```cmd
python src\evaluate_multilingual.py
python src\evaluate_multilingual_answers.py
python src\evaluate_retrieval.py
python src\evaluate.py
```

Run the Streamlit application:

```cmd
streamlit run app.py
```

---

# 5. Limitations and Future Improvements

Potential improvements include:

- OCR support for scanned PDF resumes and documents.
- More robust candidate information extraction.
- Better handling of different resume formats.
- Larger-scale retrieval evaluation.
- Improved multilingual answer quality.
- GPU inference benchmarking.
- Concurrent request handling.
- Production monitoring and logging.
- Secure authentication and access control.
- Human review before making recruitment decisions.

The resume matching system should be used as a decision-support tool, not as an automatic replacement for human recruitment decisions.

---

# 6. Project Conclusion

This project demonstrates two practical AI applications:

1. A multilingual RAG application that retrieves relevant information and generates grounded responses from documents.
2. An AI resume screening application that extracts candidate information, evaluates job compatibility, checks eligibility, ranks candidates, and generates explanations.

Both applications use modular Python components and are designed to support local development and future GPU-enabled deployment.

The target RTX 6000 48GB deployment environment requires separate performance and capacity benchmarking before production use.