from fpdf import FPDF
import pandas as pd


class ClinicalPDF(FPDF):

    def header(self):
        self.set_fill_color(32, 56, 100)
        self.rect(0, 0, 210, 25, 'F')

        self.set_font('Arial', 'B', 18)
        self.set_text_color(255, 255, 255)
        self.set_xy(10, 6)
        self.cell(0, 10, 'NEUROGUARD CDSS', 0, 1, 'L')

        self.set_font('Arial', '', 9)
        self.set_xy(10, 14)
        self.cell(0, 5, 'Framingham Stroke Risk Protocol', 0, 1, 'L')
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 7)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()} | NeuroGuard v4.0 | Confidential', 0, 0, 'C')

    def section_header(self, title):
        self.set_font('Arial', 'B', 10)
        self.set_fill_color(230, 230, 230)
        self.set_text_color(0, 0, 0)
        self.cell(0, 6, f"  {title}", 0, 1, 'L', 1)
        self.ln(2)


def generate_pdf_report(name, data, prediction, probability, flags, triage, comorbidities, recommendations):

    pdf = ClinicalPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Patient Identification
    pdf.section_header("PATIENT IDENTIFICATION")

    pdf.set_font('Arial', '', 9)
    pdf.cell(25, 6, "Patient Name:", 0, 0)
    pdf.set_font('Arial', 'B', 9)
    pdf.cell(60, 6, name.upper(), 0, 0)

    pdf.set_font('Arial', '', 9)
    pdf.cell(20, 6, "Date:", 0, 0)
    pdf.cell(0, 6, pd.Timestamp.now().strftime('%d-%b-%Y'), 0, 1)

    pdf.cell(25, 6, "Demographics:", 0, 0)
    pdf.cell(0, 6, f"{data['age']} Y | {data['gender'].upper()} | {data['ever_married']} | {data['Residence_type']}", 0, 1)

    pdf.ln(4)

    # Clinical Parameters
    pdf.section_header("CLINICAL PARAMETERS")

    pdf.set_fill_color(200, 220, 255)
    pdf.set_font('Arial', 'B', 8)
    pdf.cell(50, 6, "Parameter", 1, 0, 'C', 1)
    pdf.cell(50, 6, "Observed Value", 1, 0, 'C', 1)
    pdf.cell(0, 6, "Status", 1, 1, 'C', 1)

    pdf.set_font('Arial', '', 9)

    gluc_status = "High" if data['avg_glucose_level'] > 140 else "Normal"
    bmi_status = "Obese" if data['bmi'] > 30 else "Overweight" if data['bmi'] > 25 else "Normal"
    bp_status = "Hypertensive" if data['hypertension'] == 1 else "Normal"

    vitals = [
        ("Avg. Glucose Level", f"{data['avg_glucose_level']} mg/dL", gluc_status),
        ("Body Mass Index (BMI)", f"{data['bmi']} kg/m2", bmi_status),
        ("Hypertension History", "Positive" if data['hypertension'] == 1 else "Negative", bp_status),
        ("Heart Disease History", "Positive" if data['heart_disease'] == 1 else "Negative", "-"),
        ("Smoking Status", data['smoking_status'].upper(), "Risk Factor" if "smokes" in data['smoking_status'] else "-")
    ]

    for v in vitals:
        pdf.cell(50, 6, v[0], 1, 0, 'C')
        pdf.cell(50, 6, v[1], 1, 0, 'C')
        pdf.cell(0, 6, v[2], 1, 1, 'C')

    pdf.ln(4)

    # Risk Result
    pdf.section_header("ALGORITHMIC RISK ANALYSIS")

    status = "ELEVATED RISK" if prediction == 1 else "STANDARD RISK"
    color = (255, 220, 220) if prediction == 1 else (220, 255, 220)

    pdf.set_fill_color(*color)
    pdf.rect(10, pdf.get_y(), 190, 18, 'F')
    pdf.set_y(pdf.get_y() + 4)

    pdf.set_font('Arial', 'B', 11)
    pdf.cell(0, 5, f"STATUS: {status} (Risk Score: {probability*100:.1f}%)", 0, 1, 'C')

    pdf.ln(6)

    # Findings
    pdf.section_header("CLINICAL FINDINGS & PLAN")

    pdf.set_font('Arial', 'B', 9)
    pdf.cell(0, 5, "Red Flags & Risks:", 0, 1)

    pdf.set_font('Arial', '', 9)

    risk_text = []

    if flags:
        risk_text.extend([f"[!] {f}" for f in flags])

    if comorbidities:
        risk_text.extend([f"[!] Risk: {c['condition']}" for c in comorbidities])

    if risk_text:
        for t in risk_text:
            pdf.cell(5)
            pdf.cell(0, 5, t, 0, 1)
    else:
        pdf.cell(5)
        pdf.cell(0, 5, "No immediate red flags detected.", 0, 1)

    pdf.ln(4)

    pdf.set_font('Arial', 'B', 9)
    pdf.cell(0, 5, "Recommended Actions:", 0, 1)

    pdf.set_font('Arial', '', 9)

    all_recs = recommendations['Dietary'] + recommendations['Lifestyle'] + recommendations['Medical']

    if all_recs:
        for r in all_recs[:6]:
            pdf.cell(5)
            pdf.cell(0, 5, f"* {r}", 0, 1)
    else:
        pdf.cell(5)
        pdf.cell(0, 5, "* Maintain current healthy lifestyle.", 0, 1)

    return pdf.output(dest='S').encode('latin-1', 'ignore')