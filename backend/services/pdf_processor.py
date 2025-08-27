import PyPDF2
import io
from typing import List, Dict
import re

class PDFProcessor:
    """Service for processing PDF documents and extracting medical information"""
    
    def __init__(self):
        self.medical_keywords = [
            'treatment', 'remedy', 'medication', 'dosage', 'symptoms', 'diagnosis',
            'therapy', 'prescription', 'side effects', 'contraindications',
            'indication', 'administration', 'precautions', 'warnings'
        ]
    
    async def extract_text(self, pdf_content: bytes) -> List[Dict[str, str]]:
        """Extract text from PDF with page information"""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_content))
            extracted_pages = []
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                text = page.extract_text()
                if text.strip():  # Only include pages with content
                    # Clean and normalize text
                    cleaned_text = self._clean_text(text)
                    
                    # Split into chunks for better vector storage
                    chunks = self._split_into_chunks(cleaned_text, max_chunk_size=1000)
                    
                    for chunk_idx, chunk in enumerate(chunks):
                        extracted_pages.append({
                            'page': f"{page_num}-{chunk_idx + 1}",
                            'content': chunk,
                            'medical_relevance': self._calculate_medical_relevance(chunk)
                        })
            
            return extracted_pages
        
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters that might interfere with processing
        text = re.sub(r'[^\w\s\-\.\,\;\:\(\)\[\]\/\%\+\=]', '', text)
        
        # Normalize common medical abbreviations
        text = re.sub(r'\bmg\b', 'milligrams', text, flags=re.IGNORECASE)
        text = re.sub(r'\bml\b', 'milliliters', text, flags=re.IGNORECASE)
        text = re.sub(r'\btid\b', 'three times daily', text, flags=re.IGNORECASE)
        text = re.sub(r'\bbid\b', 'twice daily', text, flags=re.IGNORECASE)
        text = re.sub(r'\bqd\b', 'once daily', text, flags=re.IGNORECASE)
        
        return text.strip()
    
    def _split_into_chunks(self, text: str, max_chunk_size: int = 1000) -> List[str]:
        """Split text into manageable chunks for vector storage"""
        words = text.split()
        chunks = []
        current_chunk = []
        current_size = 0
        
        for word in words:
            word_size = len(word) + 1  # +1 for space
            
            if current_size + word_size > max_chunk_size and current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_size = word_size
            else:
                current_chunk.append(word)
                current_size += word_size
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def _calculate_medical_relevance(self, text: str) -> float:
        """Calculate how medically relevant a text chunk is"""
        text_lower = text.lower()
        keyword_count = sum(1 for keyword in self.medical_keywords if keyword in text_lower)
        
        # Calculate relevance score (0-1)
        relevance = min(keyword_count / 5.0, 1.0)  # Normalize to max of 1.0
        
        # Boost score for specific medical patterns
        if re.search(r'\d+\s*(mg|ml|mcg|g|units)', text_lower):
            relevance += 0.2  # Dosage information
        
        if re.search(r'(take|administer|apply|use)\s+\d+', text_lower):
            relevance += 0.2  # Administration instructions
        
        if re.search(r'(children|pediatric|adult|elderly|age)', text_lower):
            relevance += 0.1  # Age-specific information
        
        return min(relevance, 1.0)