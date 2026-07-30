"""Chat router for version 1 REST API."""

import logging
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from app.models.requests import ChatRequest, ChatResponse
from app.services.chat_service import chat_service
from app.services.paper_service import paper_service
from app.database.postgres import SessionLocal
from app.database.models import Conversation as DBConversation

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["v1 Chat"])


class PaperChatRequest(BaseModel):
    paper_id: str
    message: str
    provider: Optional[str] = "gemini"
    history: List[Dict[str, str]] = []


@router.post("", response_model=ChatResponse)
async def chat_with_paper_rest(request: PaperChatRequest):
    """
    Send a question grounded on a specific paper.
    Grounds context using both vector DB chunk retrieval and knowledge graph memories.
    """
    try:
        # Create or append to database conversation
        db = SessionLocal()
        try:
            # Look for existing conversation for this paper
            db_conv = db.query(DBConversation).filter(DBConversation.paper_id == request.paper_id).first()
            if not db_conv:
                db_conv = DBConversation(
                    conversation_id=str(uuid.uuid4()),
                    paper_id=request.paper_id,
                    messages=[],
                    created=datetime.utcnow(),
                    updated=datetime.utcnow()
                )
                db.add(db_conv)
                db.commit()
                db.refresh(db_conv)

            # Retrieve response from ChatService
            response_text, sources = await chat_service.get_response(
                paper_id=request.paper_id,
                message=request.message,
                history=request.history,
                provider=request.provider
            )

            # Update DB messages list
            current_messages = list(db_conv.messages or [])
            current_messages.append({"role": "user", "content": request.message})
            current_messages.append({"role": "assistant", "content": response_text, "sources": sources})
            db_conv.messages = current_messages
            db_conv.updated = datetime.utcnow()
            db.commit()

            return ChatResponse(
                response=response_text,
                sources=sources
            )
        finally:
            db.close()

    except ValueError as e:
        raise HTTPException(status_code=404 if "not found" in str(e) else 400, detail=str(e))
    except Exception as e:
        logger.error(f"Error in chat REST endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal chat error")


@router.post("/stream")
async def chat_stream_placeholder(request: PaperChatRequest):
    """
    Server Sent Events or WebSocket mock response endpoint.
    Returns standard response for non-websocket clients.
    """
    return await chat_with_paper_rest(request)


@router.get("/history")
async def get_chat_history(paper_id: Optional[str] = None):
    """Get the conversation history list from DB."""
    db = SessionLocal()
    try:
        query = db.query(DBConversation)
        if paper_id:
            query = query.filter(DBConversation.paper_id == paper_id)
        conversations = query.all()
        
        history_list = []
        for conv in conversations:
            history_list.append({
                "conversation_id": conv.conversation_id,
                "paper_id": conv.paper_id,
                "messages": conv.messages or [],
                "created": conv.created,
                "updated": conv.updated
            })
        return history_list
    finally:
        db.close()


@router.websocket("/ws")
@router.websocket("/{paper_id}/ws")
async def chat_websocket_v1(websocket: WebSocket, paper_id: Optional[str] = None):
    """WebSocket connection for low-latency conversational sessions."""
    await websocket.accept()

    # Determine paper_id from URL or initial handshake payload
    active_paper_id = paper_id
    chat_history = []

    try:
        while True:
            data = await websocket.receive_json()
            
            # Allow client to dynamically bind/set paper ID in first message
            if not active_paper_id:
                active_paper_id = data.get("paper_id")
            
            user_message = data.get("message", "")
            provider = data.get("provider", "gemini")

            if not active_paper_id:
                await websocket.send_json({"error": "No paper_id associated with this session."})
                continue
            
            if not user_message:
                continue

            state = paper_service.get_paper_state(active_paper_id)
            if not state:
                await websocket.send_json({"error": "Paper not found."})
                continue

            # Process and retrieve response
            response_text, sources = await chat_service.get_response(
                paper_id=active_paper_id,
                message=user_message,
                history=chat_history,
                provider=provider
            )

            # Update history
            chat_history.append({"role": "user", "content": user_message})
            chat_history.append({"role": "assistant", "content": response_text})

            # Save in database
            db = SessionLocal()
            try:
                db_conv = db.query(DBConversation).filter(DBConversation.paper_id == active_paper_id).first()
                if not db_conv:
                    db_conv = DBConversation(
                        conversation_id=str(uuid.uuid4()),
                        paper_id=active_paper_id,
                        messages=[],
                        created=datetime.utcnow()
                    )
                    db.add(db_conv)
                    db.commit()
                    db.refresh(db_conv)
                
                msgs = list(db_conv.messages or [])
                msgs.append({"role": "user", "content": user_message})
                msgs.append({"role": "assistant", "content": response_text, "sources": sources})
                db_conv.messages = msgs
                db_conv.updated = datetime.utcnow()
                db.commit()
            finally:
                db.close()

            # Send back to WebSocket client
            await websocket.send_json({
                "response": response_text,
                "sources": sources,
            })

    except WebSocketDisconnect:
        logger.info(f"WebSocket chat session closed.")
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        try:
            await websocket.send_json({"error": str(e)})
        except Exception:
            pass
