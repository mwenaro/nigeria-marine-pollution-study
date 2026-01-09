"""
EGASPIN Exceedance Bar Chart Script
Creates bar chart showing percentage of samples exceeding EGASPIN target values.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt

def calculate_exceedance(group):
    """Calculate percentage of samples exceeding EGASPIN target value."""
    # Get valid pairs where both value_of_contaminant and target_value exist
    valid_data = group[['value_of_contaminant', 'target_value']].dropna()
    
    if len(valid_data) == 0:
        return pd.Series({
            'n_samples': 0,
            'n_exceedances': 0,
            'pct_exceedance': np.nan
        })
    
    # Count exceedances (where measured value > target)
    exceedances = (valid_data['value_of_contaminant'] > valid_data['target_value']).sum()
    pct_exceedance = (exceedances / len(valid_data)) * 100
    
    return pd.Series({
        'n_samples': len(valid_data),
        'n_exceedances': exceedances,
        'pct_exceedance': pct_exceedance
    })

def create_exceedance_barchart(data, output_file):
    """Create bar chart of EGASPIN exceedance percentages."""
    # Filter valid data
    plot_data = data[data['pct_exceedance'].notna()].copy()
    
    if len(plot_data) == 0:
        print("   WARNING: No valid exceedance data for plotting!")
        return
    
    # Sort by exceedance percentage
    plot_data = plot_data.sort_values('pct_exceedance', ascending=True)
    
    # Limit to top contaminants if too many
    max_contaminants = 25
    if len(plot_data) > max_contaminants:
        print(f"   Note: Limiting plot to top {max_contaminants} contaminants by exceedance")
        plot_data = plot_data.nlargest(max_contaminants, 'pct_exceedance').sort_values('pct_exceedance', ascending=True)
    
    # Create figure
    fig, ax = plt.subplots(figsize=(10, max(8, len(plot_data) * 0.35)))
    
    # Color bars based on exceedance level
    colors = ['darkred' if x > 75 else 'orangered' if x > 50 else 'orange' if x > 25 else 'steelblue' 
              for x in plot_data['pct_exceedance']]
    
    # Create horizontal bar chart
    bars = ax.barh(range(len(plot_data)), plot_data['pct_exceedance'], color=colors, alpha=0.8)
    
    # Add reference line at 50%
    ax.axvline(x=50, color='gray', linestyle='--', linewidth=1.5, alpha=0.7, label='50% threshold')
    
    # Set labels
    ax.set_yticks(range(len(plot_data)))
    ax.set_yticklabels(plot_data['contaminant'].values, fontsize=9)
    ax.set_xlabel('Percentage of Samples Exceeding EGASPIN Target (%)', fontsize=11, fontweight='bold')
    ax.set_ylabel('Contaminant', fontsize=11, fontweight='bold')
    ax.set_title('EGASPIN Target Value Exceedance by Contaminant', 
                 fontsize=13, fontweight='bold', pad=20)
    
    # Add value labels on bars
    for i, (idx, row) in enumerate(plot_data.iterrows()):
        value = row['pct_exceedance']
        label = f"{value:.1f}% (n={row['n_samples']:.0f})"
        x_pos = value + 1 if value < 85 else value - 1
        ha = 'left' if value < 85 else 'right'
        color = 'black' if value < 85 else 'white'
        ax.text(x_pos, i, label, va='center', ha=ha, fontsize=8, color=color, fontweight='bold')
    
    # Set x-axis limits
    ax.set_xlim(0, 105)
    
    # Add grid
    ax.grid(True, axis='x', alpha=0.3)
    
    # Add legend
    ax.legend(loc='lower right', fontsize=9)
    
    # Adjust layout
    plt.tight_layout()
    
    # Save plot
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"   Saved bar chart with {len(plot_data)} contaminants")
    plt.close()

def main():
    # Define paths
    input_file = Path('outputs/tables/clean_data.csv')
    output_file = Path('outputs/plots/egaspin_exceedance.png')
    
    # Create output directory
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("EGASPIN EXCEEDANCE BAR CHART GENERATION")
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
    
    required_cols = ['value_of_contaminant', 'target_value']
    if contaminant_col is None or not all(col in df.columns for col in required_cols):
        print("ERROR: Required columns not found!")
        return
    
    print(f"Using contaminant column: '{contaminant_col}'")
    
    # Calculate exceedances
    print("\nCalculating EGASPIN target exceedances...")
    exceedance_data = df.groupby(contaminant_col).apply(calculate_exceedance).reset_index()
    exceedance_data = exceedance_data.rename(columns={contaminant_col: 'contaminant'})
    
    valid_data = exceedance_data[exceedance_data['pct_exceedance'].notna()]
    print(f"Analyzed {len(valid_data)} contaminants")
    print(f"Total exceedances: {exceedance_data['n_exceedances'].sum():.0f}")
    
    # Create bar chart
    print(f"\nCreating bar chart...")
    create_exceedance_barchart(exceedance_data, output_file)
    
    print(f"\n{'=' * 60}")
    print(f"Bar chart saved to: {output_file}")
    print("=" * 60)

if __name__ == "__main__":
    main()
