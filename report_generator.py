"""
Report Generator Module
Compiles access logs into professional PDF reports.
"""

import os
from datetime import datetime, date, timedelta
from fpdf import FPDF
from config import LOGS_DIR, REPORTS_DIR, ASSETS_DIR

class ReportGenerator:
    def __init__(self):
        self.reports_dir = REPORTS_DIR
        self.reports_dir.mkdir(exist_ok=True)

    def export_report(self, days=1):
        """
        Export access logs for the last 'days' as a PDF.
        Returns the path to the generated PDF.
        """
        pdf = FPDF(orientation='L', unit='mm', format='A4')
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)

        # Title
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, "Fingerprint Access Control - System Report", ln=True, align="C")
        
        # Subtitle
        pdf.set_font("Arial", "", 12)
        period = "Today" if days == 1 else f"Last {days} Days"
        pdf.cell(0, 10, f"Period: {period} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="C")
        pdf.ln(10)

        # Table Headers
        pdf.set_font("Arial", "B", 10)
        headers = ["User", "Timestamp", "Sim%", "MSE", "Inf(s)", "Mem(MB)", "Result"]
        col_widths = [45, 45, 20, 30, 20, 30, 40]

        for i, header in enumerate(headers):
            pdf.cell(col_widths[i], 10, header, 1, 0, "C")
        pdf.ln()

        # Data rows
        pdf.set_font("Arial", "", 10)
        
        has_data = False
        for i in range(days):
            d = date.today() - timedelta(days=i)
            log_file = LOGS_DIR / f"access_log_{d.strftime('%Y_%m_%d')}.txt"
            
            if log_file.exists():
                lines = log_file.read_text().splitlines()
                for line in lines:
                    parts = [p.strip() for p in line.split("|")]
                    if len(parts) >= 8:
                        has_data = True
                        # Map parts to headers (we skip comment for brevity in PDF)
                        row_data = [parts[0], parts[1], parts[2], parts[3], parts[4], parts[5], parts[7]]
                        for j, val in enumerate(row_data):
                            pdf.cell(col_widths[j], 10, str(val), 1, 0, "C")
                        pdf.ln()

        if not has_data:
            pdf.cell(sum(col_widths), 10, "No access records found for this period.", 1, 1, "C")

        # Save file
        filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        output_path = self.reports_dir / filename
        pdf.output(str(output_path))
        
        return str(output_path)
