import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date
import database as db

st.set_page_config(page_title="Expense Tracker", page_icon="💰", layout="wide")
db.init_db()

CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Rent", "Health", "Entertainment", "Other"]

st.title("💰 Expense Tracker")

# ---------- SIDEBAR: Add Expense ----------
with st.sidebar:
    st.header("➕ Add Expense")
    with st.form("add_form", clear_on_submit=True):
        d = st.date_input("Date", date.today())
        category = st.selectbox("Category", CATEGORIES)
        amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0)
        note = st.text_input("Note (optional)")
        submitted = st.form_submit_button("Save")
        if submitted:
            if amount > 0:
                db.add_expense(str(d), category, amount, note)
                st.success("Expense saved!")
            else:
                st.error("Amount 0 se zyada daalo")

# ---------- LOAD DATA ----------
df = db.get_expenses()
if df.empty:
    st.info("Abhi koi expense nahi hai. Left side se pehla expense add karo 👈")
    st.stop()

df["date"] = pd.to_datetime(df["date"])
df["month"] = df["date"].dt.strftime("%Y-%m")

tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "📋 All Expenses", "🎯 Budget"])

# ---------- TAB 1: Dashboard ----------
with tab1:
    months = sorted(df["month"].unique(), reverse=True)
    month = st.selectbox("Month select karo", months)
    mdf = df[df["month"] == month]
    by_cat = mdf.groupby("category")["amount"].sum().sort_values(ascending=False)

    st.metric("Total Spent", f"₹{mdf['amount'].sum():,.0f}")

    # Budget alerts
    budgets = db.get_budgets()
    for _, row in budgets.iterrows():
        spent = by_cat.get(row["category"], 0)
        limit = row["monthly_limit"]
        if spent > limit:
            st.error(f"🚨 {row['category']}: ₹{spent:,.0f} kharch, budget ₹{limit:,.0f} cross ho gaya!")
        elif spent >= 0.8 * limit:
            st.warning(f"⚠️ {row['category']}: budget ka 80% ho gaya (₹{spent:,.0f}/₹{limit:,.0f})")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Category wise")
        fig, ax = plt.subplots()
        ax.pie(by_cat.values, labels=by_cat.index, autopct="%1.0f%%")
        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.subheader("Monthly totals")
        monthly = df.groupby("month")["amount"].sum().sort_index()
        fig, ax = plt.subplots()
        ax.bar(monthly.index, monthly.values, color="#e91e63")
        ax.set_ylabel("₹")
        plt.xticks(rotation=45)
        st.pyplot(fig)
        plt.close(fig)

# ---------- TAB 2: All Expenses ----------
with tab2:
    st.dataframe(df[["id", "date", "category", "amount", "note"]], use_container_width=True)
    del_id = st.selectbox("Delete karne ke liye ID chuno", df["id"])
    if st.button("🗑️ Delete"):
        db.delete_expense(int(del_id))
        st.rerun()

# ---------- TAB 3: Budget ----------
with tab3:
    st.subheader("Monthly budget set karo")
    b_cat = st.selectbox("Category", CATEGORIES, key="b_cat")
    b_limit = st.number_input("Monthly limit (₹)", min_value=0.0, step=500.0)
    if st.button("Save Budget"):
        db.set_budget(b_cat, b_limit)
        st.success("Budget saved!")
        st.rerun()
    st.dataframe(db.get_budgets(), use_container_width=True)