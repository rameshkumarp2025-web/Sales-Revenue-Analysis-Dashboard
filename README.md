# Sales & Revenue Analysis Dashboard

A complete beginner-friendly dashboard built with **Python + Streamlit + Plotly**.

## Features
- KPI cards: total revenue, profit, orders, units sold and profit margin
- Monthly revenue and profit trend
- Revenue split by category
- Top 10 products by revenue
- Revenue by region and sales channel
- Interactive filters for date, category, region, channel and product
- Upload CSV or Excel (`.xlsx` / `.xls`) sales files
- Download filtered results as CSV
- Included sample dataset with 1,200 synthetic sales records

## 1. Requirements
- Python 3.9 or newer
- Internet connection for installing packages the first time

## 2. Run on Windows
Open Command Prompt inside this project folder and run:

```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## 3. Run on macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The dashboard opens in your browser. If it does not open automatically, visit:
`http://localhost:8501`

## 4. Use your own data
Use the **Upload sales data** control in the left sidebar. CSV and Excel files are supported.

Required columns:
- `Order_Date` — date such as `2025-01-31`
- `Product` — product name
- `Category` — product category
- `Quantity` — number of units
- `Revenue` — sales amount

Optional columns:
- `Cost`, `Profit`, `Order_ID`, `Region`, `Sales_Channel`, `Sales_Rep`

If `Profit` is not provided, the app calculates it as `Revenue - Cost`. If `Cost` is also missing, it defaults to zero, so profit will equal revenue. For meaningful profit analysis, provide cost data.

## 5. Project structure
```text
sales_revenue_dashboard/
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── sample_sales_data.csv
```

## 6. Important note
The sample data is generated for demonstration and is not actual company sales data. Dashboard values will change when you upload your own file.
