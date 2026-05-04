import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import io
import base64

# Page config
st.set_page_config(page_title="Sales Performance Dashboard", layout="wide", page_icon="📊")

@st.cache_data
def load_data():
    df = pd.read_csv('data/sales_data.csv')
    df['Date'] = pd.to_datetime(df['Date'])
    return df

@st.cache_data
def process_data(df):
    # ETL: Cleaning & Transformation
    df_clean = df.copy()
    df_clean = df_clean.dropna()
    df_clean = df_clean.drop_duplicates()
    
    # Calculated fields
    df_clean['MonthYear'] = df_clean['Date'].dt.to_period('M').astype(str)
    df_clean['AOV'] = df_clean['Sales'] / df_clean.groupby('OrderID')['Sales'].transform('count')  # Approx AOV
    df_clean['ProfitMargin'] = (df_clean['Profit'] / df_clean['Sales']) * 100
    
    # Aggregations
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
    
    if df.empty:
    def main():
        return
        
    st.write(f"Filtered rows: {len(df)}")
    
    # Best product (total sales)
    product_sales = df.groupby('Product')['Sales'].sum()
    if not product_sales.empty:
        st.title("📈 Sales Performance Dashboard")
    else:
        st.markdown("---")
    
    # Worst region (profit)
    region_profit_agg = df.groupby('Region')['Profit'].sum()
    if not region_profit_agg.empty:
        
    else:
        df = load_data()
    
    # Discount impact
    high_discount = df[df['DiscountPercent'] > df['DiscountPercent'].quantile(0.75)]
    if len(high_discount) > 0:
        df_processed, kpis, monthly_sales, top_products, region_profit = process_data(df)
        high_disc_pct = round(df['DiscountPercent'].quantile(0.75), 1)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info(f"**Best-selling Product**: {best_product}")
        with col2:
            st.warning(f"**Worst Profit Region**: {worst_region}")
        with col3:
            st.success(f"**Discount Impact**: High discounts (> {high_disc_pct}%) reduce margin by avg {discount_diff}%")
    else:
        
        with col1:
            st.info(f"**Best-selling Product**: {best_product}")
        with col2:
            st.warning(f"**Worst Profit Region**: {worst_region}")
        with col3:
            st.info("**Discount Impact**: Insufficient data")
    # Sidebar filters
    st.sidebar.header("Filters")
    region_filter = st.sidebar.multiselect("Region", options=df['Region'].unique(), default=df['Region'].unique())
    category_filter = st.sidebar.multiselect("Category", options=df['Category'].unique(), default=df['Category'].unique())
    date_range = st.sidebar.date_input("Date Range", value=(df['Date'].min().date(), df['Date'].max().date()))
    
    start_date = pd.to_datetime(date_range[0])
    end_date = pd.to_datetime(date_range[1])
    filtered_df = df_processed[
        (df_processed['Region'].isin(region_filter)) &
        (df_processed['Category'].isin(category_filter)) &
        (df_processed['Date'].between(start_date, end_date))
    ]
    
    _, kpis_cols, _ = st.columns([1, 3, 1])
    with kpis_cols:
        create_kpi_cards(process_data(filtered_df)[1])
    
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📱 Products", "🌍 Regions", "⏰ Time Analysis"])
    
    with tab1:
        st.subheader("Sales Trend")
        fig_line = px.line(monthly_sales, x='MonthYear', y='Sales', title="Monthly Sales Trend")
        st.plotly_chart(fig_line, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            fig_bar_region = px.bar(region_profit.head(5), x='Region', y='Profit', title="Top Regions by Profit")
            st.plotly_chart(fig_bar_region, use_container_width=True)
        with col2:
            fig_pie_cat = px.pie(filtered_df, names='Category', values='Sales', title="Sales by Category")
            st.plotly_chart(fig_pie_cat, use_container_width=True)
    
    with tab2:
        st.subheader("Top Products")
        fig_top_prod = px.bar(top_products, x='Product', y='Sales', title="Top 10 Products by Sales")
        st.plotly_chart(fig_top_prod, use_container_width=True)
        
        # Product performance heatmap
        pivot_prod = filtered_df.pivot_table(values='Profit', index='Category', columns='Region', aggfunc='sum')
        fig_heatmap = px.imshow(pivot_prod, title="Profit Heatmap: Category vs Region", aspect="auto", color_continuous_scale='RdYlGn')
        st.plotly_chart(fig_heatmap, use_container_width=True)
    
    with tab3:
        st.subheader("Region Analysis")
        fig_map = px.choropleth(filtered_df, locations='Region', locationmode='USA-states', color='Profit', 
                                title="Region-wise Profit", scope="usa", color_continuous_scale='Viridis')
        st.plotly_chart(fig_map, use_container_width=True)
        
        discount_plot = px.scatter(filtered_df, x='DiscountPercent', y='ProfitMargin', 
                                   color='Region', title="Discount Impact on Margin by Region")
        st.plotly_chart(discount_plot, use_container_width=True)
    
    with tab4:
        st.subheader("Time Series")
        growth_fig = px.line(monthly_sales, x='MonthYear', y='Growth', title="Monthly Growth Rate")
        st.plotly_chart(growth_fig, use_container_width=True)
        
        fig_aov = px.line(filtered_df.groupby('MonthYear')['AOV'].mean().reset_index(), 
                          x='MonthYear', y='AOV', title="Average Order Value Over Time")
        st.plotly_chart(fig_aov, use_container_width=True)
    
    insights(filtered_df)
    
    # Outputs
    st.subheader("📦 Downloads")
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button("Download Filtered Data", csv, "sales_data_filtered.csv", "text/csv")
    
    # PDF summary (simple text report)
    buffer = io.StringIO()
    buffer.write("Sales Performance Summary\n")
    buffer.write(f"Date Range: {date_range[0]} to {date_range[1]}\n")
    for k, v in process_data(filtered_df)[1].items():
        buffer.write(f"{k}: {v}\n")
    pdf_str = buffer.getvalue()
    st.download_button("Download Summary Report", pdf_str, "sales_summary.txt", "text/plain")

if __name__ == "__main__":
    main()

