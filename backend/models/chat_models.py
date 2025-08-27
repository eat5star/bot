from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class ChatRequest(BaseModel):
    session_id: str
    message: str
    patient_age: Optional[int] = None

class Source(BaseModel):
    type: str  # "pdf" or "external"
    content: str
    source: Optional[str] = None
    page: Optional[str] = None
    url: Optional[str] = None
    confidence: Optional[float] = None

class ChatResponse(BaseModel):
    message: str
    sources: List[Source]
    requires_age: bool = False

class SessionInfo(BaseModel):
    session_id: str
    filename: str
    patient_age: Optional[int]
    chat_count: int

class PDFUploadResponse(BaseModel):
    session_id: str
    message: str
    document_id: str