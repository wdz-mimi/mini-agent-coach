# Changelog

All notable changes to the **Agent Architect** project will be documented in this file.

## [0.4.0] - 2026-07-03
### Added
- Migrated codebase from legacy `google-antigravity` SDK to the new `google-adk` SDK (v2.3.0).
- Scaffolded ADK project manifest, docker file, and template structure under `app/` and `tests/`.
- Configured backend server (`server.py`) to run queries via ADK `Runner` and persist conversation history using `SqliteSessionService`.
- Refactored `main.py` console chat loop to run via ADK `Runner` and `InMemorySessionService`.
- Updated local evaluation suite (`evals/run_eval.py`) to execute and validate test cases using `google-adk`.

## [1.3.1] - 2026-06-28
### Fixed
- Fixed repetitive blueprint outputs on follow-up questions: Modified the `Output Format` section in `AGENTS.md` to explicitly specify that the full structured markdown blueprint is only returned on the initial design turn, while subsequent follow-up turns are answered conversationally and directly.
- Upgraded the local test runner (`evals/run_eval.py`) with robust rate-limiting controls (increased retries to 8, sleep duration to 70 seconds on 429 exceptions, and 15 seconds delay between test cases) to be resilient on the Gemini API free tier.

## [1.3.0] - 2026-06-22
### Added
- Created `AGENTS.md` to hold the core system instructions for the Agent Architect coach, decoupling prompts from Python source code.
- Added local evaluation benchmark dataset `evals/dataset.json` and execution script `evals/run_eval.py` to test agent classification capabilities and formatting compliance.

### Changed
- Refactored `main.py` and `server.py` to read system instructions dynamically from `AGENTS.md`.
- Redesigned the Web UI to feature a clean, high-contrast, stark minimalist white background and black text theme.
- Fixed layout issues by preventing horizontal scrolling, enforcing text wrapping (`white-space: pre-wrap` and overflow limits) on all paragraphs, preformatted code blocks, lists, and headings.
- Forced cache-busting version query tags (`?v=1.0.1`) in `static/index.html` for CSS and JS assets to prevent browser caching.

## [1.2.0] - 2026-06-21
### Changed
- Replaced the colored glassmorphic UI with a stark, minimalist black-and-white theme.
- Enforced bold weight styling on agent output subtitles (Recommendation, Why, Scope, etc.).
- Swapped default model configuration from `gemini-3.5-flash` to `gemini-2.5-flash` to resolve SDK session connection hangs in this environment.

## [1.1.0] - 2026-06-21
### Added
- Implemented stateful FastAPI backend server (`server.py`) serving static files and exposing `/api/chat` POST endpoint.
- Persisted conversations dynamically under `./conversations` folder in the workspace using the Antigravity `conversation_id` mechanism.
- Created beautiful frontend Web UI (`static/index.html`, `static/style.css`, `static/app.js`) with interactive chat inputs, a typing indicator, simple Markdown parsing, and browser `localStorage` conversation history persistence.

## [1.0.0] - 2026-06-21
### Added
- Initial project scaffold including `requirements.txt`, `.env.template`, and `README.md`.
- Implemented console-based interactive chat entrypoint `main.py` using `google-antigravity` SDK and `asyncio.to_thread` for non-blocking console inputs.
