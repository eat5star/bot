from typing import List, Dict, Optional
import json
import os
import re

class SimpleVectorStore:
    """Simple in-memory vector store for PDF content"""
    
    def __init__(self):
        self.documents = {}  # session_id -> list of documents
        self.storage_dir = "./simple_vector_db"
        os.makedirs(self.storage_dir, exist_ok=True)
    
    async def initialize(self):
        """Initialize the vector store"""
        print("Simple vector store initialized successfully")
    
    async def store_document(self, session_id: str, filename: str, content: List[Dict[str, str]]) -> str:
        """Store document content in vector database"""
        try:
            document_id = f"doc_{session_id}"
            
            # Store documents
            self.documents[session_id] = []
            
            for idx, chunk in enumerate(content):
                doc_entry = {
                    'id': f"{document_id}_{idx}",
                    'content': chunk['content'],
                    'page': chunk['page'],
                    'filename': filename,
                    'medical_relevance': chunk['medical_relevance'],
                    'chunk_index': idx
                }
                self.documents[session_id].append(doc_entry)
            
            # Save to disk for persistence
            self._save_session_data(session_id)
            
            return document_id
        
        except Exception as e:
            raise Exception(f"Error storing document: {str(e)}")
    
    async def search(self, session_id: str, query: str, top_k: int = 5) -> List[Dict]:
        """Search for relevant content"""
        try:
            if session_id not in self.documents:
                return []
            
            documents = self.documents[session_id]
            
            if not documents:
                return []
            
            # Simple text matching
            query_lower = query.lower()
            query_words = set(query_lower.split())
            
            scored_docs = []
            for doc in documents:
                content_lower = doc['content'].lower()
                content_words = set(content_lower.split())
                
                # Calculate word overlap score
                overlap = len(query_words.intersection(content_words))
                total_words = len(query_words)
                
                if total_words > 0:
                    score = overlap / total_words
                    # Boost by medical relevance
                    final_score = score * 0.7 + doc['medical_relevance'] * 0.3
                    
                    # Additional scoring for exact phrase matches
                    if query_lower in content_lower:
                        final_score += 0.3
                    
                    scored_docs.append({
                        'content': doc['content'],
                        'page': doc['page'],
                        'filename': doc['filename'],
                        'medical_relevance': doc['medical_relevance'],
                        'score': final_score,
                        'distance': 1 - final_score
                    })
            
            # Sort by score and return top results
            scored_docs.sort(key=lambda x: x['score'], reverse=True)
            return scored_docs[:top_k]
        
        except Exception as e:
            raise Exception(f"Error searching vector store: {str(e)}")
    
    async def delete_session_data(self, session_id: str):
        """Delete all data for a specific session"""
        try:
            if session_id in self.documents:
                del self.documents[session_id]
            
            # Remove from disk
            session_file = os.path.join(self.storage_dir, f"{session_id}.json")
            if os.path.exists(session_file):
                os.remove(session_file)
                
            print(f"Deleted data for session {session_id}")
        
        except Exception as e:
            print(f"Error deleting session data: {str(e)}")
    
    def _save_session_data(self, session_id: str):
        """Save session data to disk"""
        try:
            session_file = os.path.join(self.storage_dir, f"{session_id}.json")
            data = {
                'documents': self.documents.get(session_id, [])
            }
            
            with open(session_file, 'w') as f:
                json.dump(data, f, indent=2)
        
        except Exception as e:
            print(f"Error saving session data: {str(e)}")
    
    def _load_session_data(self, session_id: str):
        """Load session data from disk"""
        try:
            session_file = os.path.join(self.storage_dir, f"{session_id}.json")
            if os.path.exists(session_file):
                with open(session_file, 'r') as f:
                    data = json.load(f)
                
                self.documents[session_id] = data.get('documents', [])
        
        except Exception as e:
            print(f"Error loading session data: {str(e)}")
    
    async def get_document_stats(self, session_id: str) -> Dict:
        """Get statistics about stored documents for a session"""
        try:
            if session_id not in self.documents:
                return {"total_chunks": 0, "pages": 0}
            
            documents = self.documents[session_id]
            pages = set()
            for doc in documents:
                pages.add(doc['page'])
            
            return {
                "total_chunks": len(documents),
                "pages": len(pages),
                "filename": documents[0]['filename'] if documents else None
            }
        
        except Exception as e:
            return {"error": str(e)}