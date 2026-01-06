# FastAPI + Ollama Long-Text Summarizer

This project implements a production-grade architecture for summarizing large datasets (10,000+ rows) using local LLMs (Ollama + gemma3:4b).

## Architecture

*   **FastAPI**: Async API gateway
*   **Job Orchestrator**: Manages chunking, queuing, and aggregation
*   **Ollama**: Local inference engine
*   **Hierarchical Reduction**: Map-Reduce style summarization to handle context limits

## Setup

1.  **Install Ollama**: Ensure Ollama is installed and running.
2.  **Pull Model**: `ollama pull gemma3:4b` (or `ollama pull gemma:2b` for faster testing).
3.  **Install Dependencies**:
    This project uses [uv](https://github.com/astral-sh/uv) for dependency management.
    ```bash
    uv sync
    ```

## Running

```bash
uv run uvicorn main:app --reload
```

## API Usage

1.  **Submit Job**:
    POSt `/api/v1/jobs/submit`
    ```json
    {
      "rows": [
        "Row 1 data...",
        "Row 2 data..."
      ]
    }
    ```

2.  **Check Status**:
    GET `/api/v1/jobs/{job_id}`

## Configuration

Check `app/core/config.py` to adjust:
*   `OLLAMA_MODEL`: Target model
*   `MAX_CONCURRENCY`: Parallel requests to Ollama
*   `CHUNK_SIZE_TOKENS`: Size of text chunks
# bm-big-data-process
