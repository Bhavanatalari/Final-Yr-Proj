from fpdf import FPDF

# List of text files
files = ['sample_ehr1.txt', 'sample_ehr2.txt', 'sample_ehr3.txt', 'sample_ehr4.txt', 'sample_ehr5.txt']

for file in files:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    with open(f'C:\\Users\\Rohit\\OneDrive\\Desktop\\{file}', 'r') as f:
        text = f.read()
    pdf.multi_cell(0, 10, text)
    pdf_file = file.replace('.txt', '.pdf')
    pdf.output(f'C:\\Users\\Rohit\\OneDrive\\Desktop\\{pdf_file}')
