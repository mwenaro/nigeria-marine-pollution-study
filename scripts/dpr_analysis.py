"""
DPR Intervention Value Analysis Script
Analyzes DPR intervention values per contaminant and compares with EGASPIN targets.
"""

import pandas as pd
import numpy as np
from pathlib import Path

def compute_descriptive_stats(values):
    """Compute descriptive statistics for a series of values."""
    values = values.dropna()
    
    if len(values) == 0:
        return {
            'n_samples': 0,
            'mean': np.nan,
            'median': np.nan,
            'std_dev': np.nan,
            'min': np.nan,
            'max': np.nan,
            'q25': np.nan,
            'q75': np.nan
        }
    
    return {
        'n_samples': len(values),
        'mean': values.mean(),
        'median': values.median(),
        'std_dev': values.std(),
        'min': values.min(),
        'max': values.max(),
        'q25': values.quantile(0.25),
        'q75': values.quantile(0.75)
    }

def analyze_contaminant_dpr(group):
    """Analyze DPR intervention values for a contaminant group."""
    # DPR intervention value statistics
    dpr_stats = compute_descriptive_stats(group['dpr_intervention_value'])
    
    # Target value statistics
    target_stats = compute_descriptive_stats(group['target_value'])
    
    # Comparison metrics
    # Get valid pairs where both DPR and target values exist
    valid_pairs = group[['dpr_intervention_value', 'target_value']].dropna()
    
    if len(valid_pairs) > 0:
        # Calculate ratio of DPR to target
        ratio = valid_pairs['dpr_intervention_value'] / valid_pairs['target_value']
        mean_ratio = ratio.mean()
        median_ratio = ratio.median()
        
        # Count where DPR > target (more stringent DPR standard)
        dpr_gt_target = (valid_pairs['dpr_intervention_value'] > valid_pairs['target_value']).sum()
        pct_dpr_gt_target = (dpr_gt_target / len(valid_pairs)) * 100
        
        # Count where DPR < target (more stringent EGASPIN standard)
        dpr_lt_target = (valid_pairs['dpr_intervention_value'] < valid_pairs['target_value']).sum()
        pct_dpr_lt_target = (dpr_lt_target / len(valid_pairs)) * 100
    else:
        mean_ratio = np.nan
        median_ratio = np.nan
        dpr_gt_target = 0
        pct_dpr_gt_target = np.nan
        dpr_lt_target = 0
        pct_dpr_lt_target = np.nan
    
    # Combine all statistics
    result = {
        # DPR statistics
        'dpr_n_samples': dpr_stats['n_samples'],
        'dpr_mean': dpr_stats['mean'],
        'dpr_median': dpr_stats['median'],
        'dpr_std_dev': dpr_stats['std_dev'],
        'dpr_min': dpr_stats['min'],
        'dpr_max': dpr_stats['max'],
        'dpr_q25': dpr_stats['q25'],
        'dpr_q75': dpr_stats['q75'],
        
        # Target value statistics
        'target_n_samples': target_stats['n_samples'],
        'target_mean': target_stats['mean'],
        'target_median': target_stats['median'],
        'target_std_dev': target_stats['std_dev'],
        'target_min': target_stats['min'],
        'target_max': target_stats['max'],
        
        # Comparison metrics
        'n_valid_pairs': len(valid_pairs),
        'mean_dpr_to_target_ratio': mean_ratio,
        'median_dpr_to_target_ratio': median_ratio,
        'n_dpr_gt_target': dpr_gt_target,
        'pct_dpr_gt_target': pct_dpr_gt_target,
        'n_dpr_lt_target': dpr_lt_target,
        'pct_dpr_lt_target': pct_dpr_lt_target
    }
    
    return pd.Series(result)

def main():
    # Define paths
    input_file = Path('outputs/tables/clean_data.csv')
    output_file = Path('outputs/tables/dpr_analysis.csv')
    
    print("=" * 70)
    print("DPR INTERVENTION VALUE ANALYSIS")
    print("=" * 70)
    
    # 1. Load cleaned data
    print(f"\n1. Loading cleaned data from: {input_file}")
    df = pd.read_csv(input_file)
    print(f"   Loaded {len(df)} rows, {len(df.columns)} columns")
    
    # Check for required columns
    contaminant_col = None
    for col in df.columns:
        if 'contaminant' in col.lower():
            contaminant_col = col
            break
    
    if contaminant_col is None:
        print("\n   ERROR: No 'contaminant' column found!")
        print(f"   Available columns: {', '.join(df.columns.tolist())}")
        return
    
    required_cols = ['dpr_intervention_value', 'target_value']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        print(f"\n   ERROR: Missing columns: {', '.join(missing_cols)}")
        print(f"   Available columns: {', '.join(df.columns.tolist())}")
        return
    
    print(f"   Using contaminant column: '{contaminant_col}'")
    
    # 2. Analyze DPR intervention values per contaminant
    print(f"\n2. Analyzing DPR intervention values per contaminant...")
    n_contaminants = df[contaminant_col].nunique()
    print(f"   Found {n_contaminants} unique contaminants")
    
    # 3. Compute descriptive statistics and comparisons
    print("\n3. Computing descriptive statistics:")
    print("   - DPR intervention value statistics (mean, median, std, min, max, quartiles)")
    print("   - EGASPIN target value statistics")
    print("   - DPR vs Target comparisons (ratios, counts)")
    
    analysis = df.groupby(contaminant_col).apply(analyze_contaminant_dpr).reset_index()
    
    # Rename the contaminant column to 'contaminant' for consistency
    analysis = analysis.rename(columns={contaminant_col: 'contaminant'})
    
    # Sort by mean DPR value descending
    analysis = analysis.sort_values('dpr_mean', ascending=False)
    
    # 4. Save results
    print(f"\n4. Saving results to: {output_file}")
    analysis.to_csv(output_file, index=False)
    print(f"   Saved analysis for {len(analysis)} contaminants")
    
    # Display summary
    print("\n" + "=" * 70)
    print("ANALYSIS SUMMARY")
    print("=" * 70)
    print(f"Total contaminants analyzed: {len(analysis)}")
    print(f"Total DPR samples: {analysis['dpr_n_samples'].sum():.0f}")
    print(f"Total target value samples: {analysis['target_n_samples'].sum():.0f}")
    print(f"Total valid comparison pairs: {analysis['n_valid_pairs'].sum():.0f}")
    
    # Overall statistics
    valid_dpr = analysis[analysis['dpr_mean'].notna()]
    if len(valid_dpr) > 0:
        print(f"\nOverall DPR Intervention Values:")
        print(f"  Average mean: {valid_dpr['dpr_mean'].mean():.4f}")
        print(f"  Range: {valid_dpr['dpr_min'].min():.4f} - {valid_dpr['dpr_max'].max():.4f}")
    
    # Comparison summary
    valid_comparisons = analysis[analysis['n_valid_pairs'] > 0]
    if len(valid_comparisons) > 0:
        print(f"\nDPR vs EGASPIN Target Comparison:")
        print(f"  Contaminants with comparisons: {len(valid_comparisons)}")
        print(f"  Average DPR/Target ratio: {valid_comparisons['mean_dpr_to_target_ratio'].mean():.4f}")
        
        # Count contaminants where DPR is typically more stringent
        more_stringent_dpr = (valid_comparisons['median_dpr_to_target_ratio'] < 1).sum()
        print(f"  Contaminants with DPR < Target (more stringent DPR): {more_stringent_dpr}")
        
        # Count contaminants where EGASPIN is typically more stringent
        more_stringent_egaspin = (valid_comparisons['median_dpr_to_target_ratio'] > 1).sum()
        print(f"  Contaminants with DPR > Target (more stringent EGASPIN): {more_stringent_egaspin}")
    
    print("\n--- Top 5 Contaminants by Mean DPR Intervention Value ---")
    top_5 = analysis.head(5)
    for idx, row in top_5.iterrows():
        print(f"\n{row['contaminant']}:")
        print(f"  DPR Mean: {row['dpr_mean']:.4f}, Median: {row['dpr_median']:.4f}")
        print(f"  DPR Range: [{row['dpr_min']:.4f}, {row['dpr_max']:.4f}]")
        print(f"  Target Mean: {row['target_mean']:.4f}")
        if not np.isnan(row['mean_dpr_to_target_ratio']):
            print(f"  DPR/Target Ratio: {row['mean_dpr_to_target_ratio']:.4f}")
            print(f"  DPR > Target: {row['pct_dpr_gt_target']:.1f}% of samples")
        print(f"  Sample size: {row['dpr_n_samples']:.0f}")
    
    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETED SUCCESSFULLY")
    print("=" * 70)

if __name__ == "__main__":
    main()
