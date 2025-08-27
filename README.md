# Patient Care Chatbot

A comprehensive patient care chatbot that provides personalized medical remedies by extracting information from uploaded PDF documents and falling back to AI-powered medical databases when needed.

## Features

- **PDF Document Processing**: Upload and extract medical information from PDF documents
- **Vector Search**: Semantic search through PDF content using embeddings
- **AI Fallback**: Query trusted medical APIs when PDF lacks information
- **Age-Appropriate Care**: Collects patient age for personalized recommendations
- **Safety First**: Medical disclaimers and emergency detection
- **Source Attribution**: Clear marking of information sources

## Architecture

- **Backend**: Python with FastAPI
- **Frontend**: React with modern UI
- **Vector Database**: ChromaDB for PDF content storage
- **AI Integration**: OpenAI GPT for natural language processing
- **Medical APIs**: Integration with OpenFDA, NIH, and other trusted sources

## Setup

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## Safety Notice

This application provides informational content only and should not replace professional medical advice. Always consult healthcare professionals before following any medical recommendations.