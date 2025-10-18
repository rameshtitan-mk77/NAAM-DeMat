
import streamlit as st
import pandas as pd

# Load the Excel file
data_df = pd.read_excel("DeMat tracker - NAAM.xlsx", sheet_name="Data", engine="openpyxl")

# Clean and prepare the data
persona_df = data_df.iloc[1:].copy()
persona_df.columns = data_df.iloc[1]
persona_df = persona_df[1:]

# Set page config
st.set_page_config(page_title="DeMat Tracker Chatbot", layout="wide")

# Title
st.title("📊 DeMat Tracker Chatbot")
st.write("Ask questions about shareholders, their DeMat status, geography, bank, and estimated completion dates.")

# User input
query = st.text_input("Enter your question:")

# Function to answer queries
def answer_query(query):
    query = query.lower()
    response = "Sorry, I couldn't find an answer to your question."

    if "status of" in query:
        name = query.split("status of")[-1].strip().upper()
        match = persona_df[persona_df['SHARE HOLDERS NAME'].str.upper() == name]
        if not match.empty:
            status = match.iloc[0]['Status']
            sub_status = match.iloc[0]['Sub-Status']
            response = f"{name} has status: {status} and sub-status: {sub_status}."

    elif "who has completed" in query:
        completed = persona_df[persona_df['Status'].str.lower() == "process completed"]
        names = completed['SHARE HOLDERS NAME'].dropna().tolist()
        response = "Shareholders who completed the process: " + ", ".join(names)

    elif "from abroad" in query:
        abroad = persona_df[persona_df['Geography'].str.lower() == "abroad"]
        names = abroad['SHARE HOLDERS NAME'].dropna().tolist()
        response = "Shareholders from abroad: " + ", ".join(names)

    elif "from india" in query:
        india = persona_df[persona_df['Geography'].str.lower() == "india"]
        names = india['SHARE HOLDERS NAME'].dropna().tolist()
        response = "Shareholders from India: " + ", ".join(names)

    elif "under" in query and "bank" in query:
        for bank in persona_df['WhatsApp Group'].dropna().unique():
            if bank.lower() in query:
                bank_df = persona_df[persona_df['WhatsApp Group'].str.lower() == bank.lower()]
                names = bank_df['SHARE HOLDERS NAME'].dropna().tolist()
                response = f"Shareholders under {bank}: " + ", ".join(names)
                break

    elif "expected to complete by" in query:
        import re
        match = re.search(r"(\d{1,2} \w+ \d{4})", query)
        if match:
            date_str = match.group(1)
            try:
                date = pd.to_datetime(date_str)
                filtered = persona_df[pd.to_datetime(persona_df['Estimated Date of Compl.'], errors='coerce') == date]
                names = filtered['SHARE HOLDERS NAME'].dropna().tolist()
                response = f"Shareholders expected to complete by {date.date()}: " + ", ".join(names)
            except:
                response = "Invalid date format. Please use 'DD Month YYYY'."

    elif "no demat account" in query:
        no_demat = persona_df[persona_df['Status'].str.lower() == "no demat account"]
        names = no_demat['SHARE HOLDERS NAME'].dropna().tolist()
        response = "Shareholders with no DeMat account: " + ", ".join(names)

    return response

# Display response
if query:
    st.write("### Response:")
    st.success(answer_query(query))
