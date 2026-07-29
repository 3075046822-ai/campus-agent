from datetime import datetime

from sqlalchemy import DateTime,String,Text
from sqlalchemy.orm import Mapped,mapped_column

from database import Base


class Message(Base):
    __tablename__= "message"

    id:Mapped[int]=mapped_column(
        primary_key=True,
        autoincrement = True,
    )

    session_id:Mapped[str]= mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=False,
    )