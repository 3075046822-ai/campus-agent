from pydantic import BaseModel
from datetime import datetime

class ChatRequest(BaseModel):
    question:str
    session_id:str="default"

class ChatResponse(BaseModel):
    answer:str
    matched_keyword:str|None


class MessageResponse(BaseModel):
    id:int
    session_id:str
    role:str
    content:str
    created_at:datetime