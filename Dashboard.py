import streamlit as st
import plotly.express as px
import pandas as pd
import os
import warnings
warnings.filterwarnings('ignore')

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Adidas Sales Dashboard", page_icon="📊", layout="wide")
st.title("📊 Adidas Sales Analysis Dashboard")
st.markdown('<style>div.block-container{padding-top:1rem;}</style>', unsafe_allow_html=True)

# ---------------- FILE UPLOAD ----------------
fl = st.file_uploader("📂 Upload Adidas Excel File", type=["xlsx", "xls", "csv"])

default_path = r"C:\Users\saumya\Downloads\Adidas\Adidas.xlsx"

if fl is not None:
    if fl.name.endswith(".csv"):
        df = pd.read_csv(fl)
    else:
        df = pd.read_excel(fl)
    st.success("✅ File uploaded successfully")

elif os.path.exists(default_path):
    df = pd.read_excel(default_path)
    st.info("ℹ️ Default Adidas.xlsx loaded")

else:
    st.error("❌ Adidas.xlsx file not found!")
    st.stop()

# ---------------- DATE FIX ----------------
if "Order Date" not in df.columns:
    st.error("❌ Your file must contain 'Order Date' column!")
    st.stop()

df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")

# ---------------- DATE FILTER ----------------
col1, col2 = st.columns((2))

startDate = df["Order Date"].min()
endDate = df["Order Date"].max()

with col1:
    date1 = pd.to_datetime(st.date_input("Start Date", startDate))

with col2:
    date2 = pd.to_datetime(st.date_input("End Date", endDate))

df = df[(df["Order Date"] >= date1) & (df["Order Date"] <= date2)].copy()

# ---------------- SIDEBAR FILTERS ----------------
st.sidebar.header("🎯 Filter Your Data")

region = st.sidebar.multiselect("Select Region", df["Region"].unique())
state = st.sidebar.multiselect("Select State", df["State"].unique())
city = st.sidebar.multiselect("Select City", df["City"].unique())

filtered_df = df.copy()

if region:
    filtered_df = filtered_df[filtered_df["Region"].isin(region)]
if state:
    filtered_df = filtered_df[filtered_df["State"].isin(state)]
if city:
    filtered_df = filtered_df[filtered_df["City"].isin(city)]

# ---------------- CATEGORY WISE SALES ----------------
col1, col2 = st.columns((2))

category_df = filtered_df.groupby("Category", as_index=False)["Sales"].sum()

with col1:
    st.subheader("Category Wise Sales")
    fig = px.bar(category_df, x="Category", y="Sales", text_auto=True)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Region Wise Sales")
    fig = px.pie(filtered_df, values="Sales", names="Region", hole=0.4)
    st.plotly_chart(fig, use_container_width=True)

# ---------------- TIME SERIES ----------------
filtered_df["month_year"] = filtered_df["Order Date"].dt.to_period("M").astype(str)

linechart = filtered_df.groupby("month_year")["Sales"].sum().reset_index()

st.subheader("📈 Monthly Sales Trend")
fig2 = px.line(linechart, x="month_year", y="Sales", markers=True)
st.plotly_chart(fig2, use_container_width=True)

# ---------------- TREE MAP ----------------
st.subheader("🧩 Sales Distribution TreeMap")
fig3 = px.treemap(
    filtered_df,
    path=["Region", "Category", "Sub-Category"],
    values="Sales"
)
st.plotly_chart(fig3, use_container_width=True)

# ---------------- SEGMENT & CATEGORY PIE ----------------
chart1, chart2 = st.columns(2)

with chart1:
    fig = px.pie(filtered_df, values="Sales", names="Segment")
    st.plotly_chart(fig, use_container_width=True)

with chart2:
    fig = px.pie(filtered_df, values="Sales", names="Category")
    st.plotly_chart(fig, use_container_width=True)

# ---------------- SCATTER ----------------
st.subheader("📍 Sales vs Profit")
scatter = px.scatter(filtered_df, x="Sales", y="Profit", size="Quantity")
st.plotly_chart(scatter, use_container_width=True)

# ---------------- DATA PREVIEW ----------------
with st.expander("🔍 View Dataset"):
    st.dataframe(filtered_df.head(500))

# ---------------- DOWNLOAD DATA ----------------
csv = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download Filtered Data", csv, "Adidas_Filtered_Data.csv", "text/csv")
