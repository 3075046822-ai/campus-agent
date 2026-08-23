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

def get_messages(
    session_id: str,
    limit: int | None = None,
) -> list[dict]:
    with SessionLocal() as session:
        if limit is None:
            statement = (
                select(Message)
                .where(
                    Message.session_id
                    == session_id
                )
                .order_by(Message.id.asc())
            )
        else:
            statement = (
                select(Message)
                .where(
                    Message.session_id
                    == session_id
                )
                .order_by(Message.id.desc())
                .limit(limit)
            )

        messages = (
            session.scalars(statement).all()
        )

        if limit is not None:
            messages = list(
                reversed(messages)
            )

        return [
            {
                "id": message.id,
                "session_id": message.session_id,
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at,
            }
            for message in messages
        ]


def save_exchange(
    *,
    session_id: str,
    user_content: str,
    assistant_content: str,
) -> None:
    with SessionLocal() as session:
        user_message = Message(
            session_id=session_id,
            role="user",
            content=user_content,
        )

        assistant_message = Message(
            session_id=session_id,
            role="assistant",
            content=assistant_content,
        )

        try:
            session.add_all(
                [
                    user_message,
                    assistant_message,
                ]
            )

            session.commit()

        except Exception:
            session.rollback()
            raise
