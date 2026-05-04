# Sales Performance Dashboard 🧾

## Overview
Complete Business Intelligence Dashboard implementing:
- **Data Layer**: Sales CSV dataset
- **ETL**: Cleaning, transformation (AOV, margins, grouping)
- **Analysis**: KPIs, trends, top/bottom performers
- **Visualization**: Interactive charts (Plotly), filters, tabs
- **BI Insights**: Auto-generated key findings
- **UI**: Streamlit app with sidebar filters, tabs (Overview, Products, Regions, Time)
- **Outputs**: CSV/PDF downloads

Matches the 9-layer architecture: Data Sources → ETL → Analysis → Viz → BI → UI → Backend → Outputs.

## Quick Start
1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Run the dashboard:
   ```
streamlit run app_fixed.py
   ```
3. Open browser to `http://localhost:8501`

## Features
- **KPI Cards**: Total Sales, Profit, Orders, Margin, AOV
- **Charts**: Line (trends), Bar (top products/regions), Pie (categories), Heatmap, Choropleth map, Scatter
- **Filters**: Date range, Region, Category (interactive)
- **Insights**: Best product, worst region, discount impact
- **Tabs**: Overview, Product Analysis, Region Analysis, Time Analysis
- **Exports**: Filtered data CSV, Summary report

## Data
- `data/sales_data.csv`: 1000+ rows of sales transactions (OrderID, Date, Category, Product, Region, etc.)

## Architecture Flow
```
Raw CSV → ETL (Pandas) → Analysis Engine → Interactive Streamlit Dashboard → Insights & Exports
```

Built for strategic decision-making from raw sales data.


