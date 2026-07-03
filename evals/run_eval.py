import os
import json
import asyncio
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.runners import Runner, RunConfig
from google.adk.sessions import InMemorySessionService
from google.adk.tools import request_input
from google.genai import types

# Resolve absolute paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
dotenv_path = os.path.join(PROJECT_DIR, ".env")
agents_path = os.path.join(PROJECT_DIR, "AGENTS.md")
dataset_path = os.path.join(BASE_DIR, "dataset.json")

# Load environment variables
load_dotenv(dotenv_path=dotenv_path)

def load_system_instructions() -> str:
    if not os.path.exists(agents_path):
        raise FileNotFoundError(f"Missing core agent prompt file: {agents_path}")
    with open(agents_path, "r", encoding="utf-8") as f:
        return f.read()

def load_dataset() -> dict:
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Missing evaluation dataset: {dataset_path}")
    with open(dataset_path, "r", encoding="utf-8") as f:
        return json.load(f)

def verify_markdown_format(response_text: str) -> tuple[bool, str]:
    required_headers = [
        "### **Recommendation**",
        "### **Why**",
        "### **Scope**",
        "### **Agent Blueprint**",
        "### **What You Learned**",
        "### **First Build Prompt**",
        "### **Next Step**",
    ]
    for header in required_headers:
        if header not in response_text:
            return False, f"Missing required output format header: '{header}'"
    return True, ""

def verify_blueprint_keys(response_text: str) -> tuple[bool, str]:
    if "### **Agent Blueprint**" not in response_text:
        return True, ""
    
    blueprint_part = response_text.split("### **Agent Blueprint**")[1]
    for header in ["### **What You Learned**", "### **First Build Prompt**", "### **Next Step**"]:
        if header in blueprint_part:
            blueprint_part = blueprint_part.split(header)[0]
            break
            
    if "N/A" in blueprint_part:
        return True, ""
        
    required_subkeys = [
        "**Agent Name**",
        "**Mission**",
        "**Role**",
        "**Problem Being Solved**",
        "**Target User**",
        "**Inputs**",
        "**Outputs**",
        "**Workflow**",
        "**Success Criteria**",
    ]
    for key in required_subkeys:
        if key not in blueprint_part:
            return False, f"Missing blueprint key: '{key}'"
    return True, ""

def verify_next_step_quality(response_text: str) -> tuple[bool, str]:
    if "### **Next Step**" not in response_text:
        return True, ""
    next_step_part = response_text.split("### **Next Step**")[1].strip()
    
    lines = [line.strip() for line in next_step_part.split("\n") if line.strip()]
    bullet_count = sum(1 for line in lines if line.startswith(('*', '-', '1.', '2.', '•')))
    if bullet_count > 1:
        return False, f"Next Step section contains multiple action items ({bullet_count} items found)"
    return True, ""

async def run_test_case(case: dict, system_instructions: str) -> bool:
    case_id = case["id"]
    prompt = case["prompt"]
    expected_contains = case.get("expected_contains", [])
    expected_not_contains = case.get("expected_not_contains", [])
    check_format = case.get("check_format", False)

    print(f"\n[RUNNING] Case: {case_id}")
    print(f"Prompt: '{prompt}'")

    agent = Agent(
        name="agent_architect",
        model="gemini-2.5-flash",
        instruction=system_instructions,
        tools=[request_input],
    )

    max_retries = 8
    for attempt in range(1, max_retries + 1):
        try:
            session_service = InMemorySessionService()
            session_id = f"eval_{case_id}_{attempt}"
            user_id = "eval_user"
            await session_service.create_session(app_name="app", user_id=user_id, session_id=session_id)
            runner = Runner(agent=agent, app_name="app", session_service=session_service)

            response_text = ""
            async for event in runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=types.Content(role="user", parts=[types.Part.from_text(text=prompt)]),
            ):
                if event.is_final_response():
                    if event.content and event.content.parts:
                        for part in event.content.parts:
                            if part.text:
                                response_text += part.text
                            elif part.function_call and part.function_call.name == "adk_request_input":
                                response_text += part.function_call.args.get("message", "")
                
                passed = True
                failure_reasons = []

                # 1. Positive contains checks
                for term in expected_contains:
                    if term.lower() not in response_text.lower():
                        passed = False
                        failure_reasons.append(f"Missing expected term: '{term}'")

                # 2. Negative contains checks
                for term in expected_not_contains:
                    if term.lower() in response_text.lower():
                        passed = False
                        failure_reasons.append(f"Contained forbidden term: '{term}'")

                # 3. Formatting checks
                if check_format:
                    format_passed, format_err = verify_markdown_format(response_text)
                    if not format_passed:
                        passed = False
                        failure_reasons.append(format_err)

                    blueprint_passed, blueprint_err = verify_blueprint_keys(response_text)
                    if not blueprint_passed:
                        passed = False
                        failure_reasons.append(blueprint_err)

                    next_step_passed, next_step_err = verify_next_step_quality(response_text)
                    if not next_step_passed:
                        passed = False
                        failure_reasons.append(next_step_err)
                
                if passed:
                    print(f"✨ [PASS] Case: {case_id}")
                    return True
                else:
                    print(f"❌ [FAIL] Case: {case_id}")
                    print(f"Reasons: {', '.join(failure_reasons)}")
                    print("--- Agent Response Snippet ---")
                    print(response_text[:500] + "...")
                    print("------------------------------")
                    return False

        except Exception as e:
            err_msg = str(e)
            if "429" in err_msg or "quota" in err_msg.lower() or "limit" in err_msg.lower() or "exhausted" in err_msg.lower():
                    print(f"⚠️ [RATE LIMIT] Hit rate limit on attempt {attempt}/{max_retries}. Sleeping 70 seconds before retry...")
                    await asyncio.sleep(70)
                    continue
            print(f"💥 [ERROR] Case: {case_id} failed with exception: {e}")
            return False
    return False

async def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY not found in environment or .env file.")
        return

    print("=" * 60)
    print("Agent Architect Local Evaluation Suite")
    print("=" * 60)

    try:
        system_instructions = load_system_instructions()
        dataset = load_dataset()
    except Exception as e:
        print(f"Setup error: {e}")
        return

    cases = dataset.get("eval_cases", [])
    print(f"Loaded {len(cases)} evaluation test cases from dataset.json")

    passed_count = 0
    for case in cases:
        success = await run_test_case(case, system_instructions)
        if success:
            passed_count += 1
        # Add a short delay between calls to avoid hitting rate limits
        await asyncio.sleep(15)

    print("\n" + "=" * 60)
    print("Evaluation Summary")
    print("=" * 60)
    print(f"Total Cases:  {len(cases)}")
    print(f"Passed:       {passed_count}")
    print(f"Failed:       {len(cases) - passed_count}")
    print(f"Success Rate: {passed_count / len(cases) * 100:.1f}%")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
