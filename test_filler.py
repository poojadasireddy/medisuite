import json
from cms1500_filler import CMS1500Filler
from medical_summary_builder import MedicalSummaryBuilder

def main():
    patient_info = {
        'name': 'Jane Doe',
         'dob': 'May 15, 1982', # Wait, the regex in cms1500 might fail on this! Let's check.
         'gender': 'Female',
         'address': '123 Maple Street, Springfield, IL 62701',
         'phone': '555-019-8234',
         'insurance': 'Blue Cross Blue Shield',
         'policy': 'BCB87654321',
         'group': '99887',
         'service_date': 'October 12, 2023',
         'provider_name': 'Dr. Sarah Jenkins',
         'provider_npi': '1234567890'
    }
    
    icd10_codes = [{'code': 'E11.9', 'disease': 'Type 2 diabetes mellitus without complications', 'category': 'Diabetes mellitus'},
                   {'code': 'I10', 'disease': 'Essential (primary) hypertension', 'category': 'Hypertensive diseases'}]
    
    cpt4_codes = [{'code': '99214', 'procedure': 'Office or other outpatient visit for the evaluation and management of an established patient', 'score': 100},
                  {'code': '90471', 'procedure': 'Immunization administration (includes percutaneous, intradermal, subcutaneous, or intramuscular injections); 1 vaccine (single or combination vaccine/toxoid)', 'score': 85}]

    filler = CMS1500Filler(template_path="cms1500_template.pdf")
    filler.fill_claim(patient_info, icd10_codes, cpt4_codes, "test_output.pdf")
    print("Done! Check test_output.pdf for errors.")

if __name__ == "__main__":
    main()
