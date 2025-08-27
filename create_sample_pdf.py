from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def create_medical_pdf():
    # Create PDF document
    doc = SimpleDocTemplate("sample_medical_document.pdf", pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        textColor='darkblue'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
        textColor='darkgreen'
    )
    
    content = []
    
    # Title
    content.append(Paragraph("Medical Treatment Guide", title_style))
    content.append(Spacer(1, 12))
    
    # Common Cold Section
    content.append(Paragraph("Common Cold Treatment", heading_style))
    content.append(Paragraph("<b>Symptoms:</b> Runny nose, sore throat, cough, sneezing, mild headache, low-grade fever", styles['Normal']))
    content.append(Spacer(1, 6))
    
    content.append(Paragraph("<b>Treatment for Adults (18+ years):</b>", styles['Normal']))
    content.append(Paragraph("• Rest: Get plenty of sleep and avoid strenuous activities", styles['Normal']))
    content.append(Paragraph("• Hydration: Drink 8-10 glasses of water daily", styles['Normal']))
    content.append(Paragraph("• Pain Relief: Acetaminophen 500-1000mg every 6-8 hours (max 4000mg/day)", styles['Normal']))
    content.append(Paragraph("• Decongestants: Pseudoephedrine 30mg every 4-6 hours", styles['Normal']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("<b>Treatment for Children (2-17 years):</b>", styles['Normal']))
    content.append(Paragraph("• Rest: Ensure adequate sleep", styles['Normal']))
    content.append(Paragraph("• Hydration: Encourage frequent fluid intake", styles['Normal']))
    content.append(Paragraph("• Pain Relief: Children's acetaminophen based on weight", styles['Normal']))
    content.append(Paragraph("  - 2-3 years: 80mg every 4-6 hours", styles['Normal']))
    content.append(Paragraph("  - 4-5 years: 120mg every 4-6 hours", styles['Normal']))
    content.append(Paragraph("• Honey: For children over 1 year, 1 teaspoon before bedtime", styles['Normal']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("<b>Treatment for Infants (Under 2 years):</b>", styles['Normal']))
    content.append(Paragraph("• <b>Consult pediatrician immediately</b>", styles['Normal']))
    content.append(Paragraph("• Saline drops for nasal congestion", styles['Normal']))
    content.append(Paragraph("• Cool-mist humidifier", styles['Normal']))
    content.append(Paragraph("• <b>NO ASPIRIN:</b> Never give aspirin to children under 18", styles['Normal']))
    content.append(Spacer(1, 18))
    
    # Headache Section
    content.append(Paragraph("Headache Treatment", heading_style))
    content.append(Paragraph("<b>Tension Headache - Adults:</b>", styles['Normal']))
    content.append(Paragraph("• Acetaminophen 500-1000mg every 6 hours", styles['Normal']))
    content.append(Paragraph("• Ibuprofen 200-400mg every 6-8 hours", styles['Normal']))
    content.append(Paragraph("• Apply cold or warm compress", styles['Normal']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("<b>Migraine - Adults:</b>", styles['Normal']))
    content.append(Paragraph("• Sumatriptan 50-100mg at onset (prescription required)", styles['Normal']))
    content.append(Paragraph("• Acetaminophen 1000mg + Caffeine 65mg", styles['Normal']))
    content.append(Paragraph("• Rest in dark, quiet room", styles['Normal']))
    content.append(Spacer(1, 18))
    
    # Digestive Issues
    content.append(Paragraph("Digestive Issues", heading_style))
    content.append(Paragraph("<b>Upset Stomach - Adults:</b>", styles['Normal']))
    content.append(Paragraph("• BRAT diet (Bananas, Rice, Applesauce, Toast)", styles['Normal']))
    content.append(Paragraph("• Ginger tea or ginger supplements", styles['Normal']))
    content.append(Paragraph("• Probiotics", styles['Normal']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("<b>Diarrhea - Adults:</b>", styles['Normal']))
    content.append(Paragraph("• Oral rehydration solution", styles['Normal']))
    content.append(Paragraph("• Loperamide 2mg after each loose stool (max 8mg/day)", styles['Normal']))
    content.append(Paragraph("• BRAT diet", styles['Normal']))
    content.append(Spacer(1, 18))
    
    # Safety Information
    content.append(Paragraph("Important Safety Information", heading_style))
    content.append(Paragraph("<b>Emergency Situations - Seek Immediate Medical Care:</b>", styles['Normal']))
    content.append(Paragraph("• Difficulty breathing", styles['Normal']))
    content.append(Paragraph("• Chest pain", styles['Normal']))
    content.append(Paragraph("• Severe allergic reactions", styles['Normal']))
    content.append(Paragraph("• High fever (>103°F/39.4°C)", styles['Normal']))
    content.append(Spacer(1, 12))
    
    content.append(Paragraph("<b>Age-Specific Warnings:</b>", styles['Normal']))
    content.append(Paragraph("• <b>Infants (0-2 years):</b> Always consult pediatrician before any treatment", styles['Normal']))
    content.append(Paragraph("• <b>Children (2-12 years):</b> Use only pediatric formulations and dosing", styles['Normal']))
    content.append(Paragraph("• <b>Adolescents (13-17 years):</b> No aspirin due to Reye's syndrome risk", styles['Normal']))
    content.append(Paragraph("• <b>Seniors (65+ years):</b> May need reduced doses, consult healthcare provider", styles['Normal']))
    content.append(Spacer(1, 18))
    
    # Disclaimer
    content.append(Paragraph("<b>Medical Disclaimer:</b>", styles['Normal']))
    content.append(Paragraph("This information is for educational purposes only and should not replace professional medical advice. Always consult with a qualified healthcare provider before starting any treatment, especially for children, pregnant women, or individuals with chronic medical conditions.", styles['Normal']))
    content.append(Spacer(1, 12))
    content.append(Paragraph("Source: Compiled from CDC guidelines, AAP recommendations, and standard medical references.", styles['Normal']))
    
    # Build PDF
    doc.build(content)
    print("Medical PDF created successfully: sample_medical_document.pdf")

if __name__ == "__main__":
    create_medical_pdf()