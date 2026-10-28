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
    # Approx AOV
    df_clean['AOV'] = df_clean['Sales'] / df_clean.groupby('OrderID')['Sales'].transform('count')
    df_clean['ProfitMargin'] = (df_clean['Profit'] / df_clean['Sales']) * 100
    
    # Aggregations
    kpis = {
        'Total Sales': df_clean['Sales'].sum(),
        'Total Profit': df_clean['Profit'].sum(),
        'Total Orders': df_clean['OrderID'].nunique(),
        'Profit Margin %': round(df_clean['ProfitMargin'].mean(skipna=True), 2),
        'Avg Order Value': df_clean['Sales'].sum() / df_clean['OrderID'].nunique() if df_clean['OrderID'].nunique() > 0 else 0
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
        return
    
    st.subheader("💡 Insights")
    st.write(f"Filtered rows: {len(df)}")
    
    # Best product (total sales)
    product_sales = df.groupby('Product')['Sales'].sum()
    if not product_sales.empty:
        best_product = product_sales.idxmax()
        st.info(f"**Best-selling Product**: {best_product}")
    else:
        st.info("**Best-selling Product**: N/A")
    
    # Worst region (profit)
    region_profit_agg = df.groupby('Region')['Profit'].sum()
    if not region_profit_agg.empty:
        worst_region = region_profit_agg.idxmin()
        st.warning(f"**Worst Profit Region**: {worst_region}")
    else:
        st.warning("**Worst Profit Region**: N/A")
    
    # Discount impact
    if 'DiscountPercent' in df.columns and not df['DiscountPercent'].empty:
        high_discount_threshold = df['DiscountPercent'].quantile(0.75)
        high_discount = df[df['DiscountPercent'] > high_discount_threshold]
        if len(high_discount) > 0 and 'ProfitMargin' in df.columns:
            low_disc = df[df['DiscountPercent'] <= high_discount_threshold]
            if len(low_disc) > 0 and not low_disc['ProfitMargin'].empty and not high_discount['ProfitMargin'].empty:
                discount_diff = round(low_disc['ProfitMargin'].mean() - high_discount['ProfitMargin'].mean(), 1)
                st.success(f"**Discount Impact**: High discounts (> {high_discount_threshold:.1f}%) reduce margin by avg {discount_diff}%")
            else:
                st.info("**Discount Impact**: Insufficient data for comparison")
        else:
            st.info("**Discount Impact**: Insufficient data")
    else:
        st.info("**Discount Impact**: No discount data available")

def main():
    try:
        df = load_data()
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return
    
    df_processed_full, kpis_full, monthly_sales_full, top_products_full, region_profit_full = process_data(df)
    
    # Sidebar filters
    st.sidebar.header("Filters")
    region_filter = st.sidebar.multiselect("Region", options=df_processed_full['Region'].unique(), default=list(df_processed_full['Region'].unique()))
    category_filter = st.sidebar.multiselect("Category", options=df_processed_full['Category'].unique(), default=list(df_processed_full['Category'].unique()))
    date_range = st.sidebar.date_input("Date Range", value=(df_processed_full['Date'].min().date(), df_processed_full['Date'].max().date()))
    
    if len(date_range) == 2:
        start_date = pd.to_datetime(date_range[0])
        end_date = pd.to_datetime(date_range[1])
    else:
        start_date = df_processed_full['Date'].min()
        end_date = df_processed_full['Date'].max()
    
    filtered_df = df_processed_full[
        (df_processed_full['Region'].isin(region_filter)) &
        (df_processed_full['Category'].isin(category_filter)) &
        (df_processed_full['Date'].between(start_date, end_date))
    ]
    
    if filtered_df.empty:
        st.warning("No data available for the selected filters.")
        return
    
    df_processed, kpis, monthly_sales, top_products, region_profit = process_data(filtered_df)
    
    st.title("📈 Sales Performance Dashboard")
    
    _, kpis_cols, _ = st.columns([1, 3, 1])
    with kpis_cols:
        create_kpi_cards(kpis)
    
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
    
    # Summary report
    buffer = io.StringIO()
    buffer.write("Sales Performance Summary\n")
    buffer.write(f"Date Range: {start_date.date()} to {end_date.date()}\n")
    for k, v in kpis.items():
        if isinstance(v, float):
            if 'Sales' in k or 'Profit' in k or 'Value' in k:
                buffer.write(f"{k}: ${v:,.2f}\n")
            elif '%' in k:
                buffer.write(f"{k}: {v}%\n")
            else:
                buffer.write(f"{k}: {v:.2f}\n")
        else:
            buffer.write(f"{k}: {v}\n")
    pdf_str = buffer.getvalue()
    st.download_button("Download Summary Report", pdf_str, "sales_summary.txt", "text/plain")

if __name__ == "__main__":
    main()
