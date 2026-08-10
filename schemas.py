from pydantic import BaseModel,Field
from datetime import datetime

class ChatRequest(BaseModel):
    question:str
    session_id:str="default"

class RetrievalReference(BaseModel):
    source:str
    chunk_id:str
    distance:float

class ChatResponse(BaseModel):
    answer:str
    matched_keyword:str|None
    sources:list[str] = Field(default_factory=list)
    references:list[RetrievalReference] = Field(
        default_factory=list
    )


class MessageResponse(BaseModel):
    id:int
    session_id:str
    role:str
    content:str
    created_at:datetime


class DocumentUploadResponse(BaseModel):
    filename:str
    message:str
    reindex_required:bool

    