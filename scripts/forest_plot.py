"""
Meta-Analysis Forest Plot Script
Treats site RQ as effect sizes and creates forest plot with pooled means and 95% CI.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
from scipy import stats

def calculate_pooled_statistics(group):
    """Calculate pooled mean RQ and 95% CI for a contaminant group."""
    # Filter out NaN values
    rq_values = group['rq'].dropna()
    
    if len(rq_values) < 2:
        return pd.Series({
            'n_sites': len(rq_values),
            'pooled_mean': np.nan if len(rq_values) == 0 else rq_values.iloc[0],
            'std_error': np.nan,
            'ci_lower': np.nan,
            'ci_upper': np.nan
        })
    
    # Calculate pooled mean (simple mean across sites)
    pooled_mean = rq_values.mean()
    
    # Calculate standard error
    std_error = stats.sem(rq_values)
    
    # Calculate 95% confidence interval using t-distribution
    n = len(rq_values)
    t_critical = stats.t.ppf(0.975, n - 1)  # 95% CI, two-tailed
    margin = t_critical * std_error
    
    ci_lower = pooled_mean - margin
    ci_upper = pooled_mean + margin
    
    return pd.Series({
        'n_sites': n,
        'pooled_mean': pooled_mean,
        'std_error': std_error,
        'ci_lower': ci_lower,
        'ci_upper': ci_upper
    })

def create_forest_plot(data, output_file):
    """Create a forest plot for meta-analysis visualization."""
    # Filter out contaminants with NaN values
    plot_data = data[data['pooled_mean'].notna()].copy()
    
    if len(plot_data) == 0:
        print("   WARNING: No valid data for plotting!")
        return
    
    # Sort by pooled mean (descending) for better visualization
    plot_data = plot_data.sort_values('pooled_mean', ascending=True)
    
    # Limit to top contaminants if too many
    max_contaminants = 25
    if len(plot_data) > max_contaminants:
        print(f"   Note: Limiting plot to top {max_contaminants} contaminants by pooled mean RQ")
        plot_data = plot_data.nlargest(max_contaminants, 'pooled_mean').sort_values('pooled_mean', ascending=True)
    
    # Create figure
    fig, ax = plt.subplots(figsize=(10, max(8, len(plot_data) * 0.4)))
    
    y_positions = range(len(plot_data))
    
    # Plot confidence intervals as horizontal lines
    for i, (idx, row) in enumerate(plot_data.iterrows()):
        # Error bar (CI range)
        ax.plot([row['ci_lower'], row['ci_upper']], [i, i], 
                color='gray', linewidth=1.5, alpha=0.6)
        
        # Point estimate (pooled mean)
        marker_size = min(100, 50 + row['n_sites'] * 3)  # Size based on sample size
        ax.scatter(row['pooled_mean'], i, s=marker_size, 
                  color='darkblue', alpha=0.7, zorder=3, edgecolors='black', linewidth=0.5)
    
    # Add vertical reference line at RQ = 1
    ax.axvline(x=1, color='red', linestyle='--', linewidth=2, 
               label='RQ = 1 (Risk Threshold)', zorder=1)
    
    # Set y-axis labels (contaminant names)
    ax.set_yticks(y_positions)
    ax.set_yticklabels(plot_data['contaminant'].values, fontsize=9)
    
    # Set x-axis
    ax.set_xlabel('Risk Quotient (RQ) with 95% Confidence Interval', fontsize=11, fontweight='bold')
    ax.set_ylabel('Contaminant', fontsize=11, fontweight='bold')
    
    # Add title
    ax.set_title('Forest Plot: Pooled Mean RQ by Contaminant\n(Meta-Analysis Style)', 
                 fontsize=13, fontweight='bold', pad=20)
    
    # Add grid for better readability
    ax.grid(True, axis='x', alpha=0.3, linestyle='-', linewidth=0.5)
    
    # Add legend
    ax.legend(loc='upper right', fontsize=9)
    
    # Add shaded region for RQ > 1 (high risk)
    x_max = ax.get_xlim()[1]
    ax.axvspan(1, x_max, alpha=0.1, color='red', zorder=0)
    
    # Add text annotation for high risk region
    ax.text(1.05, len(plot_data) - 0.5, 'High Risk\n(RQ ≥ 1)', 
            fontsize=8, color='darkred', style='italic', 
            verticalalignment='top', alpha=0.7)
    
    # Adjust layout
    plt.tight_layout()
    
    # Save plot
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"   Saved forest plot with {len(plot_data)} contaminants")
    plt.close()

def main():
    # Define paths
    input_file = Path('outputs/tables/clean_data.csv')
    output_plot = Path('outputs/plots/forest_plot.png')
    
    # Create output directory
    output_plot.parent.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print("META-ANALYSIS FOREST PLOT GENERATION")
    print("=" * 70)
    
    # 1. Load cleaned data
    print(f"\n1. Loading cleaned data from: {input_file}")
    df = pd.read_csv(input_file)
    print(f"   Loaded {len(df)} rows (sites/samples)")
    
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
    
    if 'rq' not in df.columns:
        print("\n   ERROR: 'rq' column not found!")
        print(f"   Available columns: {', '.join(df.columns.tolist())}")
        return
    
    print(f"   Using contaminant column: '{contaminant_col}'")
    
    # 2. Treat each site RQ as an effect size and calculate pooled statistics
    print("\n2. Treating each site RQ as an effect size...")
    print("   Calculating pooled mean RQ per contaminant with 95% CI...")
    
    meta_analysis = df.groupby(contaminant_col).apply(calculate_pooled_statistics).reset_index()
    meta_analysis = meta_analysis.rename(columns={contaminant_col: 'contaminant'})
    
    # Filter valid results
    valid_results = meta_analysis[meta_analysis['pooled_mean'].notna()]
    print(f"   Analyzed {len(valid_results)} contaminants with valid data")
    
    # Display statistics
    print("\n   Meta-Analysis Summary:")
    print(f"   - Total contaminants: {len(meta_analysis)}")
    print(f"   - Total sites analyzed: {meta_analysis['n_sites'].sum():.0f}")
    print(f"   - Contaminants with RQ > 1: {(valid_results['pooled_mean'] > 1).sum()}")
    print(f"   - Contaminants with CI lower bound > 1: {(valid_results['ci_lower'] > 1).sum()}")
    
    # 3. Create forest plot
    print(f"\n3. Creating forest plot...")
    print("   - Vertical reference line at RQ = 1")
    print("   - Point estimates sized by number of sites")
    print("   - 95% confidence intervals shown as error bars")
    
    create_forest_plot(meta_analysis, output_plot)
    
    # Display top contaminants
    print("\n" + "=" * 70)
    print("TOP 10 CONTAMINANTS BY POOLED MEAN RQ")
    print("=" * 70)
    
    top_10 = valid_results.nlargest(10, 'pooled_mean')
    for i, (idx, row) in enumerate(top_10.iterrows(), 1):
        print(f"\n{i}. {row['contaminant']}")
        print(f"   Pooled Mean RQ: {row['pooled_mean']:.4f}")
        print(f"   95% CI: [{row['ci_lower']:.4f}, {row['ci_upper']:.4f}]")
        print(f"   Number of sites: {row['n_sites']:.0f}")
        print(f"   Standard Error: {row['std_error']:.4f}")
        
        # Risk interpretation
        if row['ci_lower'] > 1:
            print(f"   Risk: HIGH (CI entirely above threshold)")
        elif row['pooled_mean'] > 1:
            print(f"   Risk: ELEVATED (mean above threshold)")
        else:
            print(f"   Risk: LOW (below threshold)")
    
    print("\n" + "=" * 70)
    print("FOREST PLOT GENERATED SUCCESSFULLY")
    print(f"Saved to: {output_plot}")
    print("=" * 70)

if __name__ == "__main__":
    main()
