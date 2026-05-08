import os
import datetime
import pathlib
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = pathlib.Path(__file__).parent
SYSTEM_PROMPT = (BASE_DIR / "system_prompt.txt").read_text(encoding="utf-8")

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

SHEETS_WEBHOOK_URL = os.getenv("SHEETS_WEBHOOK_URL", "")

def get_openai_client() -> AsyncOpenAI:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY not set")
    return AsyncOpenAI(api_key=key)


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]


class CompleteRequest(BaseModel):
    name: str
    profile: str
    transcript: str


@app.get("/")
async def serve_index():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.post("/api/chat")
async def chat(req: ChatRequest):
    client = get_openai_client()

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += [{"role": m.role, "content": m.content} for m in req.messages]

    response = await client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=messages,
        temperature=0.7,
        max_tokens=2000,
    )
    return {"reply": response.choices[0].message.content}


@app.post("/api/complete")
async def complete(req: CompleteRequest):
    if SHEETS_WEBHOOK_URL:
        try:
            async with httpx.AsyncClient() as http:
                await http.post(
                    SHEETS_WEBHOOK_URL,
                    json={
                        "date": datetime.datetime.now().strftime("%d.%m.%Y %H:%M"),
                        "name": req.name,
                        "profile": req.profile,
                        "transcript": req.transcript,
                    },
                    timeout=10.0,
                )
        except Exception as e:
            print(f"[sheets] webhook error: {e}")
    return {"status": "ok"}
