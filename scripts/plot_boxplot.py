"""
Boxplot Visualization Script
Creates boxplot of RQ distribution by contaminant.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

def create_rq_boxplot(df, contaminant_col, output_file, max_contaminants=20):
    """Create boxplot of RQ by contaminant."""
    # Filter out NaN RQ values
    plot_data = df[[contaminant_col, 'rq']].dropna()
    
    # Calculate median RQ per contaminant for sorting
    median_rq = plot_data.groupby(contaminant_col)['rq'].median().sort_values(ascending=False)
    
    # Limit to top contaminants if too many
    if len(median_rq) > max_contaminants:
        print(f"   Note: Limiting plot to top {max_contaminants} contaminants by median RQ")
        top_contaminants = median_rq.head(max_contaminants).index
        plot_data = plot_data[plot_data[contaminant_col].isin(top_contaminants)]
        median_rq = median_rq.head(max_contaminants)
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, max(8, len(median_rq) * 0.4)))
    
    # Create boxplot
    sns.boxplot(data=plot_data, y=contaminant_col, x='rq', 
                order=median_rq.index, palette='Set2', ax=ax)
    
    # Add vertical reference line at RQ = 1
    ax.axvline(x=1, color='red', linestyle='--', linewidth=2, 
               label='RQ = 1 (Risk Threshold)', zorder=0)
    
    # Shade region for RQ > 1
    x_max = ax.get_xlim()[1]
    ax.axvspan(1, x_max, alpha=0.1, color='red', zorder=0)
    
    # Labels and title
    ax.set_xlabel('Risk Quotient (RQ)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Contaminant', fontsize=12, fontweight='bold')
    ax.set_title('Distribution of Risk Quotient by Contaminant', 
                 fontsize=14, fontweight='bold', pad=20)
    
    # Add grid
    ax.grid(True, axis='x', alpha=0.3)
    
    # Add legend
    ax.legend(loc='upper right', fontsize=10)
    
    # Adjust layout
    plt.tight_layout()
    
    # Save plot
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"   Saved boxplot with {len(median_rq)} contaminants")
    plt.close()

def main():
    # Define paths
    input_file = Path('outputs/tables/clean_data.csv')
    output_file = Path('outputs/plots/rq_boxplot.png')
    
    # Create output directory
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("RQ BOXPLOT GENERATION")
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
    
    if contaminant_col is None or 'rq' not in df.columns:
        print("ERROR: Required columns not found!")
        return
    
    print(f"Using contaminant column: '{contaminant_col}'")
    
    # Create boxplot
    print(f"\nCreating boxplot...")
    create_rq_boxplot(df, contaminant_col, output_file)
    
    print(f"\n{'=' * 60}")
    print(f"Boxplot saved to: {output_file}")
    print("=" * 60)

if __name__ == "__main__":
    main()
