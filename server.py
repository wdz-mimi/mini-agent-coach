import os
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from google.adk.runners import Runner
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types

# Import the ADK app
from app.agent import app as adk_app

# Load credentials from .env using absolute path
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

app = FastAPI(title="Agent Architect API")

# Resolve absolute path for conversation persistence
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_DIR = os.path.join(BASE_DIR, "conversations")
os.makedirs(SAVE_DIR, exist_ok=True)

# Set up SQLite Session Service for conversation persistence
db_path = os.path.join(SAVE_DIR, "conversations.db")
session_service = SqliteSessionService(db_path=db_path)

# Initialize Runner
runner = Runner(app=adk_app, session_service=session_service, auto_create_session=True)

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: str

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    # Verify API key is present
    if not os.environ.get("GEMINI_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY not found in environment or .env file. Please configure it."
        )

    # Resolve or generate conversation ID
    conversation_id = request.conversation_id
    if not conversation_id:
        import uuid
        conversation_id = str(uuid.uuid4())

    try:
        response_text = ""
        # Communicate with the agent via ADK Runner
        async for event in runner.run_async(
            user_id="default_user",
            session_id=conversation_id,
            new_message=types.Content(role="user", parts=[types.Part.from_text(text=request.message)]),
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            response_text += part.text
                        elif part.function_call and part.function_call.name == "adk_request_input":
                            response_text += part.function_call.args.get("message", "")
                            
        return ChatResponse(
            response=response_text,
            conversation_id=conversation_id
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error executing agent chat: {str(e)}"
        )

# Serve Frontend static assets
# Ensure static folder exists before mounting
static_dir = os.path.join(BASE_DIR, "static")
os.makedirs(static_dir, exist_ok=True)

app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
async def serve_index():
    index_path = os.path.join(static_dir, "index.html")
    if not os.path.exists(index_path):
        return {"status": "Web UI is ready, creating index.html..."}
    return FileResponse(index_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
