import os
import asyncio
from dotenv import load_dotenv
from google.adk.runners import Runner, RunConfig
from google.adk.sessions import InMemorySessionService
from google.genai import types

# Import the ADK app and root agent
from app.agent import app as adk_app

# Load environment variables from .env file using absolute path
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

async def main():
    # Verify API key is present
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("=" * 60)
        print("ERROR: GEMINI_API_KEY not found in environment or .env file.")
        print("To fix this:")
        print("1. Get an API key from Google AI Studio:")
        print("   https://aistudio.google.com/app/api-keys")
        print("2. Create a file named '.env' in this directory.")
        print("3. Add the following line to it:")
        print("   GEMINI_API_KEY=your_actual_api_key_here")
        print("=" * 60)
        return

    print("=" * 60)
    print("Welcome to Agent Architect!")
    print("Your AI Coach for designing your first AI Agent MVP.")
    print("=" * 60)

    # Initialize InMemorySessionService and Runner for the ADK app
    session_service = InMemorySessionService()
    session_id = "console_session"
    user_id = "console_user"
    
    await session_service.create_session(app_name="app", user_id=user_id, session_id=session_id)
    runner = Runner(app=adk_app, session_service=session_service)

    print("Starting interactive loop. Type 'exit' or 'quit' to end.\n")
    try:
        while True:
            try:
                # Run input in a thread to keep the event loop non-blocking
                user_input = await asyncio.to_thread(input, "User: ")
            except (KeyboardInterrupt, EOFError):
                print("\nGoodbye!")
                break
            
            if user_input.strip().lower() in ("exit", "quit"):
                print("Goodbye!")
                break
            
            if not user_input.strip():
                continue
            
            print("Agent: ", end="", flush=True)
            
            # Run the agent using the ADK Runner
            async for event in runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=types.Content(role="user", parts=[types.Part.from_text(text=user_input)]),
                run_config=RunConfig(streaming_mode='sse'),
            ):
                if event.is_final_response():
                    if event.content and event.content.parts:
                        for part in event.content.parts:
                            if part.text:
                                print(part.text, end="", flush=True)
                            elif part.function_call and part.function_call.name == "adk_request_input":
                                print(part.function_call.args.get("message", ""), end="", flush=True)
            print("\n")  # Add spacing after agent response
            
    except Exception as e:
        print(f"\nAn error occurred running the agent: {e}")
        print("Please double check that your GEMINI_API_KEY is valid.")

if __name__ == "__main__":
    asyncio.run(main())
