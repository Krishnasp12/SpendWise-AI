import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import os
from dotenv import load_dotenv
from google import genai
load_dotenv()

st.set_page_config(
    page_title="SpendWise AI",
    page_icon="💰",
    layout="wide"
)

st.title("💰 SpendWise AI")
st.subheader("Intelligent Expense Explanation Assistant")

st.write(
    "Understand your spending habits "
    "with intelligent expense analytics."
)

st.divider()

# Load default expense dataset
file_path = Path("data/expenses.csv")

if file_path.exists():
    df = pd.read_csv(file_path)
else:
    df = pd.DataFrame(
        columns=["Date", "Description", "Amount", "Category"]
    )

# Upload CSV
st.sidebar.header("📂 Upload Expenses")

uploaded_file = st.sidebar.file_uploader(
    "Upload your expense CSV",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

# Validate dataset
required_columns = [
    "Date", "Description", "Amount", "Category"
]

if all(col in df.columns for col in required_columns):

    df["Amount"] = pd.to_numeric(
        df["Amount"], errors="coerce"
    )

    df["Date"] = pd.to_datetime(
        df["Date"], errors="coerce"
    )

    df = df.dropna(
        subset=["Date", "Amount", "Category"]
    )

    if not df.empty:

        # Dashboard metrics
        total_expenses = df["Amount"].sum()
        total_transactions = len(df)

        st.header("📊 Expense Dashboard")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Expenses",
            f"₹{total_expenses:,.2f}"
        )

        col2.metric(
            "Total Transactions",
            total_transactions
        )

        col3.metric(
            "Average Expense",
            f"₹{df['Amount'].mean():,.2f}"
        )

        st.divider()

        # Category analysis
        st.header("📈 Expense Analysis")

        category_expenses = (
            df.groupby("Category")["Amount"]
            .sum()
            .reset_index()
        )

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Category-wise Expenses")

            fig = px.pie(
                category_expenses,
                names="Category",
                values="Amount",
                hole=0.4,
                title="Expense Distribution"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:
            st.subheader("Expense Comparison")

            fig2 = px.bar(
                 category_expenses,
                 x="Category",
                 y="Amount",
                 color="Category",
                 title="Category-wise Spending"
            )

            st.plotly_chart(
                fig2,
                use_container_width=True
            )

        st.divider()

        # Monthly analysis
        st.header("📅 Monthly Expense Analysis")

        df["Month"] = df["Date"].dt.strftime("%Y-%m")

        monthly_expenses = (
            df.groupby("Month")["Amount"]
            .sum()
            .reset_index()
        )

        fig3 = px.bar(
            monthly_expenses,
            x="Month",
            y="Amount",
            title="Monthly Spending Trend"
        )
        fig3.update_xaxes(type="category")
        st.plotly_chart(
            fig3,
            use_container_width=True
        )

        st.divider()

        # Transaction history
        st.header("📋 Transaction History")

        st.dataframe(
            df[required_columns],
            use_container_width=True
        )
        # AI Spending Recommendations
        st.divider()
        st.header("🤖 AI Spending Recommendations")

        api_key = os.getenv("GEMINI_API_KEY")

        if st.button("Generate AI Recommendations"):
            if not api_key:
                st.error("Gemini API key not found. Check your .env file.")
            else:
                try:
                    client = genai.Client(api_key=api_key)

                    expense_summary = category_expenses.to_string(index=False)

                    prompt = f"""
                    Analyze these expenses:
                    {expense_summary}

                    Give:
                    1. Highest spending category
                    2. Spending habits
                    3. Three practical saving recommendations

                    Use simple English.
                    """

                    with st.spinner("AI is analyzing your expenses..."):
                        response = client.models.generate_content(
                            model="gemini-3.8-flash",
                            contents=prompt
                        )

                    st.markdown(response.text)

                except Exception as e:
                    st.error(f"AI Error: {e}")

    else:
        st.warning("No valid expense records found.")

else:
    st.error(
        "Invalid CSV format. Please include "
        "Date, Description, Amount and Category."
    )

