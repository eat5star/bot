import openai
import os
from typing import List, Dict, Optional
import json

class AIService:
    """Service for AI-powered response generation and medical information processing"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "demo_key")
        self.test_mode = self.api_key.startswith("demo_key")
        
        if not self.test_mode:
            self.client = openai.OpenAI(api_key=self.api_key)
        else:
            self.client = None
        self.model = "gpt-3.5-turbo"
        
        self.system_prompt = """You are a helpful medical information assistant. Your role is to provide informative responses about medical conditions and treatments based on the provided context.

IMPORTANT GUIDELINES:
1. Always prioritize information from uploaded PDF documents when available
2. Provide age-appropriate recommendations based on the patient's age
3. Include clear source attribution for all information
4. Always include medical disclaimers
5. Never provide emergency medical advice - redirect to healthcare professionals
6. Be empathetic and clear in your responses
7. If information is insufficient, clearly state limitations

RESPONSE FORMAT:
- Start with age-appropriate greeting
- Provide information from PDF sources first (with page references)
- Add external medical database information if available
- Include appropriate warnings and precautions
- End with medical disclaimer

EMERGENCY DETECTION:
If the user mentions emergency symptoms (chest pain, difficulty breathing, severe bleeding, loss of consciousness, etc.), immediately advise seeking emergency medical care."""
    
    async def generate_response(
        self, 
        user_message: str, 
        context: str, 
        patient_age: int,
        chat_history: List[Dict] = None
    ) -> str:
        """Generate AI response based on context and patient information"""
        
        try:
            # Check for emergency keywords
            emergency_keywords = [
                'chest pain', 'can\'t breathe', 'difficulty breathing', 'severe bleeding',
                'unconscious', 'heart attack', 'stroke', 'severe pain', 'emergency',
                'urgent', 'critical', 'life threatening'
            ]
            
            if any(keyword in user_message.lower() for keyword in emergency_keywords):
                return self._generate_emergency_response()
            
            # Build conversation context
            conversation_context = self._build_conversation_context(chat_history)
            
            # Create age-specific context
            age_context = self._get_age_context(patient_age)
            
            # Prepare the prompt
            prompt = f"""
Patient Age: {patient_age} years
{age_context}

User Question: {user_message}

Available Medical Information:
{context}

Previous Conversation:
{conversation_context}

Please provide a helpful, age-appropriate response with clear source attribution and medical disclaimers.
"""
            
            print(f"DEBUG: Test mode: {self.test_mode}, API key: {self.api_key[:10]}...")
            if self.test_mode:
                return self._generate_test_response(user_message, context, patient_age)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,  # Lower temperature for more consistent medical advice
                max_tokens=800
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            return f"I apologize, but I'm experiencing technical difficulties. Please consult with a healthcare professional for medical advice. Error: {str(e)}"
    
    def _generate_test_response(self, user_message: str, context: str, patient_age: int) -> str:
        """Generate a test response when OpenAI API is not available"""
        print(f"DEBUG: Using test mode response for message: {user_message}")
        
        # Check if we have PDF context
        if context and len(context.strip()) > 0:
            response = f"Based on your age ({patient_age} years) and the uploaded medical documents:\n\n"
            response += "📄 **From your PDF:**\n"
            
            # Simple keyword matching for common conditions
            if "headache" in user_message.lower():
                if patient_age >= 18:
                    response += "- For tension headaches: Acetaminophen 500-1000mg every 6 hours\n"
                    response += "- Ibuprofen 200-400mg every 6-8 hours\n"
                    response += "- Apply cold or warm compress\n"
                    response += "- Rest in quiet, dark room\n"
                else:
                    response += "- Children's acetaminophen or ibuprofen (age-appropriate dosing)\n"
                    response += "- Rest in quiet environment\n"
                    response += "- Ensure adequate hydration\n"
            
            elif "cold" in user_message.lower() or "cough" in user_message.lower():
                if patient_age >= 18:
                    response += "- Rest: Get plenty of sleep and avoid strenuous activities\n"
                    response += "- Hydration: Drink 8-10 glasses of water daily\n"
                    response += "- Pain Relief: Acetaminophen 500-1000mg every 6-8 hours\n"
                elif patient_age >= 2:
                    response += "- Rest: Ensure adequate sleep\n"
                    response += "- Hydration: Encourage frequent fluid intake\n"
                    response += "- Children's acetaminophen based on weight\n"
                else:
                    response += "- **Consult pediatrician immediately**\n"
                    response += "- Saline drops for nasal congestion\n"
                    response += "- Cool-mist humidifier\n"
            
            elif "stomach" in user_message.lower() or "nausea" in user_message.lower():
                response += "- BRAT diet (Bananas, Rice, Applesauce, Toast)\n"
                response += "- Clear fluids and gradual return to normal diet\n"
                response += "- Avoid dairy and fatty foods initially\n"
            
            else:
                response += "- General recommendations found in your uploaded document\n"
                response += "- Age-appropriate treatment options available\n"
            
            response += "\n🌐 **Additional medical guidance:**\n"
            response += "- Monitor symptoms and seek medical attention if they worsen\n"
            response += "- Stay hydrated and get adequate rest\n"
            
            if patient_age < 2:
                response += "- **Important:** Always consult your pediatrician for infants\n"
            elif patient_age < 18:
                response += "- Use only pediatric formulations and dosing\n"
            elif patient_age >= 65:
                response += "- Consider consulting healthcare provider for dosage adjustments\n"
            
        else:
            response = f"I understand you're asking about medical concerns (age: {patient_age} years). "
            response += "While I don't have specific PDF documents uploaded for reference, I recommend:\n\n"
            response += "🏥 **General guidance:**\n"
            response += "- Consult with a healthcare professional for proper diagnosis\n"
            response += "- Consider uploading relevant medical documents for more specific guidance\n"
            response += "- Monitor your symptoms and seek immediate care if they worsen\n"
        
        response += "\n⚠️ **Medical Disclaimer:** This information is for educational purposes only and should not replace professional medical advice. Always consult with a qualified healthcare provider before making medical decisions."
        
        return response
    
    def _generate_emergency_response(self) -> str:
        """Generate response for emergency situations"""
        return """🚨 **EMERGENCY MEDICAL SITUATION DETECTED** 🚨

If you are experiencing a medical emergency, please:

1. **Call emergency services immediately** (911 in the US, or your local emergency number)
2. **Seek immediate medical attention** at the nearest emergency room
3. **Do not delay** - emergency symptoms require professional medical care

This chatbot cannot provide emergency medical advice. Your safety is the top priority.

If this is not an emergency, please rephrase your question and I'll be happy to help with general medical information."""
    
    def _build_conversation_context(self, chat_history: List[Dict]) -> str:
        """Build context from previous conversation"""
        if not chat_history:
            return "No previous conversation."
        
        context_parts = []
        # Include last 3 exchanges to maintain context without overwhelming the prompt
        recent_history = chat_history[-3:] if len(chat_history) > 3 else chat_history
        
        for exchange in recent_history:
            context_parts.append(f"User: {exchange['user']}")
            context_parts.append(f"Assistant: {exchange['assistant'][:200]}...")
        
        return "\n".join(context_parts)
    
    def _get_age_context(self, age: int) -> str:
        """Get age-specific medical context"""
        if age < 2:
            return "INFANT (0-2 years): Requires specialized pediatric care. All medications and treatments must be infant-appropriate."
        elif age < 12:
            return "CHILD (2-12 years): Pediatric dosing required. Many adult medications are not suitable."
        elif age < 18:
            return "ADOLESCENT (12-18 years): Transitional care considerations. Some adult treatments may apply with modifications."
        elif age < 65:
            return "ADULT (18-65 years): Standard adult medical recommendations apply."
        else:
            return "SENIOR (65+ years): May require adjusted dosing due to age-related changes in metabolism and organ function."
    
    async def extract_medical_entities(self, text: str) -> Dict:
        """Extract medical entities from text using AI"""
        try:
            prompt = f"""
Extract medical entities from the following text and return as JSON:

Text: {text}

Please identify:
- conditions: medical conditions or diseases mentioned
- treatments: treatments, medications, or remedies
- symptoms: symptoms described
- dosages: any dosage information
- age_groups: any age-specific information

Return as JSON format only.
"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a medical text analysis assistant. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=300
            )
            
            return json.loads(response.choices[0].message.content)
        
        except Exception as e:
            return {"error": f"Failed to extract entities: {str(e)}"}
    
    async def assess_information_confidence(self, query: str, available_info: str) -> float:
        """Assess how well the available information answers the query"""
        try:
            prompt = f"""
Rate how well the available information answers the user's query on a scale of 0.0 to 1.0.

User Query: {query}
Available Information: {available_info}

Consider:
- Relevance to the query
- Completeness of information
- Medical accuracy indicators
- Specificity to the condition/treatment asked about

Return only a number between 0.0 and 1.0.
"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a medical information assessment assistant. Return only a confidence score as a decimal number."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=10
            )
            
            try:
                confidence = float(response.choices[0].message.content.strip())
                return max(0.0, min(1.0, confidence))  # Ensure 0-1 range
            except ValueError:
                return 0.5  # Default moderate confidence
        
        except Exception:
            return 0.5  # Default moderate confidence on error