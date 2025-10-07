from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from pydantic import Field

class ChunkMetadata(BaseModel):
    user_id: str
    file_path: str

class VectorDocument(BaseModel):
    vector: List[float]
    text: str
    user_id: str
    file_path: str

class UploadResponse(BaseModel):
    status: str
    chunks_stored: int
    file_path: str

# class ChatRequest(BaseModel):
#     question: str
#     session_id: str 

# class ChatResponse(BaseModel):
#     answer: str
#     sources: Optional[List[str]] = []


# class ChatHistoryItem(BaseModel):
#     user_id: str
#     session_id: str
#     question: str
#     answer: str
#     sources: List[str]
#     timestamp: datetime
    
class FeedbackRequest(BaseModel):
    user_id: str
    session_id: str
    question: str
    answer: str
    rating: int = Field(..., ge=1, le=5)  # Rating from 1 to 5
    comment: Optional[str] = None
    
    
class ChatRequest(BaseModel):
    question: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    sources: List[str]

# class ChatHistoryItem(BaseModel):
#     question: str
#     answer: str
#     sources: Optional[List[str]] = []
#     session_id: Optional[str] = None
#     timestamp: Optional[str] = None
    
class ChatHistoryItem(BaseModel):
    question: str
    answer: str
    sources: List[str]
    session_id: Optional[str]
    timestamp: str  # ← expects string, but got datetime
