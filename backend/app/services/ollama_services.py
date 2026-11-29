from ollama import AsyncClient, ResponseError
import httpx
from backend.app.schemas.chat import ChatRequest, ChatResponse
from backend.app.core.logging import logger
import os
from dotenv import load_dotenv

load_dotenv()

from backend.app.prompt.user_chat_prompt import system_prompt

class OllamaService:
    def __init__(self):
        self.client = AsyncClient(
            host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
            timeout=os.getenv("OLLAMA_TIMEOUT", 30)
        )

    async def generate_response(self, chat_request: ChatRequest) -> ChatResponse:
        messages = [{
            "role": "system",
            "content": system_prompt
        }]

        # Add the chat history messages to the messages list
        if chat_request.history:
           for msg in chat_request.history:
               messages.append({
                   "role": msg.role,
                   "content": msg.content
               })

        # Add the user's current message to the messages list
        messages.append({
            "role": "user",
            "content": chat_request.message
        })
        try:
            response = await self.client.chat(
                model=os.getenv("OLLAMA_MODEL", "qwen3:4b"),
                messages=messages,
                options={"temperature": chat_request.temperature},
                stream=False
            )
            logger.info(f"Ollama response: {response}")
            return ChatResponse(model=response.model, response=response.message.content)
        except ResponseError as e:
            raise Exception(f"Error generating response from Ollama: {e}")
        except httpx.RequestError as e:
            raise Exception(f"HTTP request error: {e}")


    async def stream_response(self, chat_request: ChatRequest):
        messages = [{
            "role": "system",
            "content": system_prompt
        }]
        logger.info(f"Streaming response for chat request: {chat_request}")
        # Add the chat history messages to the messages list
        if chat_request.history:
           for msg in chat_request.history:
               messages.append({
                   "role": msg.role,
                   "content": msg.content
               })
        

        # Add the user's current message to the messages list
        messages.append({
            "role": "user",
            "content": chat_request.message
        })
        logger.info(f"Messages for streaming: {messages}")
        try:
            stream = await self.client.chat(
                model=os.getenv("OLLAMA_MODEL", "qwen3:4b"),
                messages=messages,
                options={"temperature": chat_request.temperature},
                stream=True
            )
            async for chunk in stream:
                yield chunk.message.content
        except ResponseError as e:
            raise Exception(f"Error generating response from Ollama: {e}")
        except httpx.RequestError as e:
            raise Exception(f"HTTP request error: {e}")

ollama_service = OllamaService()
