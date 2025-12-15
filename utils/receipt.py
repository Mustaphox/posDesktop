from fpdf import FPDF
import os
import platform
import subprocess
from utils.helpers import format_currency, get_resource_path

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'POS PRO SYSTEM', 0, 1, 'C')
        self.set_font('Arial', '', 9)
        self.cell(0, 5, 'Tax Number: 310000000000003', 0, 1, 'C') # Example KSA/VAT Tax ID
        self.cell(0, 5, 'Commercial Reg: 1010101010', 0, 1, 'C')
        self.ln(5)

def generate_receipt_and_print(transaction_id, cashier_name, items, totals):
    pdf = PDF()
    pdf.add_page()
    pdf.set_font("Arial", size=9)
    
    # Info
    pdf.cell(0, 5, f"Invoice #: {transaction_id}", 0, 1)
    pdf.cell(0, 5, f"Cashier: {cashier_name}", 0, 1)
    pdf.ln(5)
    
    # Table Header
    pdf.set_font("Arial", 'B', 8)
    pdf.cell(80, 5, "Item", 1)
    pdf.cell(20, 5, "Qty", 1)
    pdf.cell(30, 5, "Price", 1)
    pdf.cell(30, 5, "Total", 1)
    pdf.ln()
    
    # Items
    pdf.set_font("Arial", size=8)
    for item in items:
        name = item['name']
        if len(name) > 35: name = name[:35] + "..."
        
        pdf.cell(80, 5, name, 1)
        pdf.cell(20, 5, str(item['quantity']), 1)
        pdf.cell(30, 5, format_currency(item['price']), 1)
        pdf.cell(30, 5, format_currency(item['subtotal']), 1)
        pdf.ln()
        
    pdf.ln(5)
    
    # Totals (Commercial Breakdown)
    pdf.set_font("Arial", 'B', 9)
    
    def add_total_row(label, value):
        pdf.cell(110, 5, "", 0)
        pdf.cell(40, 5, f"{label}: {format_currency(value)}", 0, 1, 'R')
        
    add_total_row("Subtotal", totals['subtotal'])
    add_total_row("Tobacco Tax (100%)", totals.get('tax_tobacco', 0))
    add_total_row("VAT (15%)", totals.get('tax_vat', 0))
    add_total_row("Discount", totals.get('discount', 0))
    
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(110, 8, "", 0)
    pdf.cell(40, 8, f"TOTAL: {format_currency(totals['grand_total'])}", 0, 1, 'R')
    
    # Save
    filename = f"receipt_{transaction_id}.pdf"
    pdf.output(filename)
    
    # Open
    if platform.system() == 'Windows':
        os.startfile(filename)
    else:
        subprocess.call(['xdg-open', filename])
