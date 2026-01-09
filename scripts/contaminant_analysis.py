"""
Contaminant Statistical Analysis Script
Loads cleaned data and computes statistics grouped by contaminant.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats

def calculate_confidence_interval(data, confidence=0.95):
    """Calculate confidence interval for a dataset."""
    n = len(data)
    if n < 2:
        return np.nan, np.nan
    
    mean = np.mean(data)
    se = stats.sem(data)
    margin = se * stats.t.ppf((1 + confidence) / 2, n - 1)
    
    return mean - margin, mean + margin

def analyze_contaminant_group(group):
    """Compute statistics for a contaminant group."""
    # Filter out NaN values for RQ
    rq_values = group['rq'].dropna()
    
    if len(rq_values) == 0:
        return pd.Series({
            'n_samples': len(group),
            'mean_rq': np.nan,
            'std_dev': np.nan,
            'std_error': np.nan,
            'ci_lower': np.nan,
            'ci_upper': np.nan,
            'pct_rq_gte_1': np.nan
        })
    
    # Calculate statistics
    mean_rq = rq_values.mean()
    std_dev = rq_values.std()
    std_error = stats.sem(rq_values)
    ci_lower, ci_upper = calculate_confidence_interval(rq_values)
    pct_rq_gte_1 = (rq_values >= 1).sum() / len(rq_values) * 100
    
    return pd.Series({
        'n_samples': len(rq_values),
        'mean_rq': mean_rq,
        'std_dev': std_dev,
        'std_error': std_error,
        'ci_lower': ci_lower,
        'ci_upper': ci_upper,
        'pct_rq_gte_1': pct_rq_gte_1
    })

def main():
    # Define paths
    input_file = Path('outputs/tables/clean_data.csv')
    output_file = Path('outputs/tables/contaminant_summary.csv')
    
    print("=" * 60)
    print("CONTAMINANT STATISTICAL ANALYSIS")
    print("=" * 60)
    
    # 1. Load cleaned data
    print(f"\n1. Loading cleaned data from: {input_file}")
    df = pd.read_csv(input_file)
    print(f"   Loaded {len(df)} rows, {len(df.columns)} columns")
    
    # Check for contaminant column
    contaminant_col = None
    for col in df.columns:
        if 'contaminant' in col.lower():
            contaminant_col = col
            break
    
    if contaminant_col is None:
        print("\n   ERROR: No 'contaminant' column found!")
        print(f"   Available columns: {', '.join(df.columns.tolist())}")
        return
    
    print(f"   Using column: '{contaminant_col}'")
    
    # Check for RQ column
    if 'rq' not in df.columns:
        print("\n   ERROR: 'rq' column not found!")
        print(f"   Available columns: {', '.join(df.columns.tolist())}")
        return
    
    # 2. Group by contaminant
    print(f"\n2. Grouping by contaminant...")
    n_contaminants = df[contaminant_col].nunique()
    print(f"   Found {n_contaminants} unique contaminants")
    
    # 3. Compute statistics
    print("\n3. Computing statistics for each contaminant...")
    print("   - Mean RQ")
    print("   - Standard deviation")
    print("   - Standard error")
    print("   - 95% confidence interval")
    print("   - % of samples where RQ >= 1")
    
    summary = df.groupby(contaminant_col).apply(analyze_contaminant_group).reset_index()
    
    # Rename the contaminant column to 'contaminant' for consistency
    summary = summary.rename(columns={contaminant_col: 'contaminant'})
    
    # Sort by mean RQ descending
    summary = summary.sort_values('mean_rq', ascending=False)
    
    # 4. Save results
    print(f"\n4. Saving results to: {output_file}")
    summary.to_csv(output_file, index=False)
    print(f"   Saved {len(summary)} contaminant summaries")
    
    # Display summary statistics
    print("\n" + "=" * 60)
    print("SUMMARY STATISTICS")
    print("=" * 60)
    print(f"Total contaminants analyzed: {len(summary)}")
    print(f"Total samples: {summary['n_samples'].sum():.0f}")
    print(f"\nContaminants with mean RQ >= 1: {(summary['mean_rq'] >= 1).sum()}")
    print(f"Contaminants with >50% samples RQ >= 1: {(summary['pct_rq_gte_1'] > 50).sum()}")
    
    print("\n--- Top 5 Contaminants by Mean RQ ---")
    top_5 = summary.head(5)
    for idx, row in top_5.iterrows():
        print(f"\n{row['contaminant']}:")
        print(f"  Mean RQ: {row['mean_rq']:.4f}")
        print(f"  Std Dev: {row['std_dev']:.4f}")
        print(f"  95% CI: [{row['ci_lower']:.4f}, {row['ci_upper']:.4f}]")
        print(f"  Samples with RQ >= 1: {row['pct_rq_gte_1']:.1f}%")
        print(f"  Sample size: {row['n_samples']:.0f}")
    
    print("\n" + "=" * 60)
    print("ANALYSIS COMPLETED SUCCESSFULLY")
    print("=" * 60)

if __name__ == "__main__":
    main()
