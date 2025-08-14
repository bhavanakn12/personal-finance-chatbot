import os
import requests
import streamlit as st
from dotenv import load_dotenv
from prompts import FINANCE_PROMPT

# --- Load environment variables ---
load_dotenv()
HF_TOKEN = os.getenv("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")  # Your token
MODEL_ID = os.getenv("MODEL_ID", "mistralai/Mistral-7B-Instruct-v0.3")
API_URL = f"https://api-inference.huggingface.co/models/{MODEL_ID}"
HEADERS = {"Authorization": f"Bearer {HF_TOKEN}"}

# --- Finance calculation functions ---
def calculate_savings(income, expenses):
    return income - expenses

def calculate_emi(principal, rate, months):
    r = rate / 12 / 100
    emi = principal * r * (1 + r) ** months / ((1 + r) ** months - 1)
    return round(emi, 2)

def calculate_pf(salary, pf_rate=12):
    return round(salary * pf_rate / 100, 2)

def calculate_tax(income):
    if income <= 250000:
        return 0
    elif income <= 500000:
        return round((income - 250000) * 0.05, 2)
    elif income <= 1000000:
        return round((250000 * 0.05) + (income - 500000) * 0.2, 2)
    else:
        return round((250000 * 0.05) + (500000 * 0.2) + (income - 1000000) * 0.3, 2)

def calculate_investment_growth(principal, annual_rate, years):
    return round(principal * (1 + annual_rate / 100) ** years, 2)

def calculate_spending_breakdown(salary, rent, shopping, other):
    total_spent = rent + shopping + other
    savings = salary - total_spent
    return {
        "total_spent": total_spent,
        "savings": savings,
        "rent_percent": round((rent / salary) * 100, 2) if salary > 0 else 0,
        "shopping_percent": round((shopping / salary) * 100, 2) if salary > 0 else 0,
        "other_percent": round((other / salary) * 100, 2) if salary > 0 else 0
    }

def money_saving_tips(savings, salary):
    tips = []
    if savings <= 0:
        tips.append("⚠️ You're spending more than you earn. Cut down on non-essential expenses.")
    elif savings < salary * 0.2:
        tips.append("💡 Try to save at least 20% of your income each month.")
    else:
        tips.append("✅ Great job! You're saving a healthy portion of your salary.")
    tips.extend([
        "📌 Create a monthly budget and track expenses.",
        "📌 Consider investing in SIPs or index funds for long-term growth.",
        "📌 Build an emergency fund covering 6 months of expenses."
    ])
    return tips

# --- Hugging Face API ---
def query_mistral(prompt):
    payload = {
        "inputs": FINANCE_PROMPT.format(question=prompt),
        "parameters": {"max_new_tokens": 300, "temperature": 0.7}
    }
    response = requests.post(API_URL, headers=HEADERS, json=payload)
    if response.status_code != 200:
        return f"Error: {response.text}"
    data = response.json()
    if isinstance(data, list) and len(data) > 0:
        return data[0].get("generated_text", "").strip()
    return "No response from model."

# --- Streamlit UI ---
st.set_page_config(page_title="Personal Finance Chatbot", page_icon="💰", layout="wide")
st.title("💬 Personal Finance Chatbot")

# Create two columns: left for chatbot, right for finance calculator
col1, col2 = st.columns([2, 1])

# --- LEFT SIDE: Chatbot ---
with col1:
    st.subheader("💬 Chat with the Finance Bot")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).markdown(msg["content"])

    if prompt := st.chat_input("Type your finance question here..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.chat_message("user").markdown(prompt)

        answer = ""
        try:
            words = prompt.lower()
            numbers = [float(s) for s in prompt.replace("₹", "").replace(",", "").split() if s.replace('.', '', 1).isdigit()]

            if "savings" in words or ("income" in words and "expenses" in words):
                if len(numbers) >= 2:
                    answer = f"💰 Your savings would be ₹{calculate_savings(numbers[0], numbers[1])}"
            elif "emi" in words:
                if len(numbers) >= 3:
                    answer = f"📄 Your EMI is ₹{calculate_emi(numbers[0], numbers[1], int(numbers[2]))}"
            elif "pf" in words or "provident fund" in words:
                if len(numbers) >= 1:
                    answer = f"🏦 Your PF contribution is ₹{calculate_pf(numbers[0])} per month"
            elif "tax" in words:
                if len(numbers) >= 1:
                    answer = f"💼 Your estimated annual tax is ₹{calculate_tax(numbers[0])}"
            elif "invest" in words or "investment" in words:
                if len(numbers) >= 3:
                    answer = f"📈 Your investment will grow to ₹{calculate_investment_growth(numbers[0], numbers[1], numbers[2])} in {int(numbers[2])} years"

        except Exception as e:
            answer = f"Error in calculation: {e}"

        if not answer:
            with st.spinner("Thinking..."):
                answer = query_mistral(prompt)

        st.chat_message("assistant").markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})

# --- RIGHT SIDE: Finance Calculator ---
with col2:
    st.header("📊 Finance Calculator")

    salary_input = st.number_input("Monthly Salary (₹)", min_value=0.0, step=100.0)
    rent_input = st.number_input("Rent (₹)", min_value=0.0, step=100.0)
    shopping_input = st.number_input("Shopping (₹)", min_value=0.0, step=100.0)
    other_input = st.number_input("Other Expenses (₹)", min_value=0.0, step=100.0)

    st.subheader("💹 Investments")
    invest_amount = st.number_input("Investment Amount (₹)", min_value=0.0, step=100.0)
    invest_rate = st.number_input("Annual Investment Rate (%)", min_value=0.0, step=0.5)
    invest_years = st.number_input("Investment Duration (Years)", min_value=1, step=1)

    if st.button("Calculate Report"):
        breakdown = calculate_spending_breakdown(salary_input, rent_input, shopping_input, other_input)
        pf_monthly = calculate_pf(salary_input)
        pf_annual = pf_monthly * 12
        annual_income = salary_input * 12
        tax = calculate_tax(annual_income)
        investment_future_value = calculate_investment_growth(invest_amount, invest_rate, invest_years)

        st.markdown("---")
        st.subheader("💵 Finance Report")
        st.write(f"**Monthly Salary:** ₹{salary_input}")
        st.write(f"**Total Monthly Expenses:** ₹{breakdown['total_spent']}")
        st.write(f"**Monthly Savings:** ₹{breakdown['savings']}")
        st.write(f"🏦 **PF Contribution (Monthly):** ₹{pf_monthly}")
        st.write(f"🏦 **PF Contribution (Annual):** ₹{pf_annual}")
        st.write(f"💼 **Estimated Annual Tax:** ₹{tax}")
        st.write(f"📈 **Future Value of Investment:** ₹{investment_future_value} after {invest_years} years")

        st.subheader("📊 Expense Breakdown (% of salary)")
        st.write(f"🏠 Rent: {breakdown['rent_percent']}%")
        st.write(f"🛍 Shopping: {breakdown['shopping_percent']}%")
        st.write(f"📌 Other: {breakdown['other_percent']}%")

        st.subheader("💡 Money Saving Tips")
        for tip in money_saving_tips(breakdown['savings'], salary_input):
            st.write(tip)
