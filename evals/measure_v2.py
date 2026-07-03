import asyncio
import os
import json
from dotenv import load_dotenv
from google.antigravity import Agent, LocalAgentConfig
from google.antigravity.types import CustomSystemInstructions

# Resolve absolute paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
dotenv_path = os.path.join(PROJECT_DIR, ".env")
agents_path = os.path.join(PROJECT_DIR, "AGENTS.md")
dataset_path = os.path.join(BASE_DIR, "dataset.json")

load_dotenv(dotenv_path=dotenv_path)

def load_system_instructions() -> str:
    with open(agents_path, "r", encoding="utf-8") as f:
        return f.read()

def load_dataset() -> dict:
    with open(dataset_path, "r", encoding="utf-8") as f:
        return json.load(f)

async def measure_case(case: dict, system_instructions: str):
    case_id = case["id"]
    prompt = case["prompt"]
    
    config = LocalAgentConfig(
        model="gemini-2.5-flash",
        system_instructions=CustomSystemInstructions(text=system_instructions)
    )
    
    async with Agent(config=config) as agent:
        response = await agent.chat(prompt)
        response_text = await response.text()
        usage = agent.conversation.total_usage
        
        print("=" * 80)
        print(f"CASE ID: {case_id}")
        print(f"PROMPT: {prompt}")
        print("-" * 80)
        print("RESPONSE:")
        print(response_text)
        print("-" * 80)
        print(f"Response Length (chars): {len(response_text)}")
        print(f"Response Word Count: {len(response_text.split())}")
        print(f"Prompt Tokens: {usage.prompt_token_count}")
        print(f"Candidates Tokens: {usage.candidates_token_count}")
        if hasattr(usage, 'thoughts_token_count'):
            print(f"Thoughts Tokens: {usage.thoughts_token_count}")
        print(f"Total Tokens: {usage.total_token_count}")
        print("=" * 80 + "\n")

async def main():
    system_instructions = load_system_instructions()
    dataset = load_dataset()
    cases = dataset.get("eval_cases", [])
    
    for case in cases:
        await measure_case(case, system_instructions)
        await asyncio.sleep(5)  # Avoid rate limits

if __name__ == "__main__":
    asyncio.run(main())
