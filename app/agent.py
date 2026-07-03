import os
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import request_input

# Resolve absolute path to AGENTS.md in the project root
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
agents_path = os.path.join(base_dir, "AGENTS.md")

if not os.path.exists(agents_path):
    raise FileNotFoundError(f"Missing core agent prompt file: {agents_path}")

with open(agents_path, "r", encoding="utf-8") as f:
    SYSTEM_INSTRUCTIONS = f.read()

# Define the root agent for Agent Architect V0.3
root_agent = Agent(
    name="agent_architect",
    model=Gemini(model="gemini-2.5-flash"),
    instruction=SYSTEM_INSTRUCTIONS,
    tools=[request_input],
)

app = App(
    root_agent=root_agent,
    name="app",
)
