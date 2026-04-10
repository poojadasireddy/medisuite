from PyPDF2 import PdfReader

reader = PdfReader("cms1500_template.pdf")
fields = reader.get_fields()
for name, value in fields.items():
    print(f"Name: {name}, Type: {value.get('/FT', '')}, Value: {value.get('/V', '')}")
