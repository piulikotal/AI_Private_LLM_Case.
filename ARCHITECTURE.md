# Technical Architecture

## 1. System Overview

The AI Developer Project consists of two independent applications:

1. NEET Assist – multilingual document-based question answering using RAG.
2. Hirrx Match – AI-assisted resume screening and job matching.

Both applications use modular Python components and can be deployed independently or on shared infrastructure.

---

# 2. NEET Assist Architecture

## 2.1 Processing Flow

```text
College Documents
       |
Document Loading
       |
Text and Metadata Processing
       |
Embedding Generation
       |
BM25 + Dense Indexing
       |
User Question
       |
Language Detection
       |
Hybrid Retrieval
       |
Reciprocal Rank Fusion
       |
Relevant Context Selection
       |
Ollama LLM
       |
Answer Validation
       |
Citation Generation
       |
Final Answer
```

## 2.2 Main Components

| Component | Responsibility |
|---|---|
| Streamlit UI | User interaction |
| Document storage | Stores college sample documents |
| Sentence Transformer | Generates semantic embeddings |
| BM25 | Keyword-based retrieval |
| Dense retrieval | Semantic similarity retrieval |
| RRF | Combines retrieval rankings |
| Ollama | Local LLM inference |
| Grounded QA | Validates answers and source support |
| Citation logic | Adds source references |

## 2.3 Retrieval Strategy

NEET Assist uses hybrid retrieval.

BM25 retrieves documents using keyword relevance.

Dense retrieval finds semantically similar documents using embeddings.

Reciprocal Rank Fusion combines the two result lists.

This helps retrieve relevant documents even when the user's wording differs from the source wording.

## 2.4 Answer Grounding

The application:
- Retrieves relevant source documents.
- Supplies selected context to the LLM.
- Validates numerical information.
- Rejects unsupported answers.
- Adds citations using source identifiers.

The application is currently scoped to supported fee and bond questions rather than unrestricted question answering.

---

# 3. Hirrx Match Architecture

## 3.1 Processing Flow

```text
PDF/DOCX Resume Upload
          |
     Resume Parser
          |
     Text Extraction
          |
   Resume Information
      Extraction
          |
   Candidate Records
          |
 Duplicate Detection
          |
      Job Selection
          |
   Required Skill Match
          |
   Experience Evaluation
          |
  Semantic Embeddings
          |
    CrossEncoder
          |
   Final Score Calculation
          |
   Eligibility Screening
          |
   Candidate Ranking
          |
 Explanation Generation
          |
    JSON / CSV Export
```

## 3.2 Main Components

| Component | Responsibility |
|---|---|
| Streamlit UI | Resume uploads and result display |
| Resume parser | PDF and DOCX text extraction |
| Resume extractor | Candidate information extraction |
| Resume matcher | Duplicate detection |
| Matcher | Skill and experience matching |
| Embedding matcher | Semantic similarity scoring |
| CrossEncoder reranker | Additional relevance scoring |
| Explanation module | Candidate strengths and improvements |
| Export module | JSON and CSV generation |

## 3.3 Final Scoring

The final score is:

```text
Final Score =
    Skill Score × 0.70
  + Experience Score × 0.20
  + Semantic Score × 0.10
```

CrossEncoder output is retained as an additional relevance signal and used as a tie-breaker.

It is not interpreted as a probability or percentage.

## 3.4 Eligibility

The current default job settings are:

```json
{
    "minimum_skill_match_percentage": 60,
    "require_minimum_experience": true
}
```

Eligibility is evaluated separately for each job.

Eligible candidates are ranked ahead of ineligible candidates. Final score determines ordering within each group.

## 3.5 Duplicate Detection

Multiple resume files belonging to the same candidate can be grouped using extracted candidate information.

The application preserves the source filenames in the grouped candidate record.

---

# 4. Shared Infrastructure

The two applications can share:
- GPU-enabled inference infrastructure.
- Model-serving services where compatible.
- Logging and monitoring infrastructure.
- Configuration management.
- Deployment and operational procedures.

Application-specific retrieval, matching, and validation logic remains separate.

## 5. Configuration and Deployment

Local development uses CPU inference where supported.

The target deployment architecture uses an NVIDIA RTX 6000 GPU with 48 GB VRAM.

Model endpoints, device configuration, and serving options should be externalized into configuration rather than hardcoded into business logic.

## 6. Reliability and Security Considerations

Recommended production improvements:
- Validate uploaded file types and sizes.
- Handle malformed or empty documents.
- Protect uploaded resumes and candidate information.
- Restrict access to recruitment results.
- Add structured application logging.
- Handle model-service failures.
- Monitor inference latency and memory.
- Require human review for recruitment decisions.

## 7. Current Limitations

- OCR for scanned resumes is not implemented.
- Resume extraction is based on text and configured patterns.
- Sample evaluation uses a limited fictional candidate dataset.
- GPU deployment has not yet been benchmarked.
- Production authentication and access controls require further implementation.

## 8. Conclusion

The system uses a modular architecture combining retrieval, language models, semantic embeddings, reranking, deterministic screening, and structured result exports.

The separation between application logic and model inference allows future deployment changes without redesigning the complete applications.