from flask import Flask, render_template, request, send_file
from fpdf import FPDF
import os
import uuid
from datetime import datetime, timedelta

app = Flask(__name__)
PDF_FOLDER = "generated_invoices"
os.makedirs(PDF_FOLDER, exist_ok=True)

class InvoicePDF(FPDF):
    def header(self):
        self.set_font("Arial", "B", 16)
        self.cell(0, 10, "RECHNUNG", ln=True, align="C")
        self.ln(10)

    def invoice_body(self, data):
        self.set_font("Arial", size=12)

        # Rechnungssteller (oben links)
        self.set_font("Arial", "B", 12)
        self.cell(0, 10, "Rechnungssteller:", ln=True)
        self.set_font("Arial", size=12)
        self.multi_cell(0, 8,
            f"{data.get('sender_name', '---')}\n"
            f"{data.get('sender_address', '---')}\n"
            f"IBAN: {data.get('iban', '---')}\n"
            f"USt-ID: {data.get('ust_id', '---')}")

        self.ln(5)
        self.set_font("Arial", "B", 12)
        self.cell(0, 10, "Empfänger:", ln=True)
        self.set_font("Arial", size=12)
        self.multi_cell(0, 8,
            f"{data.get('client_name', '---')}\n"
            f"{data.get('client_address', '---')}")

        self.ln(5)

        # Rechnungsdetails
        invoice_number = f"RE-{datetime.today().strftime('%Y%m%d')}-{uuid.uuid4().hex[:5].upper()}"
        payment_due = (datetime.today() + timedelta(days=7)).strftime('%d.%m.%Y')
        self.cell(0, 8, f"Rechnungsdatum: {data.get('date') or datetime.today().strftime('%d.%m.%Y')}", ln=True)
        self.cell(0, 8, f"Rechnungsnummer: {invoice_number}", ln=True)
        self.ln(10)

        # Tabelle
        self.set_font("Arial", "B", 12)
        self.cell(100, 10, "Leistung", 1)
        self.cell(50, 10, "Betrag (Euro)", 1)
        self.ln()

        self.set_font("Arial", size=12)
        self.cell(100, 10, data.get("service", "Allgemeine Dienstleistung"), 1)
        self.cell(50, 10, data.get("amount", "0.00"), 1)
        self.ln(15)

        self.set_font("Arial", "B", 12)
        self.cell(100, 10, "Gesamtbetrag", 1)
        self.cell(50, 10, data.get("amount", "0.00"), 1)
        self.ln(10)

        # Hinweise
        self.set_font("Arial", size=10)
        self.multi_cell(0, 10,
            f"Bitte begleichen Sie den Betrag bis zum {payment_due} auf das oben genannte Konto.\n"
            f"Hinweis: Gemäß § 19 UStG enthält der Rechnungsbetrag keine Umsatzsteuer.")

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "I", 8)
        self.cell(0, 10, f'Seite {self.page_no()}', 0, 0, 'C')

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        data = {
            "sender_name": request.form.get("sender_name"),
            "sender_address": request.form.get("sender_address"),
            "iban": request.form.get("iban"),
            "ust_id": request.form.get("ust_id"),
            "client_name": request.form.get("client_name"),
            "client_address": request.form.get("client_address"),
            "service": request.form.get("service"),
            "amount": request.form.get("amount"),
            "date": request.form.get("date")
        }

        filename = f"invoice_{uuid.uuid4().hex}.pdf"
        filepath = os.path.join(PDF_FOLDER, filename)

        pdf = InvoicePDF()
        pdf.add_page()
        pdf.invoice_body(data)
        pdf.output(filepath)

        return send_file(filepath, as_attachment=True)

    return render_template("form.html")

if __name__ == "__main__":
    app.run(debug=True)