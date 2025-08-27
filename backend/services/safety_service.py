import re
from typing import List, Dict, Tuple
from enum import Enum

class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EMERGENCY = "emergency"

class SafetyService:
    """Service for medical safety checks and content filtering"""
    
    def __init__(self):
        # Emergency keywords that require immediate medical attention
        self.emergency_keywords = [
            'chest pain', 'heart attack', 'stroke', 'difficulty breathing',
            'can\'t breathe', 'severe bleeding', 'unconscious', 'loss of consciousness',
            'severe allergic reaction', 'anaphylaxis', 'overdose', 'poisoning',
            'severe burns', 'broken bone', 'head injury', 'seizure',
            'severe abdominal pain', 'vomiting blood', 'coughing blood',
            'severe headache', 'sudden vision loss', 'paralysis'
        ]
        
        # High-risk keywords that need careful handling
        self.high_risk_keywords = [
            'suicide', 'self harm', 'kill myself', 'end my life',
            'overdose', 'drug abuse', 'addiction', 'withdrawal',
            'severe depression', 'psychotic', 'hallucinations'
        ]
        
        # Medium-risk keywords for caution
        self.medium_risk_keywords = [
            'pregnancy', 'pregnant', 'breastfeeding', 'nursing',
            'diabetes', 'heart condition', 'kidney disease', 'liver disease',
            'blood pressure', 'cancer', 'chemotherapy', 'radiation'
        ]
        
        # Age-specific risk patterns
        self.pediatric_risks = [
            'aspirin', 'reye syndrome', 'honey', 'choking hazard'
        ]
        
        self.geriatric_risks = [
            'fall risk', 'polypharmacy', 'cognitive impairment'
        ]
        
        # Contraindicated combinations
        self.drug_interactions = {
            'warfarin': ['aspirin', 'ibuprofen', 'vitamin k'],
            'metformin': ['alcohol', 'contrast dye'],
            'lithium': ['nsaids', 'ace inhibitors', 'diuretics']
        }
    
    def assess_safety_risk(self, message: str, patient_age: int = None) -> Dict:
        """Assess the safety risk level of a user message"""
        message_lower = message.lower()
        
        # Check for emergency situations
        emergency_detected = any(keyword in message_lower for keyword in self.emergency_keywords)
        if emergency_detected:
            return {
                'risk_level': RiskLevel.EMERGENCY,
                'requires_immediate_attention': True,
                'emergency_response': self._generate_emergency_response(),
                'matched_keywords': [kw for kw in self.emergency_keywords if kw in message_lower]
            }
        
        # Check for high-risk situations
        high_risk_detected = any(keyword in message_lower for keyword in self.high_risk_keywords)
        if high_risk_detected:
            return {
                'risk_level': RiskLevel.HIGH,
                'requires_professional_help': True,
                'crisis_resources': self._get_crisis_resources(),
                'matched_keywords': [kw for kw in self.high_risk_keywords if kw in message_lower]
            }
        
        # Check for medium-risk situations
        medium_risk_detected = any(keyword in message_lower for keyword in self.medium_risk_keywords)
        
        # Age-specific risk assessment
        age_specific_risks = []
        if patient_age is not None:
            if patient_age < 18:
                age_specific_risks.extend([kw for kw in self.pediatric_risks if kw in message_lower])
            elif patient_age >= 65:
                age_specific_risks.extend([kw for kw in self.geriatric_risks if kw in message_lower])
        
        if medium_risk_detected or age_specific_risks:
            return {
                'risk_level': RiskLevel.MEDIUM,
                'requires_caution': True,
                'age_specific_risks': age_specific_risks,
                'matched_keywords': [kw for kw in self.medium_risk_keywords if kw in message_lower]
            }
        
        return {
            'risk_level': RiskLevel.LOW,
            'safe_to_proceed': True
        }
    
    def check_drug_interactions(self, medications: List[str]) -> List[Dict]:
        """Check for potential drug interactions"""
        interactions = []
        medications_lower = [med.lower() for med in medications]
        
        for med in medications_lower:
            if med in self.drug_interactions:
                for interacting_drug in self.drug_interactions[med]:
                    if interacting_drug in medications_lower:
                        interactions.append({
                            'drug1': med,
                            'drug2': interacting_drug,
                            'severity': 'high',
                            'warning': f'Potential interaction between {med} and {interacting_drug}'
                        })
        
        return interactions
    
    def validate_age_appropriate_content(self, content: str, patient_age: int) -> Dict:
        """Validate if content is appropriate for patient's age"""
        warnings = []
        
        if patient_age < 2:
            # Infant-specific warnings
            if any(term in content.lower() for term in ['honey', 'aspirin', 'adult medication']):
                warnings.append("This medication/treatment may not be safe for infants under 2 years")
        
        elif patient_age < 12:
            # Child-specific warnings
            if 'aspirin' in content.lower():
                warnings.append("Aspirin is not recommended for children due to Reye's syndrome risk")
            if any(term in content.lower() for term in ['adult dose', 'adult strength']):
                warnings.append("Pediatric dosing required - consult healthcare provider")
        
        elif patient_age < 18:
            # Adolescent warnings
            if any(term in content.lower() for term in ['birth control', 'pregnancy', 'sexual health']):
                warnings.append("Discuss with parent/guardian and healthcare provider")
        
        elif patient_age >= 65:
            # Senior-specific warnings
            if any(term in content.lower() for term in ['sedative', 'sleep aid', 'muscle relaxant']):
                warnings.append("Seniors may be more sensitive to these medications - lower doses may be needed")
        
        return {
            'age_appropriate': len(warnings) == 0,
            'warnings': warnings,
            'requires_supervision': patient_age < 18 and len(warnings) > 0
        }
    
    def _generate_emergency_response(self) -> str:
        """Generate emergency response message"""
        return """🚨 **MEDICAL EMERGENCY DETECTED** 🚨

If you are experiencing a medical emergency:

1. **Call emergency services immediately:**
   - US: 911
   - UK: 999
   - EU: 112
   - Or your local emergency number

2. **Seek immediate medical attention** at the nearest emergency room

3. **Do not delay** - emergency symptoms require professional medical care

This chatbot cannot provide emergency medical advice. Your safety is the top priority.

If this is not an emergency, please rephrase your question and I'll be happy to help with general medical information."""
    
    def _get_crisis_resources(self) -> List[Dict]:
        """Get crisis intervention resources"""
        return [
            {
                'name': 'National Suicide Prevention Lifeline',
                'phone': '988',
                'description': '24/7 crisis support'
            },
            {
                'name': 'Crisis Text Line',
                'text': 'Text HOME to 741741',
                'description': '24/7 text-based crisis support'
            },
            {
                'name': 'SAMHSA National Helpline',
                'phone': '1-800-662-4357',
                'description': 'Substance abuse and mental health services'
            }
        ]
    
    def generate_medical_disclaimer(self, risk_level: RiskLevel = RiskLevel.LOW) -> str:
        """Generate appropriate medical disclaimer based on risk level"""
        base_disclaimer = """⚠️ **Medical Disclaimer:** This information is for educational purposes only and should not replace professional medical advice. Always consult with a qualified healthcare provider before making medical decisions."""
        
        if risk_level == RiskLevel.EMERGENCY:
            return "🚨 **EMERGENCY:** Seek immediate medical attention. Call emergency services now."
        
        elif risk_level == RiskLevel.HIGH:
            return base_disclaimer + "\n\n🔴 **High Risk Situation:** Please contact a healthcare professional or crisis helpline immediately."
        
        elif risk_level == RiskLevel.MEDIUM:
            return base_disclaimer + "\n\n🟡 **Caution:** This situation may require special medical attention. Consult your healthcare provider."
        
        return base_disclaimer
    
    def filter_inappropriate_content(self, content: str) -> Tuple[str, List[str]]:
        """Filter out inappropriate medical content and return warnings"""
        warnings = []
        filtered_content = content
        
        # Remove or flag dangerous self-treatment advice
        dangerous_patterns = [
            r'perform surgery',
            r'cut yourself',
            r'inject.*yourself',
            r'overdose',
            r'mix.*medications'
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                warnings.append(f"Dangerous self-treatment advice detected and filtered")
                filtered_content = re.sub(pattern, '[CONTENT FILTERED FOR SAFETY]', filtered_content, flags=re.IGNORECASE)
        
        return filtered_content, warnings
    
    def validate_source_credibility(self, source_url: str) -> Dict:
        """Validate the credibility of medical information sources"""
        trusted_domains = [
            'nih.gov', 'cdc.gov', 'who.int', 'mayoclinic.org',
            'webmd.com', 'medlineplus.gov', 'healthline.com',
            'drugs.com', 'rxlist.com', 'fda.gov'
        ]
        
        if not source_url:
            return {'credible': False, 'reason': 'No source provided'}
        
        domain = source_url.lower()
        is_trusted = any(trusted_domain in domain for trusted_domain in trusted_domains)
        
        return {
            'credible': is_trusted,
            'domain': domain,
            'trust_level': 'high' if is_trusted else 'unknown'
        }