import os
import sqlite3
import pandas as pd
import numpy as np

def clean_data(csv_path="samastipur_hardware_shop_sales.csv", db_path="samastipur_hardware.db", output_csv="cleaned_hardware_sales.csv"):
    print("[1/4] Starting Data Cleaning and ETL Pipeline...")
    
    # 1. Load Data
    if not os.path.isabs(csv_path):
        csv_path = os.path.join(os.getcwd(), csv_path)
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} records from {csv_path}")
    
    # 2. Date parsing and calendar features
    df['Date'] = pd.to_datetime(df['Date'])
    df['Year'] = df['Date'].dt.year
    df['Month_Num'] = df['Date'].dt.month
    months_order = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    df['Month_Name'] = df['Date'].dt.strftime('%B')
    df['Quarter'] = 'Q' + df['Date'].dt.quarter.astype(str)
    
    # Season Mapping for Bihar / Hardware Trade
    def map_season(month):
        if month in ['June', 'July', 'August', 'September']:
            return 'Monsoon'
        elif month in ['October', 'November', 'December']:
            return 'Festive & Wedding'
        else:
            return 'Pre-Monsoon & Spring'
            
    df['Season'] = df['Month_Name'].apply(map_season)
    
    # 3. Normalize True Brand from Product_Name (resolves billing ERP brand recording error)
    def derive_true_brand(row):
        pname = str(row['Product_Name'])
        brand = str(row['Brand']).strip()
        if pname.startswith('Asian Paints'):
            return 'Asian Paints'
        elif pname.startswith('Berger'):
            return 'Berger'
        elif pname.startswith('Supreme'):
            return 'Supreme'
        elif pname.startswith('Finolex'):
            return 'Finolex'
        elif pname.startswith('Astral'):
            return 'Astral'
        elif pname.startswith('Hindware'):
            return 'Hindware'
        elif pname.startswith('Jaquar'):
            return 'Jaquar'
        elif pname.startswith('JK'):
            return 'JK Cement / Putty'
        elif pname.startswith('Birla'):
            return 'Birla White'
        else:
            return brand

    df['True_Brand'] = df.apply(derive_true_brand, axis=1)
    
    # Clean numerical columns
    df['Quantity'] = df['Quantity'].astype(int)
    df['Unit_Price'] = df['Unit_Price'].round(2)
    df['Discount_%'] = df['Discount_%'].round(2)
    df['Total_Amount'] = df['Total_Amount'].round(2)
    
    # Rename Discount_% to Discount_Pct for clean SQL querying
    df = df.rename(columns={'Discount_%': 'Discount_Pct'})
    
    # Calculated Gross Amount before discount
    df['Gross_Amount'] = (df['Quantity'] * df['Unit_Price']).round(2)
    df['Discount_Amount'] = (df['Gross_Amount'] - df['Total_Amount']).round(2)

    
    # Save Cleaned Data to CSV
    df.to_csv(output_csv, index=False)
    print(f"Cleaned CSV saved to {output_csv}")
    
    # Save to SQLite Database
    conn = sqlite3.connect(db_path)
    # Store with string date for standard SQL queries
    df_db = df.copy()
    df_db['Date'] = df_db['Date'].dt.strftime('%Y-%m-%d')
    df_db.to_sql('sales_transactions', conn, if_exists='replace', index=False)
    
    # Create indexes for optimized SQL querying
    cursor = conn.cursor()
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_date ON sales_transactions(Date)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_category ON sales_transactions(Category)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_cust_type ON sales_transactions(Customer_Type)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_area ON sales_transactions(Area)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_true_brand ON sales_transactions(True_Brand)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_payment_mode ON sales_transactions(Payment_Mode)")
    conn.commit()
    conn.close()
    
    print(f"SQLite Database successfully built at {db_path} with table 'sales_transactions'")

if __name__ == "__main__":
    clean_data()
