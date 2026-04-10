import os
import re
from PyPDF2 import PdfReader, PdfWriter
import PyPDF2.generic
from datetime import datetime

class CMS1500Filler:
    def __init__(self, template_path="cms1500_template.pdf"):
        self.template_path = template_path

    def fill_claim(self, patient_info, icd10_codes, cpt4_codes, output_path):
        reader = PdfReader(self.template_path)
        writer = PdfWriter()

        page = reader.pages[0]
        data = {}
        
        # Patient Basic Info
        data['pt_name'] = patient_info.get('name', '')
        
        # Phone split
        phone = patient_info.get('phone', '')
        if phone:
            match = re.search(r'\(?(\d{3})\)?[-.\s]?(\d{3})[-.\s]?(\d{4})', phone)
            if match:
                data['pt_AreaCode'] = match.group(1)
                data['pt_phone'] = f"{match.group(2)} {match.group(3)}"
            else:
                data['pt_phone'] = phone

        # Address fixes
        address = patient_info.get('address', '')
        if address:
            parts = [p.strip() for p in address.split(',')]
            if len(parts) >= 1:
                data['pt_street'] = parts[0]
            if len(parts) >= 2:
                data['pt_city'] = parts[1]
            if len(parts) >= 3:
                state_zip = parts[2].strip().split(' ')
                data['pt_state'] = state_zip[0] if len(state_zip) > 0 else ''
                data['pt_zip'] = state_zip[1] if len(state_zip) > 1 else ''

        # DOB
        dob = patient_info.get('dob', '')
        # Try YYYY-MM-DD
        match_ymd = re.search(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})', dob)
        if match_ymd:
            data['birth_yy'] = match_ymd.group(1)[-2:]
            data['birth_mm'] = f"{int(match_ymd.group(2)):02d}"
            data['birth_dd'] = f"{int(match_ymd.group(3)):02d}"
        else:
            # Try MM/DD/YYYY
            match_mdy = re.search(r'(\d{1,2})[-/](\d{1,2})[-/](\d{2,4})', dob)
            if match_mdy:
                data['birth_mm'] = f"{int(match_mdy.group(1)):02d}"
                data['birth_dd'] = f"{int(match_mdy.group(2)):02d}"
                year = match_mdy.group(3)
                data['birth_yy'] = year[-2:] if len(year) >= 2 else year

        # Sex
        sex = patient_info.get('gender', '').lower()
        if sex.startswith('m'):
            data['sex'] = 'M'
        elif sex.startswith('f'):
            data['sex'] = 'F'

        # Insurance
        data['insurance_id'] = patient_info.get('policy', '')
        data['ins_name'] = patient_info.get('insurance', '')
        data['ins_policy'] = patient_info.get('group', '')

        # Provider Info
        provider_name = patient_info.get('provider_name', '')
        provider_npi = patient_info.get('provider_npi', '')
        if provider_name:
            data['ref_physician'] = provider_name
            data['physician_signature'] = "SIGNATURE ON FILE"
            
        if provider_npi:
            data['id_physician'] = provider_npi
            data['physician number 17a1'] = provider_npi
        
        # Facility Info
        fac_name = patient_info.get('facility_name', '')
        fac_address = patient_info.get('facility_address', '')
        if fac_name:
             data['fac_name'] = fac_name
        if fac_address:
             parts = [p.strip() for p in fac_address.split(',')]
             data['fac_street'] = parts[0] if parts else ""
             data['fac_location'] = ", ".join(parts[1:]) if len(parts) > 1 else ""

        # Billing Info
        bill_name = patient_info.get('billing_name', '')
        bill_address = patient_info.get('billing_address', '')
        bill_phone = patient_info.get('billing_phone', '')
        if bill_name:
             data['doc_name'] = bill_name
        if bill_address:
             parts = [p.strip() for p in bill_address.split(',')]
             data['doc_street'] = parts[0] if parts else ""
             data['doc_location'] = ", ".join(parts[1:]) if len(parts) > 1 else ""
        if bill_phone:
            match = re.search(r'\(?(\d{3})\)?[-.\s]?(\d{3})[-.\s]?(\d{4})', bill_phone)
            if match:
                data['doc_phone area'] = match.group(1)
                data['doc_phone'] = f"{match.group(2)} {match.group(3)}"
            else:
                data['doc_phone'] = bill_phone

        # Signatures
        today = datetime.now()
        data['pt_signature'] = "SIGNATURE ON FILE"
        data['ins_signature'] = "SIGNATURE ON FILE"
        data['pt_date'] = f"{today.month:02d} {today.day:02d} {today.year}"
        data['physician_date'] = f"{today.month:02d} {today.day:02d} {today.year}"

        # Prior Auth
        if patient_info.get('prior_auth'):
            data['prior_auth'] = patient_info.get('prior_auth')

        # Diagnoses mapping (diagnosis1 to diagnosis12)
        for i, code_info in enumerate(icd10_codes):
            if i >= 12:
                break
            field_name = f"diagnosis{i+1}"
            data[field_name] = code_info.get('code', '').replace('.', '')

        # Procedures mapping (cpt1 to cpt6)
        total_charges = 0
        service_date = patient_info.get('service_date', '')
        s_mm, s_dd, s_yy = f"{today.month:02d}", f"{today.day:02d}", f"{today.year % 100:02d}"
        if service_date:
            smatch_ymd = re.search(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})', service_date)
            if smatch_ymd:
                s_mm = f"{int(smatch_ymd.group(2)):02d}"
                s_dd = f"{int(smatch_ymd.group(3)):02d}"
                s_yy = smatch_ymd.group(1)[-2:]
            else:
                smatch = re.search(r'(\d{1,2})[-/](\d{1,2})[-/](\d{2,4})', service_date)
                if smatch:
                    s_mm = f"{int(smatch.group(1)):02d}"
                    s_dd = f"{int(smatch.group(2)):02d}"
                    year = smatch.group(3)
                    s_yy = year[-2:] if len(year) >= 2 else year

        for i, code_info in enumerate(cpt4_codes):
            if i >= 6:
                break
            
            data[f"cpt{i+1}"] = code_info.get('code', '')

            data[f"sv{i+1}_mm_from"] = s_mm
            data[f"sv{i+1}_dd_from"] = s_dd
            data[f"sv{i+1}_yy_from"] = s_yy
            data[f"sv{i+1}_mm_end"] = s_mm
            data[f"sv{i+1}_dd_end"] = s_dd
            data[f"sv{i+1}_yy_end"] = s_yy
            
            # Place of service default to 11 (Office)
            data[f"place{i+1}"] = "11"
            
            # Diagnosis pointer (A, B, C...)
            pointer = chr(65 + min(i, len(icd10_codes)-1)) if icd10_codes else "A"
            data[f"diag{i+1}"] = pointer
            
            # Charge (mock 150.00)
            data[f"ch{i+1}"] = "150 00"
            data[f"day{i+1}"] = "1"
            
            # Provider NPI for the line
            if provider_npi:
                data[f"pin{i+1}"] = provider_npi
                
            total_charges += 150
            
        data['t_charge'] = f"{total_charges} 00"

        writer.add_page(page)
        writer.update_page_form_field_values(writer.pages[0], data)
        
        # Force PDF viewers to generate appearance streams for form fields
        if hasattr(writer, 'set_need_appearances_writer'):
            writer.set_need_appearances_writer()

        with open(output_path, "wb") as output_stream:
            writer.write(output_stream)
        
        return output_path
