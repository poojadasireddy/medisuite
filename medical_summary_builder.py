from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from datetime import datetime
import os

class MedicalSummaryBuilder:
    def __init__(self, filename_prefix="Medical_Summary"):
        self.filename_prefix = filename_prefix
        self.filename = None

    def generate(self, patient_info, icd_codes, cpt_codes):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = "generated_claims"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        self.filename = f"{self.filename_prefix}_{patient_info.get('name', 'Unknown').replace(' ', '_')}_{timestamp}.pdf"
        full_path = os.path.join(output_dir, self.filename)
        
        doc = SimpleDocTemplate(full_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1  # Center
        )
        story.append(Paragraph("Medical Coding Summary Report", title_style))
        story.append(Spacer(1, 12))

        # Patient Info Section
        # Patient Info Section
        story.append(Paragraph("Patient Demographics", styles['Heading2']))
        patient_data = [
            ["Name:", patient_info.get('name', 'N/A')],
            ["DOB:", patient_info.get('dob', 'N/A')],
            ["Gender:", patient_info.get('gender', 'N/A')],
            ["Address:", patient_info.get('address', 'N/A')],
            ["Phone:", patient_info.get('phone', 'N/A')]
        ]
        t1 = Table(patient_data, colWidths=[100, 300])
        t1.setStyle(TableStyle([('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'), ('BOTTOMPADDING', (0,0), (-1,-1), 6)]))
        story.append(t1)
        story.append(Spacer(1, 15))

        # Insurance Info
        story.append(Paragraph("Insurance Details", styles['Heading2']))
        ins_data = [
            ["Provider:", patient_info.get('insurance', 'N/A')],
            ["Policy ID:", patient_info.get('policy', 'N/A')],
            ["Group Number:", patient_info.get('group', 'N/A')],
            ["Prior Auth:", patient_info.get('prior_auth', 'N/A')]
        ]
        t2 = Table(ins_data, colWidths=[100, 300])
        t2.setStyle(TableStyle([('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'), ('BOTTOMPADDING', (0,0), (-1,-1), 6)]))
        story.append(t2)
        story.append(Spacer(1, 15))

        # Provider & Facility Info
        story.append(Paragraph("Provider & Facility Information", styles['Heading2']))
        prov_data = [
            ["Provider Name:", patient_info.get('provider_name', 'N/A')],
            ["Provider NPI:", patient_info.get('provider_npi', 'N/A')],
            ["Facility Name:", patient_info.get('facility_name', 'N/A')],
            ["Facility Addr:", patient_info.get('facility_address', 'N/A')],
            ["Service Date:", patient_info.get('service_date', 'N/A')]
        ]
        t3 = Table(prov_data, colWidths=[100, 300])
        t3.setStyle(TableStyle([('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'), ('BOTTOMPADDING', (0,0), (-1,-1), 6)]))
        story.append(t3)
        story.append(Spacer(1, 20))

        # Coding Summary
        story.append(Paragraph("ICD-10 and CPT-4 Coding Summary", styles['Heading2']))
        
        # ICD-10
        if icd_codes:
            story.append(Paragraph("<b>ICD-10-CM Diagnosis Codes</b>", styles['Heading3']))
            data = [["Code", "Description"]]
            for code in icd_codes:
                data.append([code.get('code', ''), code.get('disease', '')])
            
            t = Table(data, colWidths=[80, 400])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.grey),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,-1), 12),
                ('GRID', (0,0), (-1,-1), 1, colors.black)
            ]))
            story.append(t)
            story.append(Spacer(1, 12))

        # CPT-4
        if cpt_codes:
            story.append(Paragraph("<b>CPT-4 Procedure Codes</b>", styles['Heading3']))
            data = [["Code", "Description"]]
            for code in cpt_codes:
                data.append([code.get('code', ''), code.get('procedure', '')])
            
            t = Table(data, colWidths=[80, 400])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.grey),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,-1), 12),
                ('GRID', (0,0), (-1,-1), 1, colors.black)
            ]))
            story.append(t)
            story.append(Spacer(1, 12))

        # Footer
        story.append(Spacer(1, 30))
        story.append(Paragraph(f"Generated by MediSuite AI on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Italic']))

        doc.build(story)
        return self.filename
