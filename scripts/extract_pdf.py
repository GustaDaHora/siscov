import fitz  # PyMuPDF
import sys
import os

def extract_text_from_pdf(pdf_path, output_txt_path):
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text += page.get_text()
        
        with open(output_txt_path, "w", encoding="utf-8") as f:
            f.write(text)
        
        print(f"Extraction successful: {output_txt_path}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python extract_pdf.py <input_pdf> <output_txt>")
        sys.exit(1)
    
    input_pdf = sys.argv[1]
    output_txt = sys.argv[2]
    extract_text_from_pdf(input_pdf, output_txt)
