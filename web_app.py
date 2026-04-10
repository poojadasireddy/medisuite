import os
import secrets
from flask import Flask, render_template, request, jsonify, send_from_directory, session
from Agent import MedicalCodingAgent
from mistral_implementation import MistralImplementation
from dotenv import load_dotenv

load_dotenv()
# from openai_implementation import OpenAIImplementation # Optional

from database import init_db, save_claim, get_all_claims, get_analytics

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['GENERATED_FOLDER'] = 'generated_claims' # Agent saves PDFs here
# Ensure generated directory exists
os.makedirs(app.config['GENERATED_FOLDER'], exist_ok=True)

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize DB when server starts
init_db()

@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '-1'
    return response

# Store agent instances: tokens -> agent
# In a production app, use Redis or a database. For this local app, memory is fine.
agent_sessions = {}

def get_agent():
    if 'session_id' not in session:
        session['session_id'] = secrets.token_hex(16)
    
    session_id = session['session_id']
    
    if session_id not in agent_sessions:
        # Prevent memory leak by removing oldest session if limit reached
        if len(agent_sessions) >= 50:
            oldest_key = next(iter(agent_sessions))
            del agent_sessions[oldest_key]
            
        # Initialize LLM
        # Try to get API key from environment, fallback to dummy for testing
        api_key = os.getenv('MISTRAL_API_KEY', '').strip()
        if not api_key:
            print("Warning: MISTRAL_API_KEY not set. Using dummy key.")
            api_key = "dummy-key"
        else:
            print(f"Debug: Loaded MISTRAL_API_KEY (Length: {len(api_key)})")
            
        llm = MistralImplementation(api_key=api_key)
        
        # Capture agent output
        output_buffer = []
        def output_callback(message):
            output_buffer.append(message)
            
        tesseract_path = os.getenv('TESSERACT_PATH', r'C:\Program Files\Tesseract-OCR\tesseract.exe')
        poppler_path = os.getenv('POPPLER_PATH', r'C:\Program Files\poppler-24.08.0\Library\bin')
        
        agent = MedicalCodingAgent(
            llm=llm, 
            output_callback=output_callback,
            tesseract_cmd=tesseract_path,
            poppler_path=poppler_path
        )
        agent.start_conversation() # Initialize with greeting
        
        agent_sessions[session_id] = {
            'agent': agent,
            'output': output_buffer
        }
    
    return agent_sessions[session_id]


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_input = data.get('message', '')
    region_mode = data.get('region_mode', 'US')
    
    if not user_input:
        return jsonify({'error': 'No message provided'}), 400
    
    session_data = get_agent()
    agent = session_data['agent']
    output_buffer = session_data['output']
    
    # Clear previous output
    output_buffer.clear()
    
    # Process input
    try:
        agent.process_input(user_input)
        
        # Collect response(s)
        response_text = "\n\n".join(output_buffer)
        
        # Check for generated files
        claim_pdf = None
        report_pdf = None
        claim_details = None
        
        if "saved it as" in response_text or "generated" in response_text or "claim form" in response_text:
            import re
            pdf_matches = re.findall(r"['\"]?([\w\s._-]+\.pdf)['\"]?", response_text)
            
            if pdf_matches:
                if len(pdf_matches) >= 1:
                    claim_pdf = f"/download/{pdf_matches[0]}"
                if len(pdf_matches) >= 2:
                    report_pdf = f"/download/{pdf_matches[1]}"
                
                # Extract claim details for DB if available
                if hasattr(agent, 'patient_info') and hasattr(agent, 'matched_icd10_codes') and agent.matched_icd10_codes:
                    patient_name = agent.patient_info.get('name', 'Unknown')
                    diagnosis = agent.matched_icd10_codes[0].get('disease', 'Unknown') if agent.matched_icd10_codes else 'Unknown'
                    icd_code = agent.matched_icd10_codes[0].get('code', 'N/A') if agent.matched_icd10_codes else 'N/A'
                    
                    claim_details = {
                        'patient_name': patient_name,
                        'diagnosis': diagnosis,
                        'icd_code': icd_code,
                        'mode': 'Automated'
                    }

        return jsonify({
            'response': response_text,
            'claim_pdf': claim_pdf if region_mode == 'US' else None,
            'report_pdf': report_pdf if region_mode == 'Abroad' else None,
            'claim_details': claim_details
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics', methods=['GET'])
def fetch_analytics():
    stats = get_analytics()
    return jsonify(stats)

@app.route('/api/history', methods=['GET'])
def fetch_history():
    history_data = get_all_claims()
    return jsonify(history_data)

@app.route('/api/save_claim', methods=['POST'])
def handle_save_claim():
    data = request.json
    save_claim(
        patient_name=data.get('patient_name', 'Unknown'),
        diagnosis=data.get('diagnosis', 'Unknown'),
        icd_code=data.get('icd_code', 'N/A'),
        mode=data.get('mode', 'US')
    )
    return jsonify({"status": "success", "message": "Claim saved to database."})

@app.route('/api/reset', methods=['POST'])
def reset():
    session_id = session.get('session_id')
    if session_id and session_id in agent_sessions:
        del agent_sessions[session_id]
        
    session_data = get_agent()
    return jsonify({
        'message': 'Conversation reset',
        'response': "\n\n".join(session_data['output'])
    })

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    region_mode = request.form.get('region_mode', 'US')
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    if file:
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        session_data = get_agent()
        agent = session_data['agent']
        output_buffer = session_data['output']
        
        output_buffer.clear()
        
        # Process the document
        try:
            agent.process_document(os.path.abspath(filepath))
             
            response_text = "\n\n".join(output_buffer)
            
            # Check for generated files in the response
            # Format: "I've generated the documents:\n1. CMS-1500 Claim Form: 'filename.pdf'\n2. Medical Summary Report: 'report.pdf'"
            import re
            
            # Find all PDF filenames, possibly surrounded by quotes
            pdf_matches = re.findall(r"['\"]?([\w\s._-]+\.pdf)['\"]?", response_text)
            
            claim_pdf = None
            report_pdf = None
            
            if len(pdf_matches) >= 1:
                claim_pdf = f"/download/{pdf_matches[0]}"
            if len(pdf_matches) >= 2:
                report_pdf = f"/download/{pdf_matches[1]}"
            
            # Extract claim details for DB saving
            claim_details = None
            if hasattr(agent, 'patient_info') and hasattr(agent, 'matched_icd10_codes') and agent.matched_icd10_codes:
                patient_name = agent.patient_info.get('name', 'Unknown')
                diagnosis = agent.matched_icd10_codes[0].get('disease', 'Unknown') if agent.matched_icd10_codes else 'Unknown'
                icd_code = agent.matched_icd10_codes[0].get('code', 'N/A') if agent.matched_icd10_codes else 'N/A'
                
                claim_details = {
                    'patient_name': patient_name,
                    'diagnosis': diagnosis,
                    'icd_code': icd_code,
                    'mode': 'Automated'
                }

            return jsonify({
                'response': response_text,
                'claim_pdf': claim_pdf if region_mode == 'US' else None,
                'report_pdf': report_pdf if region_mode == 'Abroad' else None,
                'claim_details': claim_details
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(app.config['GENERATED_FOLDER'], filename, as_attachment=True)

if __name__ == '__main__':
    print("Forcing Flask watchdog restart to clear template cache...")
    app.run(debug=True, port=5000)
