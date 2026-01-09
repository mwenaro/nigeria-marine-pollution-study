"""
Data Loading and Cleaning Script
Loads ecological risk data from Excel, cleans it, and saves to CSV.
"""

import pandas as pd
import numpy as np
from pathlib import Path

def clean_column_names(df):
    """Clean column names: lowercase, replace spaces with underscores."""
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace(r'[^\w]', '_', regex=True)
    return df

def convert_numeric_columns(df, columns):
    """Convert specified columns to numeric, coercing errors to NaN."""
    for col in columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    return df

def flag_zeros(df, columns):
    """Flag zero values in specified columns."""
    zero_flags = {}
    for col in columns:
        if col in df.columns:
            zero_count = (df[col] == 0).sum()
            zero_flags[col] = zero_count
    return zero_flags

def main():
    # Define paths
    input_file = Path('data-sources/meta-analysis-data-source.xlsx')
    output_file = Path('outputs/tables/clean_data.csv')
    
    # Create output directory if it doesn't exist
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("DATA LOADING AND CLEANING")
    print("=" * 60)
    
    # 1. Load the Excel file
    print(f"\n1. Loading data from: {input_file}")
    df = pd.read_excel(input_file)
    original_rows = len(df)
    print(f"   Loaded {original_rows} rows, {len(df.columns)} columns")
    
    # 2. Clean column names
    print("\n2. Cleaning column names...")
    df = clean_column_names(df)
    print(f"   Columns: {', '.join(df.columns.tolist()[:5])}{'...' if len(df.columns) > 5 else ''}")
    
    # 3. Convert numeric columns
    numeric_cols = ['dpr_intervention_value', 'value_of_contaminant', 'target_value', 'rq']
    print(f"\n3. Converting numeric columns: {', '.join(numeric_cols)}")
    df = convert_numeric_columns(df, numeric_cols)
    
    # Count conversion issues
    conversion_issues = {}
    for col in numeric_cols:
        if col in df.columns:
            null_count = df[col].isna().sum()
            conversion_issues[col] = null_count
            if null_count > 0:
                print(f"   - {col}: {null_count} values could not be converted (now NaN)")
    
    # 4. Handle zeros - flag them but keep as valid measurements
    print("\n4. Flagging zero values (kept as valid measurements)...")
    zero_flags = flag_zeros(df, numeric_cols)
    for col, count in zero_flags.items():
        if count > 0:
            print(f"   - {col}: {count} zero values found")
    
    # 5. Remove duplicate rows
    print("\n5. Removing duplicate rows...")
    before_dedup = len(df)
    df = df.drop_duplicates()
    duplicates_removed = before_dedup - len(df)
    print(f"   Removed {duplicates_removed} duplicate rows")
    
    # 6. Save cleaned dataset
    print(f"\n6. Saving cleaned data to: {output_file}")
    df.to_csv(output_file, index=False)
    print(f"   Saved {len(df)} rows")
    
    # Data Quality Summary
    print("\n" + "=" * 60)
    print("DATA QUALITY SUMMARY")
    print("=" * 60)
    print(f"Original rows:          {original_rows}")
    print(f"Final rows:             {len(df)}")
    print(f"Duplicates removed:     {duplicates_removed}")
    print(f"Columns:                {len(df.columns)}")
    print(f"\nMissing values by column:")
    missing_summary = df.isna().sum()
    missing_summary = missing_summary[missing_summary > 0]
    if len(missing_summary) > 0:
        for col, count in missing_summary.items():
            print(f"  - {col}: {count} ({count/len(df)*100:.1f}%)")
    else:
        print("  No missing values")
    
    print(f"\nZero values in numeric columns:")
    total_zeros = sum(zero_flags.values())
    if total_zeros > 0:
        for col, count in zero_flags.items():
            if count > 0:
                print(f"  - {col}: {count} ({count/len(df)*100:.1f}%)")
    else:
        print("  No zero values in tracked columns")
    
    print("\n" + "=" * 60)
    print("CLEANING COMPLETED SUCCESSFULLY")
    print("=" * 60)

if __name__ == "__main__":
    main()
