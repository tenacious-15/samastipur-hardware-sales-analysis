import sqlite3
import pandas as pd
import json

def run_sql_analysis(db_path="samastipur_hardware.db"):
    print("[2/4] Executing SQL Analytical Queries on SQLite Database...")
    conn = sqlite3.connect(db_path)
    
    results = {}
    
    # -------------------------------------------------------------
    # Question 1: Seasonal Demand & Product/Category Sales per Month
    # -------------------------------------------------------------
    sql_q1 = """
    SELECT 
        Month_Num,
        Month_Name,
        Category,
        ROUND(SUM(Total_Amount), 2) AS Category_Revenue,
        SUM(Quantity) AS Category_Quantity,
        COUNT(DISTINCT Invoice_ID) AS Invoices
    FROM sales_transactions
    GROUP BY Month_Num, Month_Name, Category
    ORDER BY Month_Num, Category_Revenue DESC;
    """
    df_q1 = pd.read_sql_query(sql_q1, conn)
    results['q1_monthly_category'] = df_q1
    
    sql_q1_top = """
    WITH MonthlyCategoryRank AS (
        SELECT 
            Month_Num,
            Month_Name,
            Category,
            ROUND(SUM(Total_Amount), 2) as Category_Revenue,
            SUM(Quantity) as Category_Quantity,
            RANK() OVER (PARTITION BY Month_Num ORDER BY SUM(Total_Amount) DESC) as Rank
        FROM sales_transactions
        GROUP BY Month_Num, Month_Name, Category
    )
    SELECT Month_Num, Month_Name, Category AS Top_Category, Category_Revenue, Category_Quantity
    FROM MonthlyCategoryRank
    WHERE Rank = 1
    ORDER BY Month_Num;
    """
    df_q1_top = pd.read_sql_query(sql_q1_top, conn)
    results['q1_top_category_per_month'] = df_q1_top

    # -------------------------------------------------------------
    # Question 2: Customer Segment Revenue & Average Ticket Size
    # -------------------------------------------------------------
    sql_q2 = """
    SELECT 
        Customer_Type,
        ROUND(SUM(Total_Amount), 2) AS Total_Revenue,
        ROUND((SUM(Total_Amount) * 100.0 / (SELECT SUM(Total_Amount) FROM sales_transactions)), 2) AS Revenue_Share_Pct,
        COUNT(DISTINCT Invoice_ID) AS Total_Invoices,
        SUM(Quantity) AS Total_Quantity_Purchased,
        ROUND(AVG(Total_Amount), 2) AS Avg_Line_Item_Value,
        ROUND(SUM(Total_Amount) / COUNT(DISTINCT Invoice_ID), 2) AS Avg_Ticket_Size
    FROM sales_transactions
    GROUP BY Customer_Type
    ORDER BY Total_Revenue DESC;
    """
    df_q2 = pd.read_sql_query(sql_q2, conn)
    results['q2_customer_segments'] = df_q2

    # -------------------------------------------------------------
    # Question 3: Area Sales Performance & Geographic Expansion Focus
    # -------------------------------------------------------------
    sql_q3 = """
    SELECT 
        Area,
        ROUND(SUM(Total_Amount), 2) AS Total_Revenue,
        ROUND((SUM(Total_Amount) * 100.0 / (SELECT SUM(Total_Amount) FROM sales_transactions)), 2) AS Revenue_Share_Pct,
        COUNT(DISTINCT Invoice_ID) AS Total_Invoices,
        ROUND(SUM(CASE WHEN Payment_Mode = 'Credit (Udhaar)' THEN Total_Amount ELSE 0 END), 2) AS Credit_Revenue,
        ROUND((SUM(CASE WHEN Payment_Mode = 'Credit (Udhaar)' THEN Total_Amount ELSE 0 END) * 100.0 / SUM(Total_Amount)), 2) AS Credit_Pct
    FROM sales_transactions
    GROUP BY Area
    ORDER BY Total_Revenue DESC;
    """
    df_q3 = pd.read_sql_query(sql_q3, conn)
    results['q3_area_performance'] = df_q3

    # -------------------------------------------------------------
    # Question 4: Payment Mode & Credit (Udhaar) Risk Analysis
    # -------------------------------------------------------------
    sql_q4_pm = """
    SELECT 
        Payment_Mode,
        ROUND(SUM(Total_Amount), 2) AS Total_Revenue,
        ROUND((SUM(Total_Amount) * 100.0 / (SELECT SUM(Total_Amount) FROM sales_transactions)), 2) AS Share_Pct,
        COUNT(DISTINCT Invoice_ID) AS Total_Invoices,
        COUNT(*) AS Total_Line_Items
    FROM sales_transactions
    GROUP BY Payment_Mode
    ORDER BY Total_Revenue DESC;
    """
    df_q4_pm = pd.read_sql_query(sql_q4_pm, conn)
    results['q4_payment_modes'] = df_q4_pm

    sql_q4_cust_credit = """
    SELECT 
        Customer_Type,
        ROUND(SUM(Total_Amount), 2) AS Total_Segment_Revenue,
        ROUND(SUM(CASE WHEN Payment_Mode = 'Credit (Udhaar)' THEN Total_Amount ELSE 0 END), 2) AS Credit_Revenue,
        ROUND((SUM(CASE WHEN Payment_Mode = 'Credit (Udhaar)' THEN Total_Amount ELSE 0 END) * 100.0 / SUM(Total_Amount)), 2) AS Segment_Credit_Pct,
        ROUND((SUM(CASE WHEN Payment_Mode = 'Credit (Udhaar)' THEN Total_Amount ELSE 0 END) * 100.0 / 
               (SELECT SUM(Total_Amount) FROM sales_transactions WHERE Payment_Mode = 'Credit (Udhaar)')), 2) AS Contribution_To_Total_Udhaar_Pct
    FROM sales_transactions
    GROUP BY Customer_Type
    ORDER BY Credit_Revenue DESC;
    """
    df_q4_cust_credit = pd.read_sql_query(sql_q4_cust_credit, conn)
    results['q4_udhaar_by_customer_type'] = df_q4_cust_credit

    # -------------------------------------------------------------
    # Question 5: Berger vs Asian Paints Head-to-Head Comparison
    # -------------------------------------------------------------
    sql_q5_true_brand = """
    SELECT 
        True_Brand AS Brand_Name,
        ROUND(SUM(Total_Amount), 2) AS Total_Revenue,
        SUM(Quantity) AS Total_Quantity_Units,
        COUNT(*) AS Total_Line_Items,
        ROUND(AVG(Unit_Price), 2) AS Avg_Unit_Price,
        ROUND(AVG(Discount_Pct), 2) AS Avg_Discount_Pct
    FROM sales_transactions
    WHERE True_Brand IN ('Asian Paints', 'Berger')
    GROUP BY True_Brand
    ORDER BY Total_Revenue DESC;
    """
    df_q5_true_brand = pd.read_sql_query(sql_q5_true_brand, conn)
    results['q5_brand_summary'] = df_q5_true_brand

    sql_q5_categories = """
    SELECT 
        True_Brand AS Brand_Name,
        Category,
        ROUND(SUM(Total_Amount), 2) AS Total_Revenue,
        SUM(Quantity) AS Total_Quantity_Units,
        ROUND(AVG(Unit_Price), 2) AS Avg_Unit_Price
    FROM sales_transactions
    WHERE True_Brand IN ('Asian Paints', 'Berger')
    GROUP BY True_Brand, Category
    ORDER BY Category, Total_Revenue DESC;
    """
    df_q5_categories = pd.read_sql_query(sql_q5_categories, conn)
    results['q5_brand_categories'] = df_q5_categories

    # -------------------------------------------------------------
    # Question 6: Discount Impact on Sales Volume and Revenue
    # -------------------------------------------------------------
    sql_q6 = """
    SELECT 
        Discount_Pct AS Discount_Tier,
        COUNT(*) AS Line_Items_Count,
        ROUND(SUM(Total_Amount), 2) AS Total_Revenue,
        ROUND((SUM(Total_Amount) * 100.0 / (SELECT SUM(Total_Amount) FROM sales_transactions)), 2) AS Revenue_Share_Pct,
        SUM(Quantity) AS Total_Quantity_Sold,
        ROUND(AVG(Quantity), 2) AS Avg_Qty_Per_Item,
        ROUND(AVG(Unit_Price), 2) AS Avg_Item_Price
    FROM sales_transactions
    GROUP BY Discount_Pct
    ORDER BY Discount_Pct ASC;
    """
    df_q6 = pd.read_sql_query(sql_q6, conn)
    results['q6_discount_impact'] = df_q6


    conn.close()
    print("SQL Analytical Queries executed successfully.")
    return results

if __name__ == "__main__":
    res = run_sql_analysis()
    for k, v in res.items():
        print(f"\n--- {k.upper()} ---")
        print(v.to_string())
