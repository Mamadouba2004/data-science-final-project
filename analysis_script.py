"""
CSC 245 Final Project: Supply Chain Resilience and Retail Logistics
Author: Mamadou Ba
Datasets: Retail Store Sales (Synthetic), US Supply Chain Risk (Synthetic)

Combined Fixes:
1. Realistic Prices (Electronics > Food)
2. 0% Total Spent Error (Recalculation Strategy)
3. Blue/Red Pareto Chart
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings
from sklearn.ensemble import IsolationForest

warnings.filterwarnings('ignore')
plt.style.use('seaborn-v0_8-whitegrid')

# Configuration
DATA_DIR = 'data'
OUTPUT_DIR = 'outputs'
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

# Color palette
COLORS = {
    'primary': '#2C3E50',
    'secondary': '#E74C3C',
    'accent': '#3498DB',
    'success': '#27AE60',
    'warning': '#F39C12',
    'danger': '#C0392B'
}

def create_sample_dirty_data(n_rows=10000):
    """Generate sample dirty retail data with REALISTIC price weights."""
    print("  Generating Retail Transactions...")
    np.random.seed(42)
    
    categories = ['Electronics', 'Clothing', 'Food', 'Home & Garden', 'Sports', 'Beauty']
    items = {
        'Electronics': ['Laptop', 'Phone', 'Headphones', 'Tablet', 'Camera'],
        'Clothing': ['Shirt', 'Pants', 'Jacket', 'Shoes', 'Hat'],
        'Food': ['Milk', 'Bread', 'Eggs', 'Cheese', 'Juice'],
        'Home & Garden': ['Lamp', 'Rug', 'Plant', 'Chair', 'Table'],
        'Sports': ['Ball', 'Racket', 'Weights', 'Mat', 'Gloves'],
        'Beauty': ['Lotion', 'Shampoo', 'Perfume', 'Makeup', 'Cream']
    }
    
    # REALISTIC PRICE RANGES
    price_ranges = {
        'Electronics': (300, 2000),   
        'Clothing': (20, 150),        
        'Home & Garden': (50, 400),   
        'Sports': (15, 100),          
        'Beauty': (10, 80),           
        'Food': (2, 20)               
    }
    
    payment_methods = ['Credit Card', 'Debit Card', 'Cash', 'Mobile Payment']
    data = []
    start_date = pd.Timestamp('2023-01-01')
    
    for i in range(n_rows):
        # Weights favor Clothing/Food quantity, but Electronics has high price
        cat = np.random.choice(categories, p=[0.15, 0.25, 0.2, 0.15, 0.15, 0.1])
        item = np.random.choice(items[cat])
        qty = np.random.randint(1, 10)
        
        low, high = price_ranges[cat]
        price = round(np.random.uniform(low, high), 2)
        
        date_offset = np.random.randint(0, 365)
        txn_date = start_date + pd.Timedelta(days=date_offset)
        
        data.append({
            'Transaction_ID': f'TXN{i+1:06d}',
            'Transaction_Date': txn_date,
            'Customer_ID': f'CUST{np.random.randint(1, 500):04d}',
            'Category': cat,
            'Item': item,
            'Quantity': qty,
            'Price_Per_Unit': price,
            'Total_Spent': round(qty * price, 2),
            'Payment_Method': np.random.choice(payment_methods),
            'Location': np.random.choice(['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix'])
        })
    
    df = pd.DataFrame(data)
    
    # Introduce Dirty Data
    for col in ['Item', 'Category', 'Price_Per_Unit', 'Payment_Method']:
        mask = np.random.random(n_rows) < 0.08
        df.loc[mask, col] = np.nan
    
    for col in ['Quantity', 'Total_Spent']:
        mask = np.random.random(n_rows) < 0.05
        df.loc[mask, col] = np.random.choice(['ERROR', 'UNKNOWN', None])
        
    mask = np.random.random(n_rows) < 0.02
    df.loc[mask, 'Quantity'] = -np.random.randint(1, 5, mask.sum())
    
    return df

def create_supply_chain_data():
    """Generate matching supply chain risk data."""
    print("  Generating Supply Chain Risk Data...")
    dates = pd.date_range(start='2023-01-01', end='2023-12-31')
    risk_data = []
    for date in dates:
        base_risk = 60 if date.month >= 10 else 30
        risk_score = min(100, max(0, np.random.normal(base_risk, 15)))
        risk_data.append({
            'Date': date,
            'Supply_Chain_Risk_Index': round(risk_score, 1),
            'Avg_Supplier_Delay_Days': int(max(0, np.random.normal(risk_score / 10, 2)))
        })
    return pd.DataFrame(risk_data)

def assess_data_quality(df):
    """Calculate error percentage per column."""
    report = []
    for col in df.columns:
        total = len(df)
        missing = df[col].isna().sum()
        error_count = 0
        if df[col].dtype == 'object':
            error_count = df[col].astype(str).str.upper().str.contains('ERROR|UNKNOWN', na=False).sum()
        
        negative_count = 0
        if col in ['Quantity', 'Total_Spent']:
             is_numeric = pd.to_numeric(df[col], errors='coerce').notna()
             negative_count = (pd.to_numeric(df[col], errors='coerce') < 0).sum()

        report.append({
            'Column': col,
            'Problematic_Pct': round((missing + error_count + negative_count) / total * 100, 2)
        })
    return pd.DataFrame(report)

def standardize_payment_method(value):
    if pd.isna(value): return np.nan
    mapping = {'cc': 'Credit Card', 'credit': 'Credit Card', 'cash': 'Cash'}
    return mapping.get(str(value).lower(), value)

# --- VISUALIZATION FUNCTIONS ---

def plot_quality_comparison(initial_q, final_q):
    print("\n📊 GENERATING QUALITY COMPARISON CHART")
    # Merge reports
    merged = pd.merge(initial_q, final_q, on='Column', suffixes=('_Before', '_After'))
    merged = merged[merged['Problematic_Pct_Before'] > 0]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(len(merged))
    width = 0.35
    
    # QUALITY CHART
    rects1 = ax.bar(x - width/2, merged['Problematic_Pct_Before'], width, label='Before', color=COLORS['danger'])
    rects2 = ax.bar(x + width/2, merged['Problematic_Pct_After'], width, label='After', color=COLORS['success'])
    
    ax.set_ylabel('Error Rate (%)')
    ax.set_title('Data Quality Improvement by Column', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(merged['Column'], rotation=45)
    ax.legend()
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/data_quality_comparison.png', dpi=300)
    print(f"  ✓ Saved {OUTPUT_DIR}/data_quality_comparison.png")
    plt.close()
    
    # PARETO CHART (Updated: Bright Blue & Red)
    if os.path.exists(f'{OUTPUT_DIR}/cleaned_retail_data.csv'):
        df = pd.read_csv(f'{OUTPUT_DIR}/cleaned_retail_data.csv')
        
        cat_rev = df.groupby('Category')['Total_Spent'].sum().sort_values(ascending=False)
        cum_pct = (cat_rev / cat_rev.sum() * 100).cumsum()
        
        fig, ax1 = plt.subplots(figsize=(10, 6))
        
        # Bar Chart (Revenue) -> BRIGHT BLUE
        ax1.bar(cat_rev.index, cat_rev.values, color='#3498DB', alpha=0.9, label='Revenue')
        ax1.set_ylabel('Revenue ($)', color='#2980B9', fontweight='bold')
        ax1.tick_params(axis='y', labelcolor='#2980B9')
        ax1.set_xticklabels(cat_rev.index, rotation=45)
        
        # Line Chart (Cumulative %) -> RED
        ax2 = ax1.twinx()
        ax2.plot(cat_rev.index, cum_pct.values, color='#C0392B', marker='o', linewidth=2, label='Cumulative %')
        ax2.set_ylabel('Cumulative %', color='#C0392B', fontweight='bold')
        ax2.tick_params(axis='y', labelcolor='#C0392B')
        ax2.set_ylim(0, 110)
        
        ax2.axhline(y=80, color='black', linestyle='--', alpha=0.5)
        ax2.text(len(cat_rev)-1, 82, '80% Cutoff', color='black', ha='right', fontweight='bold')
        
        plt.title('Pareto Analysis: Revenue Drivers (80/20 Rule)', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(f'{OUTPUT_DIR}/pareto_chart.png', dpi=300)
        print(f"  ✓ Saved {OUTPUT_DIR}/pareto_chart.png (Blue/Red Style)")
        plt.close()

def perform_ml_anomaly_detection(df):
    print("\n🤖 RUNNING ML ANOMALY DETECTION (ISOLATION FOREST)")
    features = ['Price_Per_Unit', 'Quantity', 'Total_Spent']
    X = df[features].dropna()
    
    if len(X) > 0:
        clf = IsolationForest(contamination=0.05, random_state=42)
        df.loc[X.index, 'ML_Anomaly_Score'] = clf.fit_predict(X)
        anomalies = df[df['ML_Anomaly_Score'] == -1]
        print(f"✓ ML Model detected {len(anomalies)} statistical anomalies")
        
        plt.figure(figsize=(10, 6))
        sns.scatterplot(data=df.dropna(subset=['Total_Spent']), x='Quantity', y='Total_Spent', 
                        hue='ML_Anomaly_Score', palette={1: COLORS['primary'], -1: COLORS['danger']}, alpha=0.6)
        plt.title('ML Anomaly Detection: Outliers in Quantity vs Spend')
        plt.savefig(f'{OUTPUT_DIR}/ml_anomalies.png', dpi=300)
        print(f"  ✓ Saved {OUTPUT_DIR}/ml_anomalies.png")
        plt.close()
    return df

def compare_forecasts(df_raw, df_clean):
    print("\n📈 COMPARING FORECASTS (DIRTY vs CLEAN)")
    df_raw_plot = df_raw.copy()
    df_raw_plot['Transaction_Date'] = pd.to_datetime(df_raw_plot['Transaction_Date'], errors='coerce')
    df_raw_plot['Total_Spent'] = pd.to_numeric(df_raw_plot['Total_Spent'], errors='coerce')
    
    raw_daily = df_raw_plot.groupby('Transaction_Date')['Total_Spent'].sum()
    clean_daily = df_clean.groupby('Transaction_Date')['Total_Spent'].sum()
    
    plt.figure(figsize=(12, 6))
    plt.plot(raw_daily.rolling(window=14).mean(), label='Forecast (Dirty Data)', color=COLORS['danger'], linestyle='--', alpha=0.7)
    plt.plot(clean_daily.rolling(window=14).mean(), label='Forecast (Clean Data)', color=COLORS['success'], linewidth=2)
    plt.title('The Cost of Poor Data: Revenue Forecast Divergence', fontsize=14, fontweight='bold')
    plt.legend()
    plt.savefig(f'{OUTPUT_DIR}/forecast_comparison.png', dpi=300)
    print(f"  ✓ Saved {OUTPUT_DIR}/forecast_comparison.png")
    plt.close()

def main():
    print("=" * 70)
    print("CSC 245 FINAL PROJECT: SUPPLY CHAIN & DATA QUALITY")
    print("=" * 70)
    
    # 1. Generate Data
    try:
        df_raw = pd.read_csv(f'{DATA_DIR}/dirty_store_sales.csv')
    except FileNotFoundError:
        print("📊 Creating synthetic retail data...")
        df_raw = create_sample_dirty_data(10000)
        df_raw.to_csv(f'{DATA_DIR}/dirty_store_sales.csv', index=False)

    initial_quality = assess_data_quality(df_raw)

    # 2. Cleaning Pipeline
    print("\n🧹 RUNNING CLEANING PIPELINE...")
    df_clean = df_raw.copy()
    
    df_clean['Transaction_Date'] = pd.to_datetime(df_clean['Transaction_Date'], errors='coerce')
    for col in ['Quantity', 'Price_Per_Unit', 'Total_Spent']:
        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
    
    df_clean['Quantity'] = df_clean['Quantity'].abs()
    
    # IMPUTATION (KEY STEP for 0% Total Spent Error)
    df_clean['Quantity'] = df_clean['Quantity'].fillna(df_clean['Quantity'].median())
    df_clean['Price_Per_Unit'] = df_clean['Price_Per_Unit'].fillna(df_clean['Price_Per_Unit'].median())
    
    df_clean['Payment_Method'] = df_clean['Payment_Method'].apply(standardize_payment_method)
    df_clean = df_clean.dropna(subset=['Category'])
    
    # RECALCULATE (Guarantees Total_Spent is 100% full)
    df_clean['Total_Spent'] = df_clean['Quantity'] * df_clean['Price_Per_Unit']
    
    print(f"✓ Cleaned data: {len(df_clean)} records")
    
    # 3. Final Assessment & Viz
    final_quality = assess_data_quality(df_clean)
    plot_quality_comparison(initial_quality, final_quality)
    perform_ml_anomaly_detection(df_clean.copy())
    compare_forecasts(df_raw, df_clean)
    
    # 4. Supply Chain
    print("\n🔗 INTEGRATING SUPPLY CHAIN RISK DATA")
    df_risk = create_supply_chain_data()
    df_clean['Transaction_Date'] = pd.to_datetime(df_clean['Transaction_Date']).dt.normalize()
    merged = pd.merge(df_clean, df_risk, left_on='Transaction_Date', right_on='Date', how='left')
    
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=merged, x='Supply_Chain_Risk_Index', y='Total_Spent', alpha=0.3)
    plt.title('Supply Chain Risk vs. Transaction Value')
    plt.savefig(f'{OUTPUT_DIR}/supply_chain_risk_correlation.png', dpi=300)
    print(f"  ✓ Saved {OUTPUT_DIR}/supply_chain_risk_correlation.png")
    
    df_clean.to_csv(f'{OUTPUT_DIR}/cleaned_retail_data.csv', index=False)
    print("\n✅ Analysis Complete. Check 'outputs/' folder.")

if __name__ == "__main__":
    main()