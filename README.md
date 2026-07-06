<img width="1276" height="989" alt="Screenshot 2026-07-06 at 21 10 33" src="https://github.com/user-attachments/assets/6d8b452b-8c79-4034-8592-bfeada43d6b8" />

# Agent Architect (Working Title)

Agent Architect is an AI coach designed to help non-technical users design their first useful AI Agent in the Gemini / Antigravity ecosystem. Instead of jumping straight into complex implementations, Agent Architect guides you through problem discovery, solution assessment, scope reduction, and minimal agent design.

## Features
- **Problem Discovery Flow**: Guides you step-by-step to understand the real problem you want to solve before suggesting a solution.
- **Solution Assessment**: Advises you on whether you need a simple Gemini Chat, a Gemini Project, a Single Agent, or a Multi-Agent system.
- **Agent Blueprint Canvas**: Generates a clean, simple, and practical spec for your Agent.
- **Next Action Recommendation**: Provides a direct, actionable prompt to copy and paste to build your Agent immediately.

---

## Setup & Running

### 1. Prerequisites
Ensure you have Python 3.11+ installed.

### 2. Install Dependencies
Install the required packages using pip:
```bash
pip install -r requirements.txt
```

### 3. Configure Credentials
1. Copy the `.env.template` file to `.env`:
   ```bash
   cp .env.template .env
   ```
2. Open `.env` in a text editor and replace `your_gemini_api_key_here` with your actual Gemini API Key from [Google AI Studio](https://aistudio.google.com/app/api-keys).

### 4. Run the Agent (Terminal)
Execute the agent to start the interactive coach session in your terminal:
```bash
python3 main.py
```
- To exit the conversation, type `exit` or `quit`.

### 5. Run the Agent (Web UI)
You can also run the agent with a beautiful, stateful web interface:
1. Start the API & Web Server:
   ```bash
   python3 -m uvicorn server:app --reload
   ```
2. Open your browser and navigate to:
   [http://localhost:8000](http://localhost:8000)
3. You can chat with the coach, reset the session at any time, and your conversation state will be saved in the sidebar.

### 6. Run the Evaluations (Benchmarks)
To run the automated agent classification and behavior evaluation suite:
```bash
python3 evals/run_eval.py
```
This runs the agent over the prompts defined in `evals/dataset.json` and asserts that the response contains key expected classifications and bolded formatting elements.

---

## Project Structure
- `main.py`: Entrypoint for the terminal console agent.
- `server.py`: FastAPI server configuration for the Web UI.
- `AGENTS.md`: Contains the system instructions ("brain") of the agent. Modifying this prompt modifies both CLI and Web UI agent responses.
- `CHANGELOG.md`: Tracks versions, feature additions, and fixes.
- `requirements.txt`: Specifies the package dependencies.
- `static/`: Contains HTML, CSS, and JS files for the Web UI.
- `evals/`:
  - `dataset.json`: Evaluative test cases and expected assertions.
  - `run_eval.py`: Local evaluation test runner script.

