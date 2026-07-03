import pandas as pd
import streamlit as st
from fpdf import FPDF
from datetime import datetime

st.title("Audit Allotment Management Tool")

# Upload auditor and branch files
auditors_file = st.file_uploader("Upload Auditor List (Excel)", type="xlsx")
branches_file = st.file_uploader("Upload Branch List (Excel)", type="xlsx")

if auditors_file and branches_file:
    auditors_df = pd.read_excel(auditors_file)
    branches_df = pd.read_excel(branches_file)

    st.subheader("Auditors")
    st.write(auditors_df.head())

    st.subheader("Branches")
    st.write(branches_df.head())

    # Example allotment logic (simplified)
    allotments = []
    for i, branch in branches_df.iterrows():
        # Rule 1: skip if same auditor as last year
        eligible_auditors = auditors_df[auditors_df["Code"] != branch["LastAuditorCode"]]

        if not eligible_auditors.empty:
            auditor = eligible_auditors.sample(1).iloc[0]
            allotments.append({
                "Branch": branch["BranchName"],
                "Auditor": auditor["Name"],
                "AuditorCode": auditor["Code"],
                "HQ": auditor["HQ"],
                "DueDate": branch["DueDate"]
            })

    allotments_df = pd.DataFrame(allotments)
    st.subheader("Generated Allotments")
    st.write(allotments_df)

    # PDF generation
    def generate_letter(auditor_name, auditor_code, branch_name, branch_address, date):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt="Audit Allotment Letter", ln=True, align="C")
        pdf.ln(10)
        pdf.multi_cell(0, 10,
            f"This is to allot Auditor {auditor_name} (Code: {auditor_code}) "
            f"to conduct RBIA at {branch_name}, {branch_address} on {date}.")
        filename = f"{auditor_code}_{branch_name}.pdf"
        pdf.output(filename)
        return filename

    if st.button("Generate Allotment Letters"):
        for i, row in allotments_df.iterrows():
            generate_letter(row["Auditor"], row["AuditorCode"], row["Branch"], "Branch Address", datetime.today().date())
        st.success("Allotment letters generated as PDF files!")
