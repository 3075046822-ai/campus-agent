from sqlalchemy import select
from database import SessionLocal
from models import Message


def save_message(session_id,role,content):
    with SessionLocal() as session:
        message = Message(
            session_id=session_id,
            role=role,
            content=content,
        )

        session.add(message)
        session.commit()
        session.refresh(message)

        return message.id

def get_messages(session_id):
    with SessionLocal() as session:
        statement= (
            select(Message)
            .where(Message.session_id==session_id)
            .order_by(Message.id.asc())
        )
        messages = session.scalars(statement).all()
        return [
            {
            "id":message.id,
            "session_id":message.session_id,
            "role":message.role,
            "content":message.content,
            "created_at":message.created_at
            }
            for message in messages
        ]


