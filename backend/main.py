from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
import uuid
import asyncio

from services.pdf_processor import PDFProcessor
from services.simple_vector_store import SimpleVectorStore
from services.ai_service import AIService
from services.medical_apis import MedicalAPIService
from services.safety_service import SafetyService, RiskLevel
from models.chat_models import ChatRequest, ChatResponse, SessionInfo

load_dotenv()

app = FastAPI(title="Patient Care Chatbot API", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
pdf_processor = PDFProcessor()
vector_store = SimpleVectorStore()
ai_service = AIService()
medical_api_service = MedicalAPIService()
safety_service = SafetyService()

# In-memory session storage (use Redis in production)
sessions = {}

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    await vector_store.initialize()
    print("Patient Care Chatbot API started successfully")

@app.get("/")
async def root():
    return {"message": "Patient Care Chatbot API is running"}

@app.post("/api/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """Upload and process PDF document"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    try:
        # Generate unique session ID
        session_id = str(uuid.uuid4())
        
        # Process PDF
        content = await file.read()
        extracted_text = await pdf_processor.extract_text(content)
        
        # Store in vector database
        document_id = await vector_store.store_document(
            session_id=session_id,
            filename=file.filename,
            content=extracted_text
        )
        
        # Create session
        sessions[session_id] = {
            "document_id": document_id,
            "filename": file.filename,
            "patient_age": None,
            "chat_history": []
        }
        
        return {
            "session_id": session_id,
            "message": f"PDF '{file.filename}' uploaded and processed successfully",
            "document_id": document_id
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """Handle chat messages with PDF search and AI fallback"""
    session_id = request.session_id
    
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    
    try:
        # Check if patient age is provided
        if session["patient_age"] is None and not request.patient_age:
            return ChatResponse(
                message="I need to know your age to provide appropriate medical recommendations. Please provide your age.",
                sources=[],
                requires_age=True
            )
        
        # Update patient age if provided
        if request.patient_age:
            session["patient_age"] = request.patient_age
        
        # Safety assessment
        safety_assessment = safety_service.assess_safety_risk(
            request.message, 
            session["patient_age"]
        )
        
        # Handle emergency situations
        if safety_assessment['risk_level'] == RiskLevel.EMERGENCY:
            return ChatResponse(
                message=safety_assessment['emergency_response'],
                sources=[],
                requires_age=False
            )
        
        # Handle high-risk situations
        if safety_assessment['risk_level'] == RiskLevel.HIGH:
            crisis_message = safety_assessment.get('emergency_response', 
                "I'm concerned about your safety. Please contact a healthcare professional or crisis helpline immediately.")
            return ChatResponse(
                message=crisis_message,
                sources=[],
                requires_age=False
            )
        
        # Search PDF content first
        pdf_results = await vector_store.search(
            session_id=session_id,
            query=request.message,
            top_k=3
        )
        
        print(f"DEBUG: PDF search results: {len(pdf_results)} results")
        for i, result in enumerate(pdf_results):
            print(f"DEBUG: Result {i}: score={result.get('score', 0)}, content={result.get('content', '')[:100]}...")
        
        # Determine if PDF results are sufficient
        pdf_confidence = max([result.get("score", 0) for result in pdf_results]) if pdf_results else 0
        print(f"DEBUG: PDF confidence: {pdf_confidence}")
        
        response_sources = []
        combined_context = ""
        
        # Add PDF results if confident enough
        if pdf_confidence > 0.3 and pdf_results:
            for result in pdf_results:
                combined_context += f"From PDF (Page {result.get('page', 'N/A')}): {result['content']}\n\n"
                response_sources.append({
                    "type": "pdf",
                    "content": result['content'][:200] + "...",
                    "page": result.get('page', 'N/A'),
                    "confidence": result.get('score', 0)
                })
        
        # Fallback to AI-powered medical databases if needed
        if pdf_confidence < 0.5:
            external_results = await medical_api_service.search_medical_info(
                query=request.message,
                patient_age=session["patient_age"]
            )
            
            for result in external_results:
                combined_context += f"From {result['source']}: {result['content']}\n\n"
                response_sources.append({
                    "type": "external",
                    "source": result['source'],
                    "content": result['content'][:200] + "...",
                    "url": result.get('url', '')
                })
        
        # Generate AI response
        ai_response = await ai_service.generate_response(
            user_message=request.message,
            context=combined_context,
            patient_age=session["patient_age"],
            chat_history=session["chat_history"]
        )
        
        # Apply safety filters to the response
        filtered_response, safety_warnings = safety_service.filter_inappropriate_content(ai_response)
        
        # Add medical disclaimer based on risk level
        medical_disclaimer = safety_service.generate_medical_disclaimer(safety_assessment['risk_level'])
        final_response = f"{filtered_response}\n\n{medical_disclaimer}"
        
        # Add safety warnings if any
        if safety_warnings:
            final_response += f"\n\n⚠️ Safety Note: {'; '.join(safety_warnings)}"
        
        # Update chat history
        session["chat_history"].append({
            "user": request.message,
            "assistant": final_response,
            "sources": response_sources
        })
        
        return ChatResponse(
            message=final_response,
            sources=response_sources,
            requires_age=False
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")

@app.get("/api/session/{session_id}")
async def get_session(session_id: str):
    """Get session information"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    return SessionInfo(
        session_id=session_id,
        filename=session["filename"],
        patient_age=session["patient_age"],
        chat_count=len(session["chat_history"])
    )

@app.delete("/api/session/{session_id}")
async def delete_session(session_id: str):
    """Delete session and associated data"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Clean up vector store
    await vector_store.delete_session_data(session_id)
    
    # Remove from sessions
    del sessions[session_id]
    
    return {"message": "Session deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)