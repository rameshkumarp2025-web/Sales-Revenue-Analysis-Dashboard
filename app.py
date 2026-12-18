import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Sales & Revenue Dashboard", page_icon="📊", layout="wide")

# ---------- Styling ----------
st.markdown("""
<style>
    .main {background-color: #f7f9fc;}
    [data-testid="stMetric"] {
        background: white; padding: 16px 18px; border-radius: 12px;
        border: 1px solid #e8edf5; box-shadow: 0 2px 8px rgba(20,40,80,.04);
    }
    .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
    h1 {color: #14213d;}
    div[data-testid="stSidebar"] {background: #eef3fb;}
</style>
""", unsafe_allow_html=True)

st.title("Sales & Revenue Analysis Dashboard")
st.caption("Explore sales performance, revenue trends, product performance and profitability.")

DATA_PATH = Path(__file__).parent / "data" / "sample_sales_data.csv"

@st.cache_data
def load_default_data():
    return pd.read_csv(DATA_PATH)

def normalize_data(frame):
    frame = frame.copy()
    required = ["Order_Date", "Product", "Category", "Quantity", "Revenue"]
    missing = [c for c in required if c not in frame.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    frame["Order_Date"] = pd.to_datetime(frame["Order_Date"], errors="coerce")
    frame["Quantity"] = pd.to_numeric(frame["Quantity"], errors="coerce").fillna(0)
    frame["Revenue"] = pd.to_numeric(frame["Revenue"], errors="coerce").fillna(0)
    if "Cost" not in frame.columns:
        frame["Cost"] = 0.0
    frame["Cost"] = pd.to_numeric(frame["Cost"], errors="coerce").fillna(0)
    if "Profit" not in frame.columns:
        frame["Profit"] = frame["Revenue"] - frame["Cost"]
    frame["Profit"] = pd.to_numeric(frame["Profit"], errors="coerce").fillna(0)
    for col in ["Region", "Sales_Channel", "Sales_Rep"]:
        if col not in frame.columns:
            frame[col] = "Not specified"
        frame[col] = frame[col].fillna("Not specified").astype(str)
    frame = frame.dropna(subset=["Order_Date", "Product", "Category"])
    return frame

st.sidebar.header("Data")
uploaded = st.sidebar.file_uploader("Upload sales data (CSV or Excel)", type=["csv", "xlsx", "xls"])
try:
    if uploaded is not None:
        if uploaded.name.lower().endswith(".csv"):
            raw = pd.read_csv(uploaded)
        else:
            raw = pd.read_excel(uploaded)
        data = normalize_data(raw)
        st.sidebar.success(f"Loaded {len(data):,} records")
    else:
        data = normalize_data(load_default_data())
        st.sidebar.info("Showing the included sample dataset.")
except Exception as exc:
    st.error(f"Could not load the file: {exc}")
    st.stop()

if data.empty:
    st.warning("No valid records are available after cleaning the data.")
    st.stop()

# ---------- Filters ----------
st.sidebar.header("Filters")
min_date = data["Order_Date"].min().date()
max_date = data["Order_Date"].max().date()
date_range = st.sidebar.date_input("Order date range", value=(min_date, max_date),
                                   min_value=min_date, max_value=max_date)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

def options_for(col):
    return sorted(data[col].dropna().astype(str).unique().tolist())

categories = st.sidebar.multiselect("Category", options_for("Category"), default=options_for("Category"))
regions = st.sidebar.multiselect("Region", options_for("Region"), default=options_for("Region"))
channels = st.sidebar.multiselect("Sales channel", options_for("Sales_Channel"), default=options_for("Sales_Channel"))
products = st.sidebar.multiselect("Product", options_for("Product"), default=options_for("Product"))

filtered = data[
    data["Order_Date"].dt.date.between(start_date, end_date)
    & data["Category"].astype(str).isin(categories)
    & data["Region"].astype(str).isin(regions)
    & data["Sales_Channel"].astype(str).isin(channels)
    & data["Product"].astype(str).isin(products)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters. Change one or more filters.")
    st.stop()

# ---------- KPI cards ----------
total_revenue = filtered["Revenue"].sum()
total_profit = filtered["Profit"].sum()
total_orders = filtered["Order_ID"].nunique() if "Order_ID" in filtered.columns else len(filtered)
total_units = filtered["Quantity"].sum()
profit_margin = (total_profit / total_revenue * 100) if total_revenue else 0
avg_order_value = total_revenue / total_orders if total_orders else 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
c2.metric("Total Profit", f"₹{total_profit:,.0f}")
c3.metric("Orders", f"{total_orders:,.0f}")
c4.metric("Units Sold", f"{total_units:,.0f}")
c5.metric("Profit Margin", f"{profit_margin:.1f}%")

st.divider()

# ---------- Trend ----------
left, right = st.columns([1.65, 1])
monthly = (filtered.assign(Month=filtered["Order_Date"].dt.to_period("M").dt.to_timestamp())
           .groupby("Month", as_index=False).agg(Revenue=("Revenue", "sum"), Profit=("Profit", "sum")))
with left:
    st.subheader("Monthly Revenue & Profit")
    fig = px.line(monthly, x="Month", y=["Revenue", "Profit"], markers=True,
                  labels={"value": "Amount (₹)", "Month": "Month", "variable": "Metric"})
    fig.update_layout(legend_title_text="", hovermode="x unified", margin=dict(l=10,r=10,t=25,b=10))
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Revenue by Category")
    cat = filtered.groupby("Category", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
    fig = px.pie(cat, names="Category", values="Revenue", hole=.48)
    fig.update_layout(margin=dict(l=5,r=5,t=25,b=5), legend_title_text="")
    st.plotly_chart(fig, use_container_width=True)

# ---------- Product / region ----------
left, right = st.columns(2)
with left:
    st.subheader("Top 10 Products by Revenue")
    top_products = (filtered.groupby("Product", as_index=False)["Revenue"].sum()
                    .sort_values("Revenue", ascending=False).head(10))
    fig = px.bar(top_products.sort_values("Revenue"), x="Revenue", y="Product",
                 orientation="h", text_auto=".2s", labels={"Revenue": "Revenue (₹)"})
    fig.update_layout(showlegend=False, margin=dict(l=10,r=10,t=25,b=10))
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Revenue by Region")
    region = filtered.groupby("Region", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
    fig = px.bar(region, x="Region", y="Revenue", color="Region", text_auto=".2s")
    fig.update_layout(showlegend=False, margin=dict(l=10,r=10,t=25,b=10))
    st.plotly_chart(fig, use_container_width=True)

# ---------- Channel and table ----------
left, right = st.columns([1, 1.5])
with left:
    st.subheader("Sales Channel Contribution")
    channel = filtered.groupby("Sales_Channel", as_index=False)["Revenue"].sum()
    fig = px.bar(channel, x="Sales_Channel", y="Revenue", color="Sales_Channel", text_auto=".2s")
    fig.update_layout(showlegend=False, margin=dict(l=10,r=10,t=25,b=10))
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Detailed Sales Data")
    display_cols = [c for c in ["Order_ID", "Order_Date", "Product", "Category", "Region",
                                "Sales_Channel", "Quantity", "Revenue", "Profit"] if c in filtered.columns]
    st.dataframe(filtered[display_cols].sort_values("Order_Date", ascending=False),
                 use_container_width=True, hide_index=True, height=320)

# ---------- Export ----------
st.subheader("Download filtered data")
csv_bytes = filtered.to_csv(index=False).encode("utf-8")
st.download_button("Download filtered results as CSV", data=csv_bytes,
                   file_name="filtered_sales_data.csv", mime="text/csv")

st.caption("Note: The included dataset is synthetic sample data for demonstration. Replace it with your own business data for real analysis.")
