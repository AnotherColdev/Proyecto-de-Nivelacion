import os

try:
    import PyPDF2
except ImportError:
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "PyPDF2"])
    import PyPDF2

def extract_text(pdf_path, output_txt_path):
    print(f"Extracting {pdf_path}...")
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
            
    with open(output_txt_path, 'w', encoding='utf-8') as out_file:
        out_file.write(text)
    print(f"Extraction complete. Saved to {output_txt_path}")

pdf1 = r"e:\Universidad\DocumentosGuia\Reto_Plataforma de Pedidos por Microservicios.pdf"
pdf2 = r"e:\Universidad\DocumentosGuia\Guia_Sprint1_CodeFirst_BD_Tablas_Postman_Biblioteca.pdf"

extract_text(pdf1, r"e:\Universidad\reto.txt")
extract_text(pdf2, r"e:\Universidad\guia.txt")
