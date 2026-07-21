# 📊 Samastipur Hardware Shop - Sales & Inventory Analytics Pipeline

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.3-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Seaborn-11557c?style=for-the-badge)
![Excel](https://img.shields.io/badge/Excel-Openpyxl-217346?style=for-the-badge&logo=microsoft-excel&logoColor=white)

An end-to-end Data Engineering and Business Analytics project built for a tier-2 city hardware retail business in **Samastipur, Bihar**. The project addresses real-world inventory stockouts during peak seasons, off-season dead stock, credit (Udhaar) cash flow vulnerabilities, brand profit realization (Asian Paints vs. Berger), and discount margin leakage.

---

## 🏬 Real Business Context

Hardware shops face two critical inventory failures:
1. **Stockouts**: Peak demand season mein stock khatam hone se customers competitor ke paas chale jaate hain.
2. **Dead Stock**: Off-season mein excess inventory hold karne se Working Capital block hota hai.

This pipeline automates **ETL**, **SQL Database Management**, **Data Analytics**, **Data Visualization**, and **Excel Reporting** to solve these problems.

---

## 🛠️ Tech Stack & Architecture

```
samastipur_hardware_shop_sales.csv (Raw Data)
       │
       ▼
[01_data_cleaning.py] ──► Pandas ETL & True Brand Normalization ──► samastipur_hardware.db (SQLite DB)
       │
       ├─► [02_sql_analysis.py] ────────► SQL Queries for 6 Business Questions
       ├─► [03_data_visualization.py] ──► Matplotlib & Seaborn Chart Figures (PNG)
       └─► [04_excel_report_generator.py] ► Openpyxl Multi-Tab Formatted Excel Workbook
```

---

## 📈 Key Business Questions & Analytical Findings

### 1. Seasonal Demand Forecasting (Preventing Stockout & Dead Stock)
- **Monsoon (June – Sept)**: Pipe & Fittings demand peaks dramatically (**952 units in June**, **911 in July**, **872 in Aug**). Revenue averages ~₹1.65 Lakhs/month. Electrical items peak in August (₹1.10L).
- **Pre-Monsoon (Jan – May)**: Exterior paints peak in Feb (₹1.79L) for pre-rain wall repairs. Sanitaryware peaks in Jan (₹5.62L).
- **Festive & Wedding Season (Oct – Dec)**: Interior paints (Royal/Silk/Putty) and building materials spike for home renovations before Chhath Puja/Diwali.

### 2. Customer Segment Revenue Contribution
- **Retail Customers**: Drive **52.38%** of total turnover (**₹50.63 Lakhs** across 1,935 invoices).
- **Contractors**: Drive **20.49%** (**₹19.80 Lakhs**).
- **Dealers / Resellers**: Drive **12.32%** (**₹11.91 Lakhs**).

### 3. Geographic Sales & Expansion Focus
- Top Sales Areas: **Mahatma Gandhi Road** (₹10.53L, 10.90%), **Pusa Road** (₹10.49L, 10.85%), and **Kalyanpur** (₹10.20L, 10.56%).
- **Expansion Focus**: Push cash sales in low-credit-risk areas (**MG Road** & **Vidyapati Nagar** ~11% credit).

### 4. Credit (Udhaar) Risk & Cash Flow Vulnerability
- Overall Udhaar is **14.66%** of total sales (**₹14.17 Lakhs**).
- **Dealer / Resellers** have highest segment credit ratio (**18.27%**).
- **High Risk Areas**: **Dalsinghsarai** (19.74% credit) and **Rosera Road** (17.35% credit).
- **Retail Udhaar Risk**: Retail customers account for **49.78% (₹7.05 Lakhs)** of all outstanding shop credit!

### 5. Brand Showdown: Berger vs Asian Paints
- **Asian Paints**: Fast-moving volume leader (**3,502 units** vs 3,106 units Berger) dominating Interior Paints & Wall Putty.
- **Berger**: Higher revenue (**₹12.67 Lakhs**) & higher average unit realization (**₹411.35/unit** vs ₹361.28) driven by premium exterior coatings (WeatherCoat All Guard).

### 6. Discount Elasticity & Margin Impact
- Higher discounts (5% and 10%) **do NOT increase purchase volume** (average units per line stay flat at ~2.6–2.7 units across all discount tiers). Unearned discounts erode shop profit margins.

---

## 📁 Repository Structure

```
├── 01_data_cleaning.py          # Pandas ETL & SQLite Database Creation
├── 02_sql_analysis.py           # SQL Analytical Queries for 6 Business Questions
├── 03_data_visualization.py    # Matplotlib & Seaborn Chart Generator
├── 04_excel_report_generator.py # Openpyxl Multi-Tab Excel Workbook Generator
├── run_full_pipeline.py         # Master Orchestrator Script
├── samastipur_hardware_shop_sales.csv # Raw Sales Dataset
├── cleaned_hardware_sales.csv   # Cleaned Dataset Output
├── samastipur_hardware.db       # Relational SQLite Database
├── Samastipur_Hardware_Sales_Analysis.xlsx # Formatted 6-Tab Excel Workbook
└── output_charts/               # High-Resolution PNG Figures
    ├── 01_seasonal_demand_matrix.png
    ├── 02_customer_segment_revenue.png
    ├── 03_top_areas_sales_udhaar.png
    ├── 04_udhaar_risk_by_customer.png
    ├── 05_berger_vs_asian_paints.png
    └── 06_discount_vs_volume_revenue.png
```

---

## ⚡ How to Run the Pipeline

1. **Clone the repository**:
   ```bash
   git clone https://github.com/tenacious-15/samastipur-hardware-sales-analysis.git
   cd samastipur-hardware-sales-analysis
   ```

2. **Install dependencies**:
   ```bash
   pip install pandas matplotlib seaborn openpyxl
   ```

3. **Execute full analytics pipeline**:
   ```bash
   python run_full_pipeline.py
   ```

---

## 📊 Sample Visualizations

| Monthly Demand Matrix | Customer Segment Revenue |
| :---: | :---: |
| ![Seasonal Matrix](output_charts/01_seasonal_demand_matrix.png) | ![Customer Segment](output_charts/02_customer_segment_revenue.png) |

| Brand Showdown | Discount Elasticity |
| :---: | :---: |
| ![Brand Showdown](output_charts/05_berger_vs_asian_paints.png) | ![Discount Elasticity](output_charts/06_discount_vs_volume_revenue.png) |
