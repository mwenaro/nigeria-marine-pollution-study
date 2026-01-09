"""
Contaminant Risk Heatmap Script
Creates heatmap showing risk quotient levels by contaminant and site.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

def create_risk_heatmap(df, contaminant_col, site_col, output_file):
    """Create heatmap of contaminant risk by site."""
    # Create pivot table
    pivot_data = df.pivot_table(
        values='rq',
        index=contaminant_col,
        columns=site_col,
        aggfunc='mean'  # Use mean if multiple measurements per site-contaminant
    )
    
    if pivot_data.empty:
        print("   WARNING: No valid data for heatmap!")
        return
    
    # Sort by mean RQ across sites (descending)
    row_means = pivot_data.mean(axis=1).sort_values(ascending=False)
    pivot_data = pivot_data.loc[row_means.index]
    
    # Sort columns by mean RQ (descending)
    col_means = pivot_data.mean(axis=0).sort_values(ascending=False)
    pivot_data = pivot_data[col_means.index]
    
    # Limit size if too large
    max_contaminants = 30
    max_sites = 40
    
    if len(pivot_data) > max_contaminants:
        print(f"   Note: Limiting to top {max_contaminants} contaminants")
        pivot_data = pivot_data.head(max_contaminants)
    
    if len(pivot_data.columns) > max_sites:
        print(f"   Note: Limiting to top {max_sites} sites")
        pivot_data = pivot_data.iloc[:, :max_sites]
    
    print(f"   Heatmap dimensions: {len(pivot_data)} contaminants × {len(pivot_data.columns)} sites")
    
    # Create figure
    fig_width = max(12, len(pivot_data.columns) * 0.4)
    fig_height = max(8, len(pivot_data) * 0.35)
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    
    # Create custom colormap: blue (low risk) -> white (RQ=1) -> red (high risk)
    colors = ['#2166ac', '#4393c3', '#92c5de', '#d1e5f0', '#f7f7f7', 
              '#fddbc7', '#f4a582', '#d6604d', '#b2182b']
    n_bins = 100
    cmap = sns.blend_palette(colors, n_colors=n_bins, as_cmap=True)
    
    # Set vmax to emphasize differences (cap at 95th percentile if very high values exist)
    vmax = np.nanpercentile(pivot_data.values, 95)
    vmax = max(vmax, 2)  # At least show up to RQ=2
    
    # Create heatmap
    sns.heatmap(pivot_data, 
                cmap=cmap,
                center=1,  # Center colormap at RQ=1
                vmin=0,
                vmax=vmax,
                cbar_kws={'label': 'Risk Quotient (RQ)'},
                linewidths=0.5,
                linecolor='lightgray',
                ax=ax,
                fmt='.2f',
                annot=len(pivot_data) * len(pivot_data.columns) < 300)  # Annotate if not too crowded
    
    # Labels and title
    ax.set_xlabel('Site', fontsize=12, fontweight='bold')
    ax.set_ylabel('Contaminant', fontsize=12, fontweight='bold')
    ax.set_title('Heatmap: Risk Quotient by Contaminant and Site', 
                 fontsize=14, fontweight='bold', pad=20)
    
    # Rotate labels for readability
    plt.setp(ax.get_xticklabels(), rotation=45, ha='right', fontsize=8)
    plt.setp(ax.get_yticklabels(), rotation=0, fontsize=9)
    
    # Adjust layout
    plt.tight_layout()
    
    # Save plot
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"   Saved heatmap")
    plt.close()

def main():
    # Define paths
    input_file = Path('outputs/tables/clean_data.csv')
    output_file = Path('outputs/plots/risk_heatmap.png')
    
    # Create output directory
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("RISK HEATMAP GENERATION")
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
    
    # Find site column
    site_col = None
    for col in df.columns:
        if 'site' in col.lower() or 'location' in col.lower() or 'station' in col.lower():
            site_col = col
            break
    
    if contaminant_col is None or 'rq' not in df.columns:
        print("ERROR: Required columns not found!")
        print(f"Available columns: {', '.join(df.columns.tolist())}")
        return
    
    if site_col is None:
        print("WARNING: No site column found. Will create generic site IDs.")
        # Create site identifiers from row index
        df['site_id'] = 'Site_' + (df.index + 1).astype(str)
        site_col = 'site_id'
    
    print(f"Using contaminant column: '{contaminant_col}'")
    print(f"Using site column: '{site_col}'")
    
    # Check data dimensions
    n_contaminants = df[contaminant_col].nunique()
    n_sites = df[site_col].nunique()
    print(f"\nData dimensions:")
    print(f"  Unique contaminants: {n_contaminants}")
    print(f"  Unique sites: {n_sites}")
    
    # Create heatmap
    print(f"\nCreating heatmap...")
    create_risk_heatmap(df, contaminant_col, site_col, output_file)
    
    print(f"\n{'=' * 60}")
    print(f"Heatmap saved to: {output_file}")
    print("=" * 60)

if __name__ == "__main__":
    main()
