from pydantic import BaseModel

class ChatRequest(BaseModel):
    question:str

class ChatResponse(BaseModel):
    answer:str
    matched_keyword:str|None