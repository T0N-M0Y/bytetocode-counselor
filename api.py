"""
FastAPI backend for the Byte to Code Student Counselor.
Exposes a REST API around the RAG + counselor logic.

Run locally:
    uvicorn api:app --reload --port 8000

Then POST to http://localhost:8000/chat
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

from src.knowledge_base import load_knowledge_base
from src.embeddings import get_embedding_model
from src.vectorstore import create_vectorstore
from src.counselor import counsel

# ============================================
# APP SETUP
# ============================================
app = FastAPI(
    title="Byte to Code — Student Counselor API",
    description="A RAG-powered conversational API that answers student "
                "queries about courses, pricing, and enrollment, with "
                "human-like persona and escalation handling.",
    version="1.0.0",
)

# CORS — allow frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# LOAD ONCE AT STARTUP
# ============================================
vectorstore = None


@app.on_event("startup")
def startup():
    """Build the vectorstore once when the API starts."""
    global vectorstore
    docs = load_knowledge_base()
    embedding_model = get_embedding_model()
    vectorstore = create_vectorstore(docs, embedding_model)
    print("✅ Counselor API ready")


# ============================================
# REQUEST / RESPONSE MODELS
# ============================================
class Turn(BaseModel):
    question: str
    answer: str


class ChatRequest(BaseModel):
    message: str
    history: Optional[List[Turn]] = []


class ChatResponse(BaseModel):
    answer: str
    needs_human: bool


# ============================================
# ENDPOINTS
# ============================================
@app.get("/")
def root():
    return {"status": "ok", "service": "Byte to Code Counselor API"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Main endpoint: send a student message (+ optional history),
    get a counselor reply and an escalation flag.
    """
    history = [{"question": t.question, "answer": t.answer} for t in request.history]
    answer, _sources, needs_human = counsel(vectorstore, request.message, history)
    return ChatResponse(answer=answer, needs_human=needs_human)