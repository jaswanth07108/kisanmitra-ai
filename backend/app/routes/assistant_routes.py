from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.orm_models import ChatMessage, Farmer
from app.models.schemas import AssistantChatRequest
from app.services.assistant_service import ask_farming_assistant
from app.services.auth_service import get_current_farmer

router = APIRouter(prefix="/api/assistant", tags=["AI Farming Assistant"])


@router.post("/chat")
async def chat_with_assistant(
    payload: AssistantChatRequest,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    district = payload.district or farmer.district or "Lucknow"
    user_msg = ChatMessage(
        farmer_id=farmer.id,
        role="user",
        language=payload.language,
        message=payload.message.strip(),
        ai_mode="user_input",
    )
    db.add(user_msg)
    db.flush()

    reply_text, ai_mode = await ask_farming_assistant(
        message=payload.message.strip(),
        language=payload.language,
        district=district,
    )

    bot_msg = ChatMessage(
        farmer_id=farmer.id,
        role="assistant",
        language=payload.language,
        message=reply_text,
        ai_mode=ai_mode,
    )
    db.add(bot_msg)
    db.commit()
    db.refresh(bot_msg)

    return {
        "id": bot_msg.id,
        "role": "assistant",
        "language": payload.language,
        "message": reply_text,
        "ai_mode": ai_mode,
        "is_live_ai": ai_mode.startswith("gemini_live"),
        "created_at": bot_msg.created_at,
    }


@router.get("/history")
def get_chat_history(
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.farmer_id == farmer.id)
        .order_by(ChatMessage.created_at.asc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": m.id,
            "role": m.role,
            "language": m.language,
            "message": m.message,
            "ai_mode": m.ai_mode,
            "is_live_ai": m.ai_mode.startswith("gemini_live"),
            "created_at": m.created_at,
        }
        for m in messages
    ]


@router.delete("/history", status_code=204)
def clear_chat_history(
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    db.query(ChatMessage).filter(ChatMessage.farmer_id == farmer.id).delete()
    db.commit()
