import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="ApnoMart Executive Dashboard", layout="wide")
st.title("ApnoMart Q2 2026 Executive Dashboard")
st.caption("Prepared by Kanchi Hema Varshitha Sai | ApnoAI Data Analytics Intern")
st.info("Source CSV coverage is May–October 2026. The dashboard uses the full supplied dataset, not Q2-only records.")

@st.cache_data
def load_data():
    d = pd.read_csv("apnomart-sales-data.csv")
    d["Order_Date"] = pd.to_datetime(d["Order_Date"])
    return d

df = load_data()
regions = ["All"] + sorted(df["Region"].dropna().unique().tolist())
categories = ["All"] + sorted(df["Category"].dropna().unique().tolist())
c1, c2 = st.columns(2)
with c1:
    region_choice = st.selectbox("Filter by Region", regions)
with c2:
    category_choice = st.selectbox("Filter by Category", categories)

filtered = df.copy()
if region_choice != "All":
    filtered = filtered[filtered["Region"] == region_choice]
if category_choice != "All":
    filtered = filtered[filtered["Category"] == category_choice]

total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()
total_orders = filtered["Order_ID"].nunique()
profit_margin = total_profit / total_sales if total_sales else 0

k = st.columns(4)
k[0].metric("Total Sales", f"₹{total_sales:,.0f}")
k[1].metric("Total Profit", f"₹{total_profit:,.0f}")
k[2].metric("Total Orders", f"{total_orders:,}")
k[3].metric("Profit Margin", f"{profit_margin:.2%}")

tab1, tab2, tab3 = st.tabs(["Revenue Overview", "Profitability", "Customer Insights"])
with tab1:
    left, right = st.columns(2)
    with left:
        by_cat = filtered.groupby("Category", as_index=False)["Sales"].sum()
        st.plotly_chart(px.bar(by_cat, x="Category", y="Sales", title="Sales by Category"), use_container_width=True)
    with right:
        trend = filtered.groupby(filtered["Order_Date"].dt.to_period("M").astype(str), as_index=False)["Sales"].sum()
        trend.columns = ["Month", "Sales"]
        st.plotly_chart(px.line(trend, x="Month", y="Sales", markers=True, title="Monthly Sales Trend"), use_container_width=True)
with tab2:
    left, right = st.columns(2)
    with left:
        by_region = filtered.groupby("Region", as_index=False)["Profit"].sum()
        st.plotly_chart(px.bar(by_region, x="Region", y="Profit", title="Profit by Region"), use_container_width=True)
    with right:
        by_cat = filtered.groupby("Category", as_index=False).agg(Profit=("Profit","sum"), Sales=("Sales","sum"))
        by_cat["Profit Margin %"] = by_cat["Profit"] / by_cat["Sales"] * 100
        st.plotly_chart(px.bar(by_cat, x="Category", y="Profit Margin %", title="Profit Margin by Category"), use_container_width=True)
    st.plotly_chart(px.scatter(filtered, x="Discount", y="Profit", color="Category", title="Discount vs Profit"), use_container_width=True)
with tab3:
    seg = filtered.groupby("Customer_Segment", as_index=False).agg(Sales=("Sales","sum"), Profit=("Profit","sum"))
    seg["Profit Margin %"] = seg["Profit"] / seg["Sales"] * 100
    left, right = st.columns(2)
    with left:
        st.plotly_chart(px.bar(seg, x="Customer_Segment", y="Sales", title="Sales by Customer Segment"), use_container_width=True)
    with right:
        pay = filtered.groupby("Payment_Method", as_index=False)["Sales"].sum()
        st.plotly_chart(px.pie(pay, names="Payment_Method", values="Sales", title="Sales by Payment Method"), use_container_width=True)
st.caption("Profit Margin = Total Profit ÷ Total Sales. Filter selections update all dashboard metrics and charts.")
