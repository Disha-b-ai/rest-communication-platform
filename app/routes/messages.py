from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models.message import Message
from ..models.user import User
from ..schemas.message_schema import MessageCreate, MessageResponse
from ..utils.security import get_current_user

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/send", response_model=MessageResponse)
def send_message(
    message: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check if receiver exists
    receiver = db.query(User).filter(User.id == message.receiver_id).first()

    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver not found")

    new_message = Message(
        sender_id=current_user.id,   # 👈 taken from JWT
        receiver_id=message.receiver_id,
        content=message.content
    )

    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    return new_message

@router.get("/conversation/{user_id}", response_model=list[MessageResponse])
def get_conversation(
    user_id: int,
    page: int = 1,
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Message).filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == user_id)) |
        ((Message.sender_id == user_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.timestamp.desc())

    messages = query.offset((page - 1) * limit).limit(limit).all()

    # Mark as read
    for msg in messages:
        if msg.receiver_id == current_user.id and not msg.is_read:
            msg.is_read = True

    db.commit()

    return messages
