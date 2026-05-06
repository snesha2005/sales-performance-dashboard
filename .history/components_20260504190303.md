# Sales Performance Dashboard Components 📦

## Novelty
Interactive BI dashboard with real-time filtering, drill-down analytics, visual KPIs for retail optimization.

## Required Components (9 Layers)

### 1. Data Source Layer
- `data/sales_data.csv` (1000+ records, 2024 sales: OrderID, Date, Category, Product, Region, Quantity, UnitPrice, DiscountPercent, Sales, Cost, Profit)

### 2. Data Processing (ETL)
- Pandas: Cleaning (dropna, drop_duplicates), transformations (MonthYear, AOV, ProfitMargin)

### 3. Data Analysis Layer
- KPIs: Total Sales/Profit/Orders/Margin/AOV
- Aggregations: Monthly trends, growth %, top products/regions

### 4. Visualization Layer
- **KPI Cards** (Streamlit metric)
- **Charts** (Plotly):
  - Line: Sales trends/growth
  - Bar: Top products/regions
  - Pie: Category distribution
  - Heatmap: Category vs Region profit
  - Choropleth: Region sales map
  - Scatter: Discount vs margin
- **Filters**: Date range, Region, Category (multiselect)

### 5. Business Intelligence Layer
- Auto-insights: Best product, worst region, discount impact
- Empty data handling

### 6. User Interface Layer
- **Streamlit**: Tabs (Overview/Products/Regions/Trends), sidebar filters
- Responsive wide layout

### 7. Backend/Logic Layer
- Cached functions (@st.cache_data)
- Aggregation engines

### 8. Output Layer
- CSV download (filtered data)
- Summary report TXT

### 9. System Files
- `requirements.txt`: pandas streamlit plotly seaborn matplotlib
- `app_fixed.py`: Main dashboard
- `README.md`: Run instructions
- `TODO.md`: Development log

## Run
```
pip install -r requirements.txt
streamlit run app_fixed.py
```

**Tech Stack:** Python, Streamlit, Pandas, Plotly – self-contained, browser-based.
