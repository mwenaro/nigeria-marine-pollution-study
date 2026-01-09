"""
DPR vs RQ Scatter Plot Script
Creates scatter plot showing relationship between DPR intervention values and RQ.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
from scipy import stats

def create_dpr_rq_scatter(df, contaminant_col, output_file):
    """Create scatter plot of DPR intervention value vs RQ."""
    # Filter valid data
    plot_data = df[[contaminant_col, 'dpr_intervention_value', 'rq']].dropna()
    
    if len(plot_data) == 0:
        print("   WARNING: No valid data for scatter plot!")
        return
    
    print(f"   Plotting {len(plot_data)} data points")
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Get unique contaminants for color coding
    unique_contaminants = plot_data[contaminant_col].unique()
    n_contaminants = len(unique_contaminants)
    
    # Use color map if many contaminants, otherwise discrete colors
    if n_contaminants > 10:
        # Use colormap for many contaminants
        colors = plt.cm.tab20(np.linspace(0, 1, min(n_contaminants, 20)))
        if n_contaminants > 20:
            colors = plt.cm.viridis(np.linspace(0, 1, n_contaminants))
        show_legend = False
    else:
        colors = plt.cm.Set1(np.linspace(0, 1, n_contaminants))
        show_legend = True
    
    # Plot each contaminant
    for i, contaminant in enumerate(unique_contaminants):
        contaminant_data = plot_data[plot_data[contaminant_col] == contaminant]
        ax.scatter(contaminant_data['dpr_intervention_value'], 
                  contaminant_data['rq'],
                  s=60, alpha=0.6, c=[colors[i]], 
                  label=contaminant if show_legend else None,
                  edgecolors='black', linewidth=0.5)
    
    # Add reference lines
    ax.axhline(y=1, color='red', linestyle='--', linewidth=2, 
               label='RQ = 1 (Risk Threshold)', zorder=0, alpha=0.7)
    
    # Calculate and plot regression line
    x_vals = plot_data['dpr_intervention_value']
    y_vals = plot_data['rq']
    
    # Remove any infinite values for regression
    finite_mask = np.isfinite(x_vals) & np.isfinite(y_vals)
    if finite_mask.sum() > 2:
        x_finite = x_vals[finite_mask]
        y_finite = y_vals[finite_mask]
        
        slope, intercept, r_value, p_value, std_err = stats.linregress(x_finite, y_finite)
        
        x_line = np.array([x_finite.min(), x_finite.max()])
        y_line = slope * x_line + intercept
        
        ax.plot(x_line, y_line, 'b-', linewidth=2, alpha=0.5, 
                label=f'Linear fit (R²={r_value**2:.3f}, p={p_value:.4f})')
    
    # Labels and title
    ax.set_xlabel('DPR Intervention Value', fontsize=12, fontweight='bold')
    ax.set_ylabel('Risk Quotient (RQ)', fontsize=12, fontweight='bold')
    ax.set_title('Relationship between DPR Intervention Value and Risk Quotient', 
                 fontsize=14, fontweight='bold', pad=20)
    
    # Add grid
    ax.grid(True, alpha=0.3)
    
    # Shade high risk region (RQ > 1)
    y_max = ax.get_ylim()[1]
    ax.axhspan(1, y_max, alpha=0.1, color='red', zorder=0)
    
    # Legend
    if show_legend:
        ax.legend(loc='best', fontsize=8, ncol=2)
    else:
        ax.legend(loc='best', fontsize=10)
    
    # Adjust layout
    plt.tight_layout()
    
    # Save plot
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"   Saved scatter plot")
    plt.close()

def main():
    # Define paths
    input_file = Path('outputs/tables/clean_data.csv')
    output_file = Path('outputs/plots/dpr_vs_rq_scatter.png')
    
    # Create output directory
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("DPR VS RQ SCATTER PLOT GENERATION")
    print("=" * 60)
    
    # Load data
    print(f"\nLoading data from: {input_file}")
    df = pd.read_csv(input_file)
    print(f"Loaded {len(df)} rows")
    
    # Find contaminant column
    contaminant_col = None
    for col in df.columns:
        if 'contaminant' in col.lower():
            contaminant_col = col
            break
    
    required_cols = ['dpr_intervention_value', 'rq']
    if contaminant_col is None or not all(col in df.columns for col in required_cols):
        print("ERROR: Required columns not found!")
        return
    
    print(f"Using contaminant column: '{contaminant_col}'")
    
    # Create scatter plot
    print(f"\nCreating scatter plot...")
    create_dpr_rq_scatter(df, contaminant_col, output_file)
    
    print(f"\n{'=' * 60}")
    print(f"Scatter plot saved to: {output_file}")
    print("=" * 60)

if __name__ == "__main__":
    main()
