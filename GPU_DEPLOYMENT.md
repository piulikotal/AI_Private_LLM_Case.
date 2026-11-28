# GPU Deployment and Capacity Planning

## 1. Objective

This document describes the proposed deployment of NEET Assist and Hirrx Match on the assignment's target NVIDIA RTX 6000 GPU with 48 GB VRAM.

The applications were developed and tested locally using CPU inference. GPU deployment and performance benchmarking are planned for the target server.

## 2. Target Hardware

| Component | Target configuration |
|---|---|
| GPU | NVIDIA RTX 6000 |
| GPU memory | 48 GB VRAM |
| CPU | Server-class multicore CPU |
| System RAM | To be finalized based on workload |
| Storage | SSD/NVMe recommended |
| Operating system | Linux recommended for deployment |
| CUDA | Compatible version based on GPU and framework |

The exact GPU model, driver, CUDA version, CPU, and system RAM should be confirmed before deployment.

## 3. Application Workloads

### NEET Assist

Components:
- Multilingual Sentence Transformer embeddings.
- BM25 keyword retrieval.
- Dense semantic retrieval.
- Reciprocal Rank Fusion.
- Qwen 2.5 3B language model through Ollama.
- Answer validation and citation generation.

GPU-intensive component:
- LLM inference.
- Embedding generation, if configured to use GPU.

CPU-oriented components:
- Document loading and parsing.
- BM25 retrieval.
- Filtering and result formatting.
- Answer validation and citation generation.

### Hirrx Match

Components:
- PDF and DOCX text extraction.
- Candidate information extraction.
- Sentence Transformer embeddings.
- CrossEncoder reranking.
- Skill and experience matching.
- Final score calculation and eligibility screening.

GPU-intensive components:
- Embedding generation.
- CrossEncoder inference.

CPU-oriented components:
- PDF/DOCX extraction.
- Skill matching.
- Experience calculation.
- Eligibility checks.
- JSON/CSV exports.

## 4. Proposed Deployment Architecture

```text
                    Users
                      |
                Application UI
                   Streamlit
                      |
             Application Services
                      |
          +-----------+-----------+
          |                       |
      NEET Assist             Hirrx Match
          |                       |
      Hybrid RAG             Resume Matching
          |                       |
          +-----------+-----------+
                      |
               Model Serving
                      |
             GPU Inference Layer
                      |
              RTX 6000 48GB
```

A shared model-serving service can be considered to avoid unnecessarily loading multiple copies of the same model.

The applications should remain logically separated even if they share GPU infrastructure.

## 5. VRAM Capacity Planning

The 48 GB VRAM capacity must accommodate:

1. Model weights.
2. Runtime and CUDA overhead.
3. KV cache for LLM inference.
4. Input and output tensors.
5. Embedding and reranking workloads.
6. Concurrent inference requests.

A preliminary planning approach is to reserve approximately 20% of VRAM for runtime overhead and workload variation.

| Allocation | Planning estimate |
|---|---:|
| Total GPU memory | 48 GB |
| Initial reserve (20%) | 9.6 GB |
| Initial model/workload budget | 38.4 GB |

These are planning figures, not measured memory consumption or guaranteed available capacity.

Actual allocation must be determined by profiling the selected models and serving configuration.

## 6. Model Deployment Options

### Option A: Ollama

Advantages:
- Simple local model management.
- Straightforward model downloads.
- Convenient API integration.
- Suitable for initial deployment experiments.

NEET Assist already uses an Ollama API client.

### Option B: vLLM

Advantages:
- Designed for high-throughput LLM serving.
- Supports continuous batching.
- Provides OpenAI-compatible serving interfaces.
- Useful for concurrent inference workloads.

The existing application client would need configuration changes to use a compatible serving endpoint.

### Selection

Ollama is the existing development integration. vLLM is a candidate for production benchmarking.

The final serving framework should be selected using measured latency, throughput, compatibility, and VRAM consumption.

## 7. Capacity and Performance Benchmarking

Before production deployment, measure:

| Metric | Purpose |
|---|---|
| Model loading time | Time required to initialize models |
| VRAM usage | GPU memory consumption |
| GPU utilization | GPU workload utilization |
| CPU utilization | CPU processing load |
| Request latency | Time taken per request |
| Throughput | Requests processed per second |
| Concurrent requests | Ability to serve multiple users |
| Error rate | Failed requests under load |

### Benchmarking procedure

1. Record GPU model, driver, CUDA, and framework versions.
2. Load the selected model.
3. Measure baseline VRAM usage.
4. Execute representative requests.
5. Record latency and peak VRAM.
6. Increase concurrent requests gradually.
7. Monitor GPU memory and utilization.
8. Identify the maximum stable concurrency.
9. Repeat the tests with different model configurations.

Example GPU monitoring command:

```bash
nvidia-smi
```

Continuous monitoring:

```bash
nvidia-smi -l 1
```

These commands must be run on the NVIDIA GPU deployment server, not the current CPU-only development laptop.

## 8. Model Quantization

Quantization can reduce model memory requirements.

Potential configurations:
- FP16.
- INT8.
- 4-bit quantization.

The selected configuration must be tested for:
- Answer quality.
- Model compatibility.
- Inference speed.
- Memory consumption.

A smaller memory footprint does not automatically guarantee better application performance.

## 9. Deployment Recommendations

- Use a Linux-based GPU server.
- Install compatible NVIDIA drivers and CUDA components.
- Keep model-serving services separate from application logic.
- Configure model paths and endpoints using environment variables.
- Add request logging and error handling.
- Limit concurrent requests based on benchmark results.
- Monitor GPU memory and utilization.
- Keep a CPU fallback where practical.

## 10. Current Status

| Activity | Status |
|---|---|
| Local NEET Assist development | Implemented |
| Local Hirrx Match development | Implemented |
| CPU-based local testing | Performed |
| Target GPU architecture | Proposed |
| GPU model compatibility validation | Pending |
| GPU inference benchmarking | Pending |
| Concurrent-user capacity testing | Pending |
| Production deployment | Pending |

## 11. Conclusion

The proposed RTX 6000 48GB infrastructure can serve as the shared GPU inference environment for both applications.

Final model selection, concurrency limits, and capacity estimates must be confirmed through actual deployment benchmarks. No GPU performance measurements are claimed at this stage.