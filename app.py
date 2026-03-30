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
# 📧 EMAIL INPUT (FIXED)
# ==============================
email = st.text_input("📧 Enter Email *").strip().lower()

# ==============================
# 🚫 DUPLICATE CHECK (UNCHANGED)
# ==============================
already_submitted = False

if email and not responses.empty:
    if email in responses["Email"].astype(str).str.lower().values:
        st.warning("⚠️ You already submitted the survey")
        already_submitted = True

# ==============================
# 🔍 FETCH CUSTOMER (FIXED ONLY)
# ==============================
if email and not customers.empty:
    user = customers[customers["Email"].astype(str).str.lower() == email]
    is_existing = not user.empty

    if is_existing:
        if st.session_state["name"] == "":
            st.session_state["name"] = safe_str(user.iloc[0]["Name of Respondent"])
            st.session_state["contact"] = safe_str(user.iloc[0]["Contact Number"])
            st.session_state["cust_name"] = safe_str(user.iloc[0]["Customer Name"])
            st.session_state["town"] = safe_str(user.iloc[0]["Customer Town"])
            st.session_state["code"] = safe_str(user.iloc[0]["Customer Code"])
    else:
        st.info("🆕 New Customer - Please fill details")
else:
    is_existing = False

# ==============================
# ⭐ RATING UI FUNCTION
# ==============================
def rating_ui(question, key):
    st.markdown(f"### {question}")

    col1, col2, col3 = st.columns([1,5,1])

    with col1:
        st.write("Poor")

    with col2:
        rating = st.radio("", ["1","2","3","4","5"], horizontal=True, key=key)

    with col3:
        st.write("Excellent")

    return rating

# ==============================
# 🧾 FORM (UNCHANGED)
# ==============================
with st.form("survey_form"):

    st.subheader("👤 Customer Details")

    name_input = st.text_input("Name *", key="name")
    contact_input = st.text_input("Contact *", key="contact")
    cust_name_input = st.text_input("Customer Name *", key="cust_name")
    town_input = st.text_input("Town *", key="town")
    cust_code_input = st.text_input("Customer Code *", key="code")

    st.markdown("---")

    rating_invoice = rating_ui("1. Rating for On-time delivery of invoices from Dabur. *", "q1")

    delivery_time = st.selectbox(
        "Average delivery time from invoicing? (In days)",
        ["1 Day","2 Days","3 Days","4 Days or more"]
    )

    comment_invoice = st.text_area("Please share any comments about your rating *", key="c1")

    st.markdown("---")

    rating_stock = rating_ui("2. Rating for quality of stock delivery (Shortage/ Damage/ Mismatch)*", "q2")
    comment_stock = st.text_area("Please share any comments about your rating. *", key="c2")

    st.markdown("---")

    rating_claims = rating_ui("3. Rating for timely settlement of claims (Shortages/ Damages supplied by Dabur CFA/Transporter). *", "q3")
    comment_claims = st.text_area("Please share any comments about your rating. *", key="c3")

    st.markdown("---")

    rating_support = rating_ui("4. Rating for responsiveness of Dabur CFA team in providing timely support and issue resolution. *", "q4")
    comment_support = st.text_area("Please share any comments about your rating. *", key="c4")

    st.markdown("---")

    st.subheader("🏢 Competitor Feedback")

    other_companies = st.text_area("Name of other companies handled.", key="c5")
    other_feedback = st.text_area("Feedback on services offered by other companies.", key="c6")
    pdp_followed = st.text_area("Is PDP followed in dispatches by other companies. If yes, please specify.", key="c7")

    st.markdown("---")

    overall_rating = rating_ui("6. Overall Rating for services from Dabur CFA *", "q6")
    overall_feedback = st.text_area("Overall Feedback *", key="c8")

    submit = st.form_submit_button("Submit", disabled=already_submitted)

# ==============================
# 💾 SAVE (UNCHANGED STRUCTURE)
# ==============================
if submit:

    if email == "":
        st.error("⚠️ Email is required")
    else:
        responses_ws.append_row([
            str(datetime.now()), email, name_input, cust_name_input,
            town_input, cust_code_input,
            rating_invoice, delivery_time, rating_stock,
            rating_claims, rating_support, overall_rating,
            comment_invoice, comment_stock, comment_claims,
            comment_support, other_companies,
            other_feedback, pdp_followed, overall_feedback
        ])

        if not is_existing:
            customers_ws.append_row([
                email, name_input, contact_input,
                cust_name_input, town_input, cust_code_input
            ])

        st.success("✅ Submitted Successfully!")

        # ✅ SAFE RESET
        for key in list(st.session_state.keys()):
            del st.session_state[key]

        st.rerun()

# ==============================
# 🧹 CLEAR BUTTON
# ==============================
if st.button("🧹 Clear Form"):
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()
