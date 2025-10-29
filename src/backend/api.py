# src/backend/api.py
import os
import io
import tempfile
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
from dotenv import load_dotenv
from rag_chain import invoke_chain

# Load environment variables
load_dotenv()

# Local imports
from rag_chain import create_rag_chain
from tts import synthesize_speech

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="AI Tutor",
    description="RAG-powered conversational tutor for Indian agriculture",
    version="1.0"
)

# Enable CORS for frontend (React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load RAG chain once at startup
try:
    CHAIN = create_rag_chain()
    logger.info("✅ RAG chain loaded successfully.")
except Exception as e:
    logger.critical(f"❌ Failed to load RAG chain: {e}")
    CHAIN = None

# === Pydantic Models ===
class QueryRequest(BaseModel):
    question: str

class ChatRequest(BaseModel):
    question: str
    chat_history: Optional[List] = []

# === Endpoints ===

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "rag_ready": CHAIN is not None,
        "env": {
            "OPENROUTER_API_KEY": "set" if os.getenv("OPENROUTER_API_KEY") else "missing"
        }
    }

@app.post("/query")
async def query_endpoint(payload: QueryRequest):
    if not CHAIN:
        raise HTTPException(503, "RAG chain not ready")
    if not payload.question or not payload.question.strip():
        raise HTTPException(400, "Question cannot be empty")
    
    try:
        result = CHAIN(payload.question.strip())
        return {
            "text": result["text"],
            "emotion": result["emotion"],
            "sources": result["sources"]
        }
    except Exception as e:
        logger.error(f"Query error: {e}")
        raise HTTPException(500, "Failed to process query")

@app.post("/chat")
async def chat_endpoint(payload: ChatRequest):
    if not CHAIN:
        raise HTTPException(503, "RAG chain not ready")
    if not payload.question or not payload.question.strip():
        raise HTTPException(400, "Question cannot be empty")
    
    try:
        # Note: Current CHAIN doesn't use chat_history, but structure is ready
        result = invoke_chain(
            question=payload.question.strip(),
            chat_history=payload.chat_history or []
        )
        return {
            "text": result["text"],
            "emotion": result["emotion"],
            "sources": result["sources"]
        }
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(500, "Failed to process chat")

# --- STT Endpoint (Local Whisper) ---
@app.post("/stt")
async def stt_endpoint(audio: UploadFile = File(...)):
    print(f"Received file: {audio.filename}, MIME type: {audio.content_type}") 
    ALLOWED_MIME_TYPES = {
    "audio/wav",
    "audio/wave", 
    "audio/x-wav",
    "audio/vnd.wave",
    "audio/webm",
    "audio/ogg",
    "video/webm",  # sometimes WebM video with audio
    }
    if audio.content_type not in ALLOWED_MIME_TYPES:
     raise HTTPException(
        400,
        f"Invalid audio format. Got: {audio.content_type}. Use WAV, WebM, or OGG."
      )
    
    try:
        contents = await audio.read()
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        # Use local Whisper
        import whisper
        model = whisper.load_model("base")
        result = model.transcribe(tmp_path, fp16=False)
        text = result["text"].strip()

        os.unlink(tmp_path)
        return {"text": text}
    except ImportError:
        raise HTTPException(501, "Whisper not installed. Run: pip install openai-whisper")
    except Exception as e:
        logger.error(f"STT error: {e}")
        raise HTTPException(500, "Speech-to-text failed")

# --- TTS Endpoint ---
@app.post("/tts")
async def tts_endpoint(request: Request):
    body = await request.json()
    text = body.get("text", "").strip()
    if not text:
        raise HTTPException(400, "Text is required for TTS")

    try:
        audio_bytes = synthesize_speech(text)
        return StreamingResponse(
            io.BytesIO(audio_bytes),
            media_type="audio/mpeg",
            headers={"Content-Disposition": "inline; filename=speech.mp3"}
        )
    except Exception as e:
        logger.error(f"TTS error: {e}")
        raise HTTPException(500, "Text-to-speech failed")