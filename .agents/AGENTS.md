# Project-Scoped Rules for Agent Architect

## API and Testing Guidelines
* **Do NOT run `evals/run_eval.py`**: Running the full local evaluation suite exhausts the daily Gemini API free-tier quota (20 requests/day) instantly.
* **Testing alternative**: Test changes manually via the Web UI at http://localhost:8000, or write lightweight, single-request mock tests in `scratch/` for verification.
