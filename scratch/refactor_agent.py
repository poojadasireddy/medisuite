import re

with open(r'c:\Users\ayush\Desktop\MediSuite\Agent.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add a helper method to MedicalCodingAgent
helper_method = """
    def extract_json_from_response(self, text):
        import re
        import json
        text = re.sub(r'```json\\n?', '', text, flags=re.IGNORECASE)
        text = re.sub(r'```\\n?', '', text)
        start_idx = -1
        for i, c in enumerate(text):
            if c in '{[':
                start_idx = i
                break
        if start_idx == -1: return None
        end_idx = -1
        for i in range(len(text)-1, -1, -1):
            if text[i] in '}]':
                end_idx = i
                break
        if end_idx < start_idx: return None
        try:
            return json.loads(text[start_idx:end_idx+1])
        except json.JSONDecodeError:
            return None
            
    def process_input"""

content = content.replace("    def process_input", helper_method)

# Replace the patient info parsing (collect_patient_info)
p1 = r"""        # Try to extract JSON from the response
        try:
            # Find JSON in the response
            json_pattern = r'\{.*\}'
            json_match = re.search(json_pattern, response, re.DOTALL)
            
            if json_match:
                json_str = json_match.group(0)
                extracted_info = json.loads(json_str)"""
r1 = """        # Try to extract JSON from the response
        try:
            extracted_info = self.extract_json_from_response(response)
            
            if extracted_info:"""

content = content.replace(p1, r1)

# Replace in collect_clinical_notes (diagnoses)
p2 = r"""        # Try to parse diagnoses from the response
        extracted_diagnoses = []
        try:
            # Find JSON array in the response
            json_pattern = r'\[.*\]'
            json_match = re.search(json_pattern, diagnoses_response, re.DOTALL)
            if json_match:
                extracted_diagnoses = json.loads(json_match.group(0))
        except Exception:
            pass"""
r2 = """        # Try to parse diagnoses from the response
        extracted_diagnoses = []
        try:
            parsed = self.extract_json_from_response(diagnoses_response)
            if parsed and isinstance(parsed, list):
                extracted_diagnoses = parsed
        except Exception:
            pass"""
content = content.replace(p2, r2)

# Replace in collect_clinical_notes (procedures)
p3 = r"""        # Try to parse procedures from the response
        extracted_procedures = []
        try:
            json_pattern = r'\[.*\]'
            json_match = re.search(json_pattern, procedures_response, re.DOTALL)
            if json_match:
                extracted_procedures = json.loads(json_match.group(0))
        except Exception:
            pass"""
r3 = """        # Try to parse procedures from the response
        extracted_procedures = []
        try:
            parsed = self.extract_json_from_response(procedures_response)
            if parsed and isinstance(parsed, list):
                extracted_procedures = parsed
        except Exception:
            pass"""
content = content.replace(p3, r3)

# Replace in handle_post_claim_menu (additional information)
p4 = r"""            # Try to extract JSON from the response
            try:
                # Find JSON in the response
                json_pattern = r'\{.*\}'
                json_match = re.search(json_pattern, response, re.DOTALL)
                
                if json_match:
                    json_str = json_match.group(0)
                    additional_info = json.loads(json_str)"""
r4 = """            # Try to extract JSON from the response
            try:
                additional_info = self.extract_json_from_response(response)
                
                if additional_info:"""
content = content.replace(p4, r4)

# Replace in collect_summary
p5 = r"""        try:
            # Find JSON in the response
            json_pattern = r'\{.*\}'
            json_match = re.search(json_pattern, patient_info_response, re.DOTALL)
            
            if json_match:
                json_str = json_match.group(0)
                extracted_info = json.loads(json_str)"""
r5 = """        try:
            extracted_info = self.extract_json_from_response(patient_info_response)
            
            if extracted_info:"""
content = content.replace(p5, r5)

# Replace in process_document
p6 = r"""            # Try to extract JSON from the response
            try:
                # Find JSON in the response
                json_pattern = r'\{.*\}'
                json_match = re.search(json_pattern, patient_info_response, re.DOTALL)
                
                if json_match:
                    json_str = json_match.group(0)
                    extracted_info = json.loads(json_str)"""
r6 = """            # Try to extract JSON from the response
            try:
                extracted_info = self.extract_json_from_response(patient_info_response)
                
                if extracted_info:"""
content = content.replace(p6, r6)

with open(r'c:\Users\ayush\Desktop\MediSuite\Agent.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("done")
