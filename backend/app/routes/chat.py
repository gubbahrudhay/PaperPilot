"""Chat WebSocket route — Ask-the-Paper conversational chat."""

import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException

from app.models.requests import ChatRequest, ChatResponse
from app.services.chat_service import chat_service
from app.services.paper_service import paper_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/{paper_id}/chat", response_model=ChatResponse)
async def chat_with_paper(paper_id: str, request: ChatRequest):
    """
    Send a message to chat with a paper (REST endpoint).

    Uses RAG to retrieve relevant chunks from the paper and
    generates a grounded response.
    """
    try:
        # Convert request history objects to list of dicts for the service layer
        history_dicts = [{"role": m.role, "content": m.content} for m in request.history]
        
        response_text, sources = await chat_service.get_response(
            paper_id=paper_id,
            message=request.message,
            history=history_dicts,
            provider=request.provider
        )
        return ChatResponse(
            response=response_text,
            sources=sources,
        )
    except ValueError as e:
        raise HTTPException(status_code=404 if "not found" in str(e) else 400, detail=str(e))
    except Exception as e:
        logger.error(f"Error in chat REST endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal chat error")


@router.websocket("/{paper_id}/chat/ws")
async def chat_websocket(websocket: WebSocket, paper_id: str):
    """
    WebSocket endpoint for real-time chat with a paper.

    Messages format:
    - Client sends: {"message": "...", "provider": "gemini"}
    - Server sends: {"response": "...", "sources": [...]}
    """
    await websocket.accept()

    state = paper_service.get_paper_state(paper_id)
    if not state:
        await websocket.send_json({"error": "Paper not found."})
        await websocket.close()
        return

    paper = state.get("structured_paper")
    if not paper:
        await websocket.send_json({"error": "Paper not yet processed."})
        await websocket.close()
        return

    chat_history = []

    try:
        while True:
            # Receive message
            data = await websocket.receive_json()
            user_message = data.get("message", "")
            provider = data.get("provider", "gemini")

            if not user_message:
                continue

            # Process and retrieve response
            response_text, sources = await chat_service.get_response(
                paper_id=paper_id,
                message=user_message,
                history=chat_history,
                provider=provider
            )

            # Update local WS history
            chat_history.append({"role": "user", "content": user_message})
            chat_history.append({"role": "assistant", "content": response_text})

            # Send response back to WS client
            await websocket.send_json({
                "response": response_text,
                "sources": sources,
            })

    except WebSocketDisconnect:
        logger.info(f"Chat WebSocket disconnected for paper {paper_id}")
    except Exception as e:
        logger.error(f"Chat WebSocket error for paper {paper_id}: {e}", exc_info=True)
        try:
            await websocket.send_json({"error": str(e)})
        except Exception:
            pass
