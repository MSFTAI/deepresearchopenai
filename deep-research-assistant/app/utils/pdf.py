import os
from fpdf import FPDF

def generate_pdf_report(content: str, filename_base: str) -> str:
    os.makedirs("data", exist_ok=True)
    filename = os.path.join("data", f"{filename_base}.pdf")

    pdf = FPDF()
    pdf.add_page()
    font_path = "fonts/DejaVuSans.ttf"
    pdf.add_font("DejaVu", "", font_path, uni=True)
    pdf.set_font("DejaVu", size=12)

    lines = content.split("\n")
    for line in lines:
        pdf.multi_cell(0, 10, line)

    pdf.output(filename)
    return filename
