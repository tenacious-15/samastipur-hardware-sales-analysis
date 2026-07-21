import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set style
sns.set_theme(style="whitegrid")
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 0.8

def generate_visualizations(db_path="samastipur_hardware.db", output_dir="output_charts"):
    print("[3/4] Generating Matplotlib & Seaborn Visualizations...")
    os.makedirs(output_dir, exist_ok=True)
    conn = sqlite3.connect(db_path)

    # -------------------------------------------------------------
    # 1. Seasonal Demand Heatmap / Bar Chart
    # -------------------------------------------------------------
    df_cat_m = pd.read_sql_query("""
        SELECT Month_Name, Category, SUM(Total_Amount) as Revenue
        FROM sales_transactions
        GROUP BY Month_Name, Category
    """, conn)
    months_order = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    df_cat_m['Month_Name'] = pd.Categorical(df_cat_m['Month_Name'], categories=months_order, ordered=True)
    pivot_cat_m = df_cat_m.pivot(index='Month_Name', columns='Category', values='Revenue').fillna(0) / 1000.0 # in Lakhs/Thousands

    fig, ax = plt.subplots(figsize=(12, 6))
    sns.heatmap(pivot_cat_m, annot=True, fmt=".1f", cmap="YlOrRd", cbar_kws={'label': 'Revenue (₹ Thousands)'}, ax=ax)
    ax.set_title("Samastipur Hardware Shop: Monthly Category Revenue Matrix (₹ Thousands)", fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel("Product Category", fontsize=11, fontweight='bold')
    ax.set_ylabel("Month", fontsize=11, fontweight='bold')
    plt.xticks(rotation=30, ha='right')
    plt.tight_layout()
    chart1_path = os.path.join(output_dir, "01_seasonal_demand_matrix.png")
    plt.savefig(chart1_path, dpi=300)
    plt.close()
    print(f"Saved Chart 1: {chart1_path}")

    # -------------------------------------------------------------
    # 2. Customer Segment Revenue & Ticket Size
    # -------------------------------------------------------------
    df_cust = pd.read_sql_query("""
        SELECT Customer_Type, SUM(Total_Amount)/100000.0 as Revenue_Lakhs, 
               AVG(Total_Amount) as Avg_Ticket
        FROM sales_transactions
        GROUP BY Customer_Type
        ORDER BY Revenue_Lakhs DESC
    """, conn)

    fig, ax1 = plt.subplots(figsize=(10, 5))
    color = '#1f77b4'
    bars = ax1.bar(df_cust['Customer_Type'], df_cust['Revenue_Lakhs'], color='#2b5c8f', width=0.5, label='Revenue (₹ Lakhs)')
    ax1.set_ylabel('Total Revenue (₹ Lakhs)', color='#2b5c8f', fontsize=12, fontweight='bold')
    ax1.tick_params(axis='y', labelcolor='#2b5c8f')
    ax1.set_title("Customer Segment Revenue Contribution & Ticket Size", fontsize=14, fontweight='bold', pad=15)
    
    # Add values on top of bars
    for bar in bars:
        yval = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2.0, yval + 0.1, f"₹{yval:.2f}L", ha='center', va='bottom', fontweight='bold', color='#2b5c8f')

    ax2 = ax1.twinx()
    ax2.plot(df_cust['Customer_Type'], df_cust['Avg_Ticket'], color='#d95f02', marker='o', linewidth=2.5, markersize=8, label='Avg Line Value (₹)')
    ax2.set_ylabel('Avg Line Item Value (₹)', color='#d95f02', fontsize=12, fontweight='bold')
    ax2.tick_params(axis='y', labelcolor='#d95f02')
    ax2.grid(False)

    plt.tight_layout()
    chart2_path = os.path.join(output_dir, "02_customer_segment_revenue.png")
    plt.savefig(chart2_path, dpi=300)
    plt.close()
    print(f"Saved Chart 2: {chart2_path}")

    # -------------------------------------------------------------
    # 3. Area Sales Performance & Credit Share
    # -------------------------------------------------------------
    df_area = pd.read_sql_query("""
        SELECT Area, 
               SUM(Total_Amount)/100000.0 as Total_Rev_Lakhs,
               (SUM(CASE WHEN Payment_Mode = 'Credit (Udhaar)' THEN Total_Amount ELSE 0 END) * 100.0 / SUM(Total_Amount)) as Credit_Pct
        FROM sales_transactions
        GROUP BY Area
        ORDER BY Total_Rev_Lakhs ASC
    """, conn)

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(df_area['Area'], df_area['Total_Rev_Lakhs'], color='#3182bd', height=0.6)
    ax.set_xlabel("Total Sales Revenue (₹ Lakhs)", fontsize=11, fontweight='bold')
    ax.set_title("Area-wise Sales Revenue & Credit (Udhaar) % Breakdown", fontsize=14, fontweight='bold', pad=15)

    for i, bar in enumerate(bars):
        rev = bar.get_width()
        cred_pct = df_area['Credit_Pct'].iloc[i]
        ax.text(rev + 0.1, bar.get_y() + bar.get_height()/2.0, f"₹{rev:.2f}L ({cred_pct:.1f}% Credit)", 
                ha='left', va='center', fontsize=9, fontweight='bold', color='#333333')

    plt.tight_layout()
    chart3_path = os.path.join(output_dir, "03_top_areas_sales_udhaar.png")
    plt.savefig(chart3_path, dpi=300)
    plt.close()
    print(f"Saved Chart 3: {chart3_path}")

    # -------------------------------------------------------------
    # 4. Udhaar Risk Distribution by Customer Type
    # -------------------------------------------------------------
    df_udh = pd.read_sql_query("""
        SELECT Customer_Type, SUM(CASE WHEN Payment_Mode = 'Credit (Udhaar)' THEN Total_Amount ELSE 0 END)/100000.0 as Udhaar_Lakhs
        FROM sales_transactions
        GROUP BY Customer_Type
        ORDER BY Udhaar_Lakhs DESC
    """, conn)

    fig, ax = plt.subplots(figsize=(8, 5))
    colors = ['#e41a1c', '#377eb8', '#4daf4a', '#984ea3', '#ff7f00']
    wedges, texts, autotexts = ax.pie(df_udh['Udhaar_Lakhs'], labels=df_udh['Customer_Type'], autopct='%1.1f%%',
                                  startangle=140, colors=colors, wedgeprops=dict(width=0.4, edgecolor='w'))
    plt.setp(autotexts, size=10, weight="bold")
    ax.set_title("Share of Total Outstanding Udhaar (Credit) by Customer Segment\nTotal Udhaar: ₹14.17 Lakhs", fontsize=13, fontweight='bold', pad=15)
    
    plt.tight_layout()
    chart4_path = os.path.join(output_dir, "04_udhaar_risk_by_customer.png")
    plt.savefig(chart4_path, dpi=300)
    plt.close()
    print(f"Saved Chart 4: {chart4_path}")

    # -------------------------------------------------------------
    # 5. Asian Paints vs Berger Head-to-Head
    # -------------------------------------------------------------
    df_brand = pd.read_sql_query("""
        SELECT True_Brand, Category, SUM(Total_Amount)/100000.0 as Revenue_Lakhs, SUM(Quantity) as Units_Sold
        FROM sales_transactions
        WHERE True_Brand IN ('Asian Paints', 'Berger')
        GROUP BY True_Brand, Category
    """, conn)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    sns.barplot(data=df_brand, x='Category', y='Revenue_Lakhs', hue='True_Brand', palette=['#0055ff', '#ff5500'], ax=ax1)
    ax1.set_title("Revenue (₹ Lakhs): Asian Paints vs Berger", fontsize=12, fontweight='bold')
    ax1.set_ylabel("Revenue (₹ Lakhs)", fontweight='bold')
    ax1.set_xlabel("")
    
    sns.barplot(data=df_brand, x='Category', y='Units_Sold', hue='True_Brand', palette=['#0055ff', '#ff5500'], ax=ax2)
    ax2.set_title("Volume (Units Sold): Asian Paints vs Berger", fontsize=12, fontweight='bold')
    ax2.set_ylabel("Units Sold", fontweight='bold')
    ax2.set_xlabel("")

    plt.suptitle("Brand Showdown: Asian Paints vs Berger (Exterior vs Interior Paints)", fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    chart5_path = os.path.join(output_dir, "05_berger_vs_asian_paints.png")
    plt.savefig(chart5_path, dpi=300)
    plt.close()
    print(f"Saved Chart 5: {chart5_path}")

    # -------------------------------------------------------------
    # 6. Discount Tier Revenue vs Order Quantity Elasticity
    # -------------------------------------------------------------
    df_disc = pd.read_sql_query("""
        SELECT Discount_Pct as Discount, SUM(Total_Amount)/100000.0 as Revenue_Lakhs, AVG(Quantity) as Avg_Qty
        FROM sales_transactions
        GROUP BY Discount_Pct
        ORDER BY Discount_Pct
    """, conn)


    fig, ax1 = plt.subplots(figsize=(8, 5))
    ax1.bar([str(x)+'%' for x in df_disc['Discount']], df_disc['Revenue_Lakhs'], color='#41b6c4', width=0.4, label='Revenue (₹ Lakhs)')
    ax1.set_ylabel('Total Revenue (₹ Lakhs)', color='#253494', fontsize=11, fontweight='bold')
    ax1.set_xlabel('Discount Tier', fontsize=11, fontweight='bold')
    ax1.set_title("Discount Elasticity Analysis: Revenue vs Line Item Quantity", fontsize=13, fontweight='bold', pad=15)

    ax2 = ax1.twinx()
    ax2.plot([str(x)+'%' for x in df_disc['Discount']], df_disc['Avg_Qty'], color='#e31a1c', marker='s', linewidth=2.5, markersize=8, label='Avg Quantity per Item')
    ax2.set_ylabel('Avg Quantity per Item', color='#e31a1c', fontsize=11, fontweight='bold')
    ax2.set_ylim(2.0, 3.5)
    ax2.grid(False)

    plt.tight_layout()
    chart6_path = os.path.join(output_dir, "06_discount_vs_volume_revenue.png")
    plt.savefig(chart6_path, dpi=300)
    plt.close()
    print(f"Saved Chart 6: {chart6_path}")

    conn.close()
    print("All 6 visualization charts generated successfully.")

if __name__ == "__main__":
    generate_visualizations()
