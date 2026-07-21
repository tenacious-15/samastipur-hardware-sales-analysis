import sys
import os
import time
import importlib

# Ensure current directory is on path
sys.path.append(os.getcwd())

step1 = importlib.import_module("01_data_cleaning")
step2 = importlib.import_module("02_sql_analysis")
step3 = importlib.import_module("03_data_visualization")
step4 = importlib.import_module("04_excel_report_generator")


def main():
    print("==================================================================")
    print(" SAMASTIPUR HARDWARE SHOP SALES ANALYTICS & DATA PIPELINE ")
    print(" Tech Stack: Python (Pandas) + SQL (SQLite) + Matplotlib + Excel ")
    print("==================================================================\n")
    
    start_time = time.time()
    
    # Step 1: Data Cleaning & Database ETL
    step1.clean_data(csv_path="samastipur_hardware_shop_sales.csv", db_path="samastipur_hardware.db")
    print("-" * 66)
    
    # Step 2: SQL Analytical Queries
    step2.run_sql_analysis(db_path="samastipur_hardware.db")
    print("-" * 66)
    
    # Step 3: Data Visualizations
    step3.generate_visualizations(db_path="samastipur_hardware.db", output_dir="output_charts")
    print("-" * 66)
    
    # Step 4: Excel Report Generation
    step4.generate_excel_report(db_path="samastipur_hardware.db", output_excel="Samastipur_Hardware_Sales_Analysis.xlsx")
    print("=" * 66)
    
    elapsed = time.time() - start_time
    print(f"\nSUCCESS: Entire pipeline executed in {elapsed:.2f} seconds!")
    print("Deliverables Generated:")
    print(" 1. SQLite Database: samastipur_hardware.db")
    print(" 2. Cleaned Dataset: cleaned_hardware_sales.csv")
    print(" 3. High-Res PNG Charts: output_charts/ (6 charts)")
    print(" 4. Multi-Tab Excel Workbook: Samastipur_Hardware_Sales_Analysis.xlsx")
    print("==================================================================")

if __name__ == "__main__":
    main()
