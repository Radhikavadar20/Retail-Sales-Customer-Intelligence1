import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Retail Sales Dashboard",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #EAF2FA;
}
.block-container {
    padding-top: 1.5rem;
}
.dashboard-title {
    background: #0B3D75;
    color: white;
    padding: 20px;
    border-radius: 10px;
    text-align: center;
    font-size: 30px;
    font-weight: bold;
    margin-bottom: 20px;
}
.kpi {
    background: white;
    border: 2px solid #3182CE;
    border-radius: 12px;
    padding: 16px 8px;
    text-align: center;
    min-height: 105px;
}
.kpi-label {
    color: #34516E;
    font-size: 14px;
}
.kpi-value {
    color: #0B3D75;
    font-size: 25px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "cleaned_retail_sales.csv"
    )
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()

    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"], errors="coerce"
    )
    df["Quantity"] = pd.to_numeric(
        df["Quantity"], errors="coerce"
    )
    df["UnitPrice"] = pd.to_numeric(
        df["UnitPrice"], errors="coerce"
    )
    df = df.dropna(
        subset=["InvoiceDate", "Quantity", "UnitPrice"]
    )
    df["Sales"] = df["Quantity"] * df["UnitPrice"]
    return df

df = load_data()

st.markdown(
    '<div class="dashboard-title">'
    'Retail Sales & Customer Intelligence'
    '</div>',
    unsafe_allow_html=True
)

# Country filter
countries = sorted(df["Country"].dropna().unique())
country = st.selectbox(
    "Select Country", ["All"] + countries
)

if country != "All":
    df = df[df["Country"] == country]

if df.empty:
    st.warning("No data available for this selection.")
    st.stop()

# KPI Cards
total_sales = df["Sales"].sum()
total_orders = df["InvoiceNo"].nunique()
total_customers = df["CustomerID"].nunique()
total_quantity = df["Quantity"].sum()

avg_order = (
    total_sales / total_orders if total_orders else 0
)

kpis = [
    ("Total Sales", f"£{total_sales:,.0f}"),
    ("Total Orders", f"{total_orders:,}"),
    ("Total Customers", f"{total_customers:,}"),
    ("Quantity Sold", f"{total_quantity:,.0f}"),
    ("Avg. Order Value", f"£{avg_order:,.2f}"),
    ("Countries", f"{df['Country'].nunique()}")
]

cols = st.columns(6)

for col, (label, value) in zip(cols, kpis):
    with col:
        st.markdown(
            f'<div class="kpi">'
            f'<div class="kpi-label">{label}</div>'
            f'<div class="kpi-value">{value}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

st.write("")

# Monthly Sales
monthly = (
    df.assign(
        Month=df["InvoiceDate"].dt.to_period("M").astype(str)
    )
    .groupby("Month", as_index=False)["Sales"].sum()
)

fig1 = px.line(
    monthly,
    x="Month",
    y="Sales",
    markers=True,
    title="Monthly Sales Trend",
    color_discrete_sequence=["#1769AA"]
)

fig1.update_layout(
    template="plotly_white",
    height=340,
    margin=dict(l=20, r=20, t=50, b=20)
)

st.plotly_chart(fig1, use_container_width=True)

# Country and Product Analysis
left, right = st.columns(2)

country_sales = (
    df.groupby("Country", as_index=False)["Sales"]
    .sum()
    .nlargest(10, "Sales")
    .sort_values("Sales")
)

product_sales = (
    df.groupby("Description", as_index=False)["Sales"]
    .sum()
    .nlargest(10, "Sales")
    .sort_values("Sales")
)

with left:
    fig2 = px.bar(
        country_sales,
        x="Sales",
        y="Country",
        orientation="h",
        title="Top 10 Countries by Sales",
        color_discrete_sequence=["#2475B8"]
    )
    fig2.update_layout(
        template="plotly_white",
        height=400
    )
    st.plotly_chart(fig2, use_container_width=True)

with right:
    fig3 = px.bar(
        product_sales,
        x="Sales",
        y="Description",
        orientation="h",
        title="Top 10 Products by Sales",
        color_discrete_sequence=["#0B3D75"]
    )
    fig3.update_layout(
        template="plotly_white",
        height=400
    )
    st.plotly_chart(fig3, use_container_width=True)

# Top Products by Quantity
quantity = (
    df.groupby("Description", as_index=False)["Quantity"]
    .sum()
    .nlargest(10, "Quantity")
    .sort_values("Quantity")
)

fig4 = px.bar(
    quantity,
    x="Quantity",
    y="Description",
    orientation="h",
    title="Top 10 Products by Quantity",
    color_discrete_sequence=["#4299E1"]
)

fig4.update_layout(
    template="plotly_white",
    height=400
)

st.plotly_chart(fig4, use_container_width=True)