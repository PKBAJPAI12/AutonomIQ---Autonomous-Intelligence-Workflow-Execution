import json
import os
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from backend.app.schemas.chat import ChatRequest, ChatResponse
from backend.app.services.ollama_services import ollama_service

load_dotenv()
router = APIRouter(tags=["chat"])

@router.post("/generate", response_model=ChatResponse)
async def generate_response(chat_request: ChatRequest):
    """
    Generate a response from the Ollama model based on the user's message and chat history.
    """
    try:
        response = await ollama_service.generate_response(chat_request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/stream")
async def stream_response(chat_request: ChatRequest):
    """
    Stream a response from the Ollama model based on the user's message and chat history.
    """
    try:
        stream_generator = ollama_service.stream_response(chat_request)
        return StreamingResponse(stream_generator, media_type="text/event-stream")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))