import streamlit as st
import pandas as pd
from datetime import datetime
import gspread
from google.oauth2.service_account import Credentials

# ==============================
# 🎨 PAGE CONFIG
# ==============================
st.set_page_config(page_title="Dabur Survey", layout="centered")

# ==============================
# 🔐 GOOGLE SHEETS CONNECTION
# ==============================
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_info(
    st.secrets["gcp_service_account"],
    scopes=scope
)

client = gspread.authorize(creds)

# 👉 Replace with your sheet name
sheet = client.open("Dabur_Survey")

customers_ws = sheet.worksheet("customers")
responses_ws = sheet.worksheet("responses")

# ==============================
# 🧠 SAFE STRING FUNCTION
# ==============================
def safe_str(val):
    if pd.isna(val):
        return ""
    return str(val)

# ==============================
# 📂 LOAD DATA
# ==============================
customers = pd.DataFrame(customers_ws.get_all_records())
responses = pd.DataFrame(responses_ws.get_all_records())

# ==============================
# 🔄 SESSION STATE DEFAULTS
# ==============================
default_values = {
    "name": "", "contact": "", "cust_name": "", "town": "", "code": "",
    "c1": "", "c2": "", "c3": "", "c4": "", "c5": "", "c6": "", "c7": "", "c8": ""
}

for key in default_values:
    if key not in st.session_state:
        st.session_state[key] = ""

# ==============================
# 🎨 HEADER
# ==============================
st.markdown("## 🧾 Dabur Customer Survey")

# ==============================
# 📧 EMAIL INPUT
# ==============================
email = st.text_input("📧 Enter Email *")

# ==============================
# 🚫 DUPLICATE CHECK
# ==============================
already_submitted = False

if email and not responses.empty:
    if email in responses["Email"].values:
        st.warning("⚠️ You already submitted the survey")
        already_submitted = True

# ==============================
# 🔍 FETCH CUSTOMER
# ==============================
user = customers[customers["Email"] == email]
is_existing = not user.empty

if is_existing:
    st.session_state["name"] = safe_str(user.iloc[0]["Name of Respondent"])
    st.session_state["contact"] = safe_str(user.iloc[0]["Contact Number"])
    st.session_state["cust_name"] = safe_str(user.iloc[0]["Customer Name"])
    st.session_state["town"] = safe_str(user.iloc[0]["Customer Town"])
    st.session_state["code"] = safe_str(user.iloc[0]["Customer Code"])
elif email:
    st.info("🆕 New Customer - Please fill details")

# ==============================
# ⭐ RATING UI FUNCTION
# ==============================
def rating_ui(question, key):
    st.markdown(f"### {question}")

    col1, col2, col3 = st.columns([1,5,1])

    with col1:
        st.write("Poor")

    with col2:
        rating = st.radio(
            "",
            ["1","2","3","4","5"],
            horizontal=True,
            key=key
        )

    with col3:
        st.write("Excellent")

    return rating

# ==============================
# 🧾 FORM
# ==============================
with st.form("survey_form"):

    st.subheader("👤 Customer Details")

    name_input = st.text_input("Name *", key="name")
    contact_input = st.text_input("Contact *", key="contact")
    cust_name_input = st.text_input("Customer Name *", key="cust_name")
    town_input = st.text_input("Town *", key="town")
    cust_code_input = st.text_input("Customer Code *", key="code")

    st.markdown("---")

    rating_invoice = rating_ui("1. Invoice Delivery *", "q1")

    delivery_time = st.selectbox(
        "Delivery Time",
        ["1 Day","2 Days","3 Days","4 Days or more"]
    )

    comment_invoice = st.text_area("Invoice Comment *", key="c1")

    st.markdown("---")

    rating_stock = rating_ui("2. Stock Quality *", "q2")
    comment_stock = st.text_area("Stock Comment *", key="c2")

    st.markdown("---")

    rating_claims = rating_ui("3. Claims Settlement *", "q3")
    comment_claims = st.text_area("Claims Comment *", key="c3")

    st.markdown("---")

    rating_support = rating_ui("4. CFA Support *", "q4")
    comment_support = st.text_area("Support Comment *", key="c4")

    st.markdown("---")

    st.subheader("🏢 Competitor Feedback")

    other_companies = st.text_area("Other Companies", key="c5")
    other_feedback = st.text_area("Other Feedback", key="c6")
    pdp_followed = st.text_area("PDP Followed", key="c7")

    st.markdown("---")

    overall_rating = rating_ui("6. Overall Rating *", "q6")
    overall_feedback = st.text_area("Overall Feedback *", key="c8")

    submit = st.form_submit_button("Submit", disabled=already_submitted)

# ==============================
# 💾 SAVE + VALIDATION
# ==============================
if submit:

    errors = []

    if email.strip() == "":
        errors.append("Email is required")
    if name_input.strip() == "":
        errors.append("Name is required")
    if contact_input.strip() == "":
        errors.append("Contact is required")
    if cust_name_input.strip() == "":
        errors.append("Customer Name is required")
    if town_input.strip() == "":
        errors.append("Town is required")
    if cust_code_input.strip() == "":
        errors.append("Customer Code is required")
    if comment_invoice.strip() == "":
        errors.append("Invoice comment is required")
    if comment_stock.strip() == "":
        errors.append("Stock comment is required")
    if comment_claims.strip() == "":
        errors.append("Claims comment is required")
    if comment_support.strip() == "":
        errors.append("Support comment is required")
    if overall_feedback.strip() == "":
        errors.append("Overall feedback is required")

    if errors:
        for e in errors:
            st.error(f"⚠️ {e}")
    else:
        # Save response
        responses_ws.append_row([
            str(datetime.now()), email, name_input, cust_name_input,
            town_input, cust_code_input,
            rating_invoice, delivery_time, rating_stock,
            rating_claims, rating_support, overall_rating,
            comment_invoice, comment_stock, comment_claims,
            comment_support, other_companies,
            other_feedback, pdp_followed, overall_feedback
        ])

        # Save new customer
        if not is_existing:
            customers_ws.append_row([
                email, name_input, contact_input,
                cust_name_input, town_input, cust_code_input
            ])

        st.success("✅ Submitted Successfully!")

        # Auto clear form
        for key in default_values:
            st.session_state[key] = ""

        st.rerun()

# ==============================
# 🧹 CLEAR BUTTON
# ==============================
if st.button("🧹 Clear Form"):
    for key in default_values:
        st.session_state[key] = ""
    st.rerun()