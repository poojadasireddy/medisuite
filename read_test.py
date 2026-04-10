from PyPDF2 import PdfReader

reader = PdfReader("test_output.pdf")
fields = reader.get_fields()
for name, value in fields.items():
    if value.get('/V'):
        print(f"Name: {name}, Value: {value.get('/V')}")
