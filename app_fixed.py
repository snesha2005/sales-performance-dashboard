import streamlit as st
import pandas as pd
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import io

# Page config
st.set_page_config(page_title="Sales Performance Dashboard", layout="wide", page_icon="📊")

@st.cache_data
def load_data():
    df = pd.read_csv('data/sales_data.csv')
    df['Date'] = pd.to_datetime(df['Date'])
    return df

@st.cache_data
def process_data(df):
    df_clean = df.copy()
    df_clean = df_clean.dropna()
    df_clean = df_clean.drop_duplicates()
    
    df_clean['MonthYear'] = df_clean['Date'].dt.to_period('M').astype(str)
    df_clean['AOV'] = df_clean['Sales'] / df_clean.groupby('OrderID')['Sales'].transform('count')
    df_clean['ProfitMargin'] = (df_clean['Profit'] / df_clean['Sales']) * 100
    
    kpis = {
        'Total Sales': df_clean['Sales'].sum(),
        'Total Profit': df_clean['Profit'].sum(),
        'Total Orders': df_clean['OrderID'].nunique(),
        'Profit Margin %': round(df_clean['ProfitMargin'].mean(skipna=True), 2),
        'Avg Order Value': df_clean['Sales'].sum() / df_clean['OrderID'].nunique()
    }
    
    monthly_sales = df_clean.groupby('MonthYear')['Sales'].sum().reset_index()
    monthly_sales['Growth'] = monthly_sales['Sales'].pct_change() * 100
    
    top_products = df_clean.groupby('Product')['Sales'].sum().sort_values(ascending=False).head(10).reset_index()
    region_profit = df_clean.groupby('Region')['Profit'].sum().sort_values(ascending=False).reset_index()
    
    return df_clean, kpis, monthly_sales, top_products, region_profit

def create_kpi_cards(kpis):
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Total Sales", f"${kpis['Total Sales']:,.2f}")
    with col2:
        st.metric("Total Profit", f"${kpis['Total Profit']:,.2f}")
    with col3:
        st.metric("Total Orders", kpis['Total Orders'])
    with col4:
        st.metric("Profit Margin", f"{kpis['Profit Margin %']}%")
    with col5:
        st.metric("Avg Order Value", f"${kpis['Avg Order Value']:,.2f}")

def insights(df):
    st.subheader("🧠 Key Insights")
    if df.empty:
        st.warning("No data for selected filters")
        return
    
    # Best product by total sales
    product_sales = df.groupby('Product')['Sales'].sum()
    best_product = product_sales.idxmax() if not product_sales.empty else "No data"
    
    # Worst region by profit
    region_profit_agg = df.groupby('Region')['Profit'].sum()
    worst_region = region_profit_agg.idxmin() if not region_profit_agg.empty else "No data"
    
    # Discount impact
    high_disc_pct = round(df['DiscountPercent'].quantile(0.75), 1)
    high_discount = df[df['DiscountPercent'] > high_disc_pct]
    if len(high_discount) > 0 and len(df) > 0:
        discount_diff = round((df['ProfitMargin'].mean(skipna=True) - high_discount['ProfitMargin'].mean(skipna=True)), 1)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info(f"**Best Product**: {best_product}")
        with col2:
            st.warning(f"**Worst Region**: {worst_region}")
        with col3:
            st.success(f"**Discount Impact**: High discounts (> {high_disc_pct}%) reduce margin by {discount_diff}%")
    else:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info(f"**Best Product**: {best_product}")
        with col2:
            st.warning(f"**Worst Region**: {worst_region}")
        with col3:
            st.info("**Discount Impact**: Insufficient data")

def main():
    st.title("📈 Sales Performance Dashboard")
    st.markdown("Complete BI system: Data → ETL → Analysis → Viz → Insights")
    
    df = load_data()
    df_processed, kpis, monthly_sales, top_products, region_profit = process_data(df)
    
    # Sidebar filters
    st.sidebar.header("🔍 Filters")
    region_filter = st.sidebar.multiselect("Region", df['Region'].unique(), default=df['Region'].unique())
    category_filter = st.sidebar.multiselect("Category", df['Category'].unique(), default=df['Category'].unique())
    date_range = st.sidebar.date_input("Date Range", (df['Date'].min().date(), df['Date'].max().date()))
    
    start_date = pd.to_datetime(date_range[0])
    end_date = pd.to_datetime(date_range[1])
    
    filtered_df = df_processed[
        (df_processed['Region'].isin(region_filter)) &
        (df_processed['Category'].isin(category_filter)) &
        (df_processed['Date'].between(start_date, end_date))
    ].copy()
    
    # KPIs
    _, kpis_col, _ = st.columns([0.1, 4, 0.1])
    with kpis_col:
        _, kpis1, _, kpis2, _ = st.columns(5)
        create_kpi_cards(process_data(filtered_df)[1])
    
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📦 Products", "🌍 Regions", "⏰ Trends"])
    
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            fig_line = px.line(monthly_sales, x='MonthYear', y='Sales', title="Monthly Sales")
            st.plotly_chart(fig_line, use_container_width=True)
        with col2:
            fig_pie = px.pie(filtered_df, names='Category', values='Sales', title="Category Distribution")
            st.plotly_chart(fig_pie, use_container_width=True)
    
    with tab2:
        fig_top = px.bar(top_products.head(10), x='Product', y='Sales', title="Top Products")
        fig_top.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_top, use_container_width=True)
    
    with tab3:
        fig_region = px.bar(region_profit, x='Region', y='Profit', title="Profit by Region")
        st.plotly_chart(fig_region, use_container_width=True)
    
    with tab4:
        fig_growth = px.line(monthly_sales, x='MonthYear', y='Growth', title="Growth Rate %")
        st.plotly_chart(fig_growth, use_container_width=True)
    
    insights(filtered_df)
    
    # Downloads
    st.subheader("📥 Downloads")
    csv_buffer = filtered_df.to_csv(index=False).encode()
    st.download_button("Filtered Data CSV", csv_buffer, "sales_filtered.csv", "text/csv")
    
    # Summary report
    summary = f"Sales Summary\\nTotal Sales: ${process_data(filtered_df)[1]['Total Sales']:,.2f}\\nTotal Profit: ${process_data(filtered_df)[1]['Total Profit']:,.2f}"
    st.download_button("Summary Report", summary, "summary.txt")

if __name__ == "__main__":
    main()

