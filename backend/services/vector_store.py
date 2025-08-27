import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
import uuid
import os

class VectorStore:
    """Service for storing and searching PDF content using ChromaDB"""
    
    def __init__(self):
        self.client = None
        self.collection = None
        self.embedding_model = None
        self.collection_name = "medical_documents"
    
    async def initialize(self):
        """Initialize ChromaDB and embedding model"""
        try:
            # Initialize ChromaDB client
            self.client = chromadb.Client(Settings(
                chroma_db_impl="duckdb+parquet",
                persist_directory="./chroma_db"
            ))
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Medical documents and remedies"}
            )
            
            # Initialize embedding model
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            print("Vector store initialized successfully")
        
        except Exception as e:
            raise Exception(f"Error initializing vector store: {str(e)}")
    
    async def store_document(self, session_id: str, filename: str, content: List[Dict[str, str]]) -> str:
        """Store document content in vector database"""
        try:
            document_id = str(uuid.uuid4())
            
            # Prepare data for storage
            documents = []
            metadatas = []
            ids = []
            
            for idx, chunk in enumerate(content):
                chunk_id = f"{document_id}_{idx}"
                
                documents.append(chunk['content'])
                metadatas.append({
                    'session_id': session_id,
                    'document_id': document_id,
                    'filename': filename,
                    'page': chunk['page'],
                    'medical_relevance': chunk['medical_relevance'],
                    'chunk_index': idx
                })
                ids.append(chunk_id)
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(documents).tolist()
            
            # Store in ChromaDB
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids,
                embeddings=embeddings
            )
            
            return document_id
        
        except Exception as e:
            raise Exception(f"Error storing document: {str(e)}")
    
    async def search(self, session_id: str, query: str, top_k: int = 5) -> List[Dict]:
        """Search for relevant content in the vector database"""
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query]).tolist()[0]
            
            # Search in ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where={"session_id": session_id},
                include=['documents', 'metadatas', 'distances']
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i in range(len(results['documents'][0])):
                    # Convert distance to similarity score (lower distance = higher similarity)
                    distance = results['distances'][0][i]
                    similarity_score = max(0, 1 - distance)  # Convert to 0-1 scale
                    
                    formatted_results.append({
                        'content': results['documents'][0][i],
                        'page': results['metadatas'][0][i]['page'],
                        'filename': results['metadatas'][0][i]['filename'],
                        'medical_relevance': results['metadatas'][0][i]['medical_relevance'],
                        'score': similarity_score,
                        'distance': distance
                    })
            
            # Sort by combined score (similarity + medical relevance)
            formatted_results.sort(
                key=lambda x: (x['score'] * 0.7 + x['medical_relevance'] * 0.3),
                reverse=True
            )
            
            return formatted_results
        
        except Exception as e:
            raise Exception(f"Error searching vector store: {str(e)}")
    
    async def delete_session_data(self, session_id: str):
        """Delete all data for a specific session"""
        try:
            # Get all documents for this session
            results = self.collection.get(
                where={"session_id": session_id},
                include=['metadatas']
            )
            
            if results['ids']:
                # Delete all documents for this session
                self.collection.delete(ids=results['ids'])
                print(f"Deleted {len(results['ids'])} documents for session {session_id}")
        
        except Exception as e:
            print(f"Error deleting session data: {str(e)}")
    
    async def get_document_stats(self, session_id: str) -> Dict:
        """Get statistics about stored documents for a session"""
        try:
            results = self.collection.get(
                where={"session_id": session_id},
                include=['metadatas']
            )
            
            if not results['ids']:
                return {"total_chunks": 0, "pages": 0}
            
            pages = set()
            for metadata in results['metadatas']:
                pages.add(metadata['page'])
            
            return {
                "total_chunks": len(results['ids']),
                "pages": len(pages),
                "filename": results['metadatas'][0]['filename'] if results['metadatas'] else None
            }
        
        except Exception as e:
            return {"error": str(e)}