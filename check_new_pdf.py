import PyPDF2
import sys

def check_pdf(file_path):
    try:
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            fields = reader.get_fields()
            if fields:
                print("FOUND_FIELDS")
                count = 0
                for k, v in fields.items():
                    print(f" - {k}")
                    count += 1
                    if count >= 30:
                        print(" ... and more")
                        break
            else:
                print("NO_FIELDS")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    check_pdf(sys.argv[1])
