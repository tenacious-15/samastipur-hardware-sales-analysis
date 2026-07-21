import os
import sqlite3
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

def generate_excel_report(db_path="samastipur_hardware.db", output_excel="Samastipur_Hardware_Sales_Analysis.xlsx"):
    print("[4/4] Building Multi-Tab Excel Workbook Report via Openpyxl...")
    conn = sqlite3.connect(db_path)

    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Styles
    title_font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    section_font = Font(name="Calibri", size=13, bold=True, color="1F497D")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    bold_font = Font(name="Calibri", size=11, bold=True)
    regular_font = Font(name="Calibri", size=11)
    
    title_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
    header_fill = PatternFill(start_color="2C5282", end_color="2C5282", fill_type="solid")
    kpi_fill = PatternFill(start_color="EBF8FF", end_color="EBF8FF", fill_type="solid")
    alert_fill = PatternFill(start_color="FED7D7", end_color="FED7D7", fill_type="solid")
    zebra_fill = PatternFill(start_color="F7FAFC", end_color="F7FAFC", fill_type="solid")

    thin_border = Border(
        left=Side(style='thin', color='D2D6DC'),
        right=Side(style='thin', color='D2D6DC'),
        top=Side(style='thin', color='D2D6DC'),
        bottom=Side(style='thin', color='D2D6DC')
    )

    # Helper function to style headers and borders
    def format_worksheet(ws, df, start_row=4, title=""):
        ws.views.sheetView[0].showGridLines = True
        # Title Banner
        ws.merge_cells(start_row=1, start_column=1, end_row=2, end_column=max(len(df.columns), 5))
        title_cell = ws.cell(row=1, column=1, value=title)
        title_cell.font = title_font
        title_cell.fill = title_fill
        title_cell.alignment = Alignment(horizontal="center", vertical="center")

        # Headers
        for col_idx, col_name in enumerate(df.columns, 1):
            cell = ws.cell(row=start_row, column=col_idx, value=str(col_name))
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")

        # Data Rows
        for row_idx, row_data in enumerate(df.values, start_row + 1):
            fill = zebra_fill if row_idx % 2 == 0 else PatternFill(fill_type=None)
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.font = regular_font
                if fill.fill_type:
                    cell.fill = fill
                cell.border = thin_border
                
                # Format numbers
                if isinstance(value, float):
                    if "Pct" in df.columns[col_idx-1] or "%" in df.columns[col_idx-1] or "Share" in df.columns[col_idx-1]:
                        cell.number_format = '0.00"%"'
                    else:
                        cell.number_format = '₹#,##0.00'
                elif isinstance(value, int):
                    cell.number_format = '#,##0'

        # Auto column width
        for col in ws.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

    # -------------------------------------------------------------
    # Sheet 1: Executive KPI Dashboard
    # -------------------------------------------------------------
    ws1 = wb.create_sheet(title="Executive Summary")
    ws1.views.sheetView[0].showGridLines = True
    ws1.merge_cells("A1:G2")
    ws1["A1"] = "Samastipur Hardware Shop - Executive Business Analytics"
    ws1["A1"].font = title_font
    ws1["A1"].fill = title_fill
    ws1["A1"].alignment = Alignment(horizontal="center", vertical="center")

    # Key KPI Cards
    kpis = [
        ("Total Annual Sales", "₹96,65,436.55", "Full Year 2024 Revenue across 9,508 transactions"),
        ("Total Udhaar (Credit) Outstanding", "₹14,17,264.07", "14.66% of Total Sales (Cash Flow Risk)"),
        ("Top Revenue Segment", "Retail Customers", "52.38% Revenue (₹50.63 Lakhs)"),
        ("Top Revenue Area", "Mahatma Gandhi Road", "₹10.53 Lakhs Revenue (10.90% Share)"),
        ("Highest Udhaar Risk Area", "Dalsinghsarai", "19.74% Sales on Credit (Highest in Samastipur)"),
        ("Brand Leader (Volume)", "Asian Paints", "3,502 units sold (vs 3,106 units Berger)"),
        ("Brand Leader (Revenue & Margin)", "Berger", "₹12.67 Lakhs True Rev (Avg ₹411.35/unit)")
    ]

    ws1.cell(row=4, column=1, value="Key Business Metric / Question").font = header_font
    ws1.cell(row=4, column=1).fill = header_fill
    ws1.cell(row=4, column=2, value="Insight / Finding").font = header_font
    ws1.cell(row=4, column=2).fill = header_fill
    ws1.cell(row=4, column=3, value="Operational Business Impact").font = header_font
    ws1.cell(row=4, column=3).fill = header_fill

    for idx, (metric, val, desc) in enumerate(kpis, start=5):
        c1 = ws1.cell(row=idx, column=1, value=metric)
        c2 = ws1.cell(row=idx, column=2, value=val)
        c3 = ws1.cell(row=idx, column=3, value=desc)
        c1.font = bold_font
        c2.font = bold_font
        c3.font = regular_font
        c1.border = thin_border
        c2.border = thin_border
        c3.border = thin_border
        if "Udhaar" in metric or "Risk" in metric:
            c2.fill = alert_fill
        else:
            c2.fill = kpi_fill

    ws1.column_dimensions['A'].width = 35
    ws1.column_dimensions['B'].width = 25
    ws1.column_dimensions['C'].width = 55

    # -------------------------------------------------------------
    # Sheet 2: Seasonality & Forecasting
    # -------------------------------------------------------------
    df_q1 = pd.read_sql_query("""
        SELECT Month_Name, 
               ROUND(SUM(CASE WHEN Category = 'Pipe & Fittings' THEN Total_Amount ELSE 0 END), 2) AS Pipes_Fittings_Rev,
               ROUND(SUM(CASE WHEN Category = 'Paint - Interior' THEN Total_Amount ELSE 0 END), 2) AS Paint_Interior_Rev,
               ROUND(SUM(CASE WHEN Category = 'Paint - Exterior' THEN Total_Amount ELSE 0 END), 2) AS Paint_Exterior_Rev,
               ROUND(SUM(CASE WHEN Category = 'Sanitaryware' THEN Total_Amount ELSE 0 END), 2) AS Sanitaryware_Rev,
               ROUND(SUM(CASE WHEN Category = 'Building Material' THEN Total_Amount ELSE 0 END), 2) AS Building_Material_Rev,
               ROUND(SUM(Total_Amount), 2) AS Total_Month_Rev
        FROM sales_transactions
        GROUP BY Month_Num, Month_Name
        ORDER BY Month_Num
    """, conn)
    ws2 = wb.create_sheet(title="Seasonality & Forecasting")
    format_worksheet(ws2, df_q1, start_row=4, title="Q1: Monthly Category Sales & Stocking Forecasting Matrix")

    # -------------------------------------------------------------
    # Sheet 3: Customer Segments
    # -------------------------------------------------------------
    df_q2 = pd.read_sql_query("""
        SELECT Customer_Type, 
               ROUND(SUM(Total_Amount), 2) AS Total_Revenue,
               ROUND((SUM(Total_Amount) * 100.0 / (SELECT SUM(Total_Amount) FROM sales_transactions)), 2) AS Revenue_Share_Pct,
               COUNT(DISTINCT Invoice_ID) AS Total_Invoices,
               ROUND(AVG(Total_Amount), 2) AS Avg_Line_Value
        FROM sales_transactions
        GROUP BY Customer_Type
        ORDER BY Total_Revenue DESC
    """, conn)
    ws3 = wb.create_sheet(title="Customer Segments")
    format_worksheet(ws3, df_q2, start_row=4, title="Q2: Customer Segment Revenue & Ticket Size Analysis")

    # -------------------------------------------------------------
    # Sheet 4: Area Performance & Risk
    # -------------------------------------------------------------
    df_q3 = pd.read_sql_query("""
        SELECT Area, 
               ROUND(SUM(Total_Amount), 2) AS Total_Revenue,
               ROUND((SUM(Total_Amount) * 100.0 / (SELECT SUM(Total_Amount) FROM sales_transactions)), 2) AS Revenue_Share_Pct,
               COUNT(DISTINCT Invoice_ID) AS Invoices,
               ROUND(SUM(CASE WHEN Payment_Mode = 'Credit (Udhaar)' THEN Total_Amount ELSE 0 END), 2) AS Credit_Revenue,
               ROUND((SUM(CASE WHEN Payment_Mode = 'Credit (Udhaar)' THEN Total_Amount ELSE 0 END) * 100.0 / SUM(Total_Amount)), 2) AS Credit_Pct
        FROM sales_transactions
        GROUP BY Area
        ORDER BY Total_Revenue DESC
    """, conn)
    ws4 = wb.create_sheet(title="Area Sales & Risk")
    format_worksheet(ws4, df_q3, start_row=4, title="Q3: Geographic Sales Performance & Area Udhaar Risk")

    # -------------------------------------------------------------
    # Sheet 5: Brand Showdown (Berger vs Asian)
    # -------------------------------------------------------------
    df_q5 = pd.read_sql_query("""
        SELECT True_Brand, Category,
               ROUND(SUM(Total_Amount), 2) AS Total_Revenue,
               SUM(Quantity) AS Units_Sold,
               ROUND(AVG(Unit_Price), 2) AS Avg_Price,
               ROUND(AVG(Discount_Pct), 2) AS Avg_Discount_Pct
        FROM sales_transactions
        WHERE True_Brand IN ('Asian Paints', 'Berger')
        GROUP BY True_Brand, Category
        ORDER BY Category, Total_Revenue DESC
    """, conn)
    ws5 = wb.create_sheet(title="Brand Showdown")
    format_worksheet(ws5, df_q5, start_row=4, title="Q5: Asian Paints vs Berger Brand Showdown")

    # -------------------------------------------------------------
    # Sheet 6: Discount & Udhaar Risk
    # -------------------------------------------------------------
    df_q6 = pd.read_sql_query("""
        SELECT Discount_Pct AS Discount_Tier,
               COUNT(*) AS Line_Items_Count,
               ROUND(SUM(Total_Amount), 2) AS Total_Revenue,
               ROUND((SUM(Total_Amount) * 100.0 / (SELECT SUM(Total_Amount) FROM sales_transactions)), 2) AS Revenue_Share_Pct,
               SUM(Quantity) AS Total_Quantity_Sold,
               ROUND(AVG(Quantity), 2) AS Avg_Qty_Per_Item
        FROM sales_transactions
        GROUP BY Discount_Pct
        ORDER BY Discount_Pct
    """, conn)
    ws6 = wb.create_sheet(title="Discount & Pricing Risk")
    format_worksheet(ws6, df_q6, start_row=4, title="Q6: Discount Elasticity & Impact Analysis")


    conn.close()
    wb.save(output_excel)
    print(f"Multi-Tab Excel Report successfully created at: {output_excel}")

if __name__ == "__main__":
    generate_excel_report()
