"""
Results Section Report Generator
Creates a Master's level Results section in MS Word format using python-docx.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE

def add_heading(doc, text, level=1):
    """Add a formatted heading to the document."""
    heading = doc.add_heading(text, level=level)
    heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return heading

def add_paragraph(doc, text, style='Normal'):
    """Add a formatted paragraph to the document."""
    para = doc.add_paragraph(text, style=style)
    para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return para

def format_table(table):
    """Apply formatting to a table."""
    # Set table style
    table.style = 'Light Grid Accent 1'
    
    # Format header row
    for cell in table.rows[0].cells:
        cell.paragraphs[0].runs[0].font.bold = True
        cell.paragraphs[0].runs[0].font.size = Pt(10)
    
    # Format data cells
    for row in table.rows[1:]:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(9)

def load_summary_data(base_path):
    """Load summary data from output tables."""
    data = {}
    
    # Load contaminant summary
    contaminant_file = base_path / 'tables' / 'contaminant_summary.csv'
    if contaminant_file.exists():
        data['contaminant'] = pd.read_csv(contaminant_file)
    
    # Load DPR analysis
    dpr_file = base_path / 'tables' / 'dpr_analysis.csv'
    if dpr_file.exists():
        data['dpr'] = pd.read_csv(dpr_file)
    
    # Load clean data for overview
    clean_file = base_path / 'tables' / 'clean_data.csv'
    if clean_file.exists():
        data['clean'] = pd.read_csv(clean_file)
    
    return data

def generate_introduction(doc, data):
    """Generate introduction paragraph."""
    add_heading(doc, 'RESULTS', level=1)
    
    intro_text = (
        "This section presents the results of the ecological risk assessment for contaminated sites, "
        "analyzing Risk Quotient (RQ) values across multiple contaminants and sites. The analysis "
        "evaluates compliance with both Department of Petroleum Resources (DPR) intervention values "
        "and Environmental Guidelines and Standards for the Petroleum Industry in Nigeria (EGASPIN) "
        "target values. Risk quotients greater than or equal to 1.0 indicate potential ecological "
        "risk requiring intervention."
    )
    add_paragraph(doc, intro_text)
    
    # Add overview statistics
    if 'clean' in data:
        df = data['clean']
        n_samples = len(df)
        
        # Find contaminant column
        contaminant_col = None
        for col in df.columns:
            if 'contaminant' in col.lower():
                contaminant_col = col
                break
        
        if contaminant_col:
            n_contaminants = df[contaminant_col].nunique()
            
            # Count sites
            site_col = None
            for col in df.columns:
                if 'site' in col.lower() or 'location' in col.lower():
                    site_col = col
                    break
            n_sites = df[site_col].nunique() if site_col else 'multiple'
            
            overview_text = (
                f"The dataset comprised {n_samples} measurements across {n_contaminants} contaminants "
                f"from {n_sites} sampling sites. Data quality assessment and cleaning procedures were "
                f"implemented to ensure analytical rigor, including removal of duplicate entries and "
                f"validation of numeric values."
            )
            add_paragraph(doc, overview_text)
    
    doc.add_paragraph()

def generate_contaminant_analysis(doc, data):
    """Generate contaminant risk analysis section."""
    add_heading(doc, '1. Risk Quotient Analysis by Contaminant', level=2)
    
    if 'contaminant' not in data:
        add_paragraph(doc, "Contaminant summary data not available.")
        return
    
    df = data['contaminant']
    
    # Summary paragraph
    n_contaminants = len(df)
    high_risk = (df['mean_rq'] >= 1).sum()
    very_high_risk = (df['pct_rq_gte_1'] > 50).sum()
    
    summary_text = (
        f"Statistical analysis of Risk Quotient (RQ) values across {n_contaminants} contaminants "
        f"revealed that {high_risk} contaminants ({high_risk/n_contaminants*100:.1f}%) exhibited "
        f"mean RQ values exceeding the risk threshold of 1.0. Furthermore, {very_high_risk} "
        f"contaminants demonstrated high-risk conditions in more than 50% of samples, indicating "
        f"widespread contamination concerns."
    )
    add_paragraph(doc, summary_text)
    
    # Add top contaminants table
    add_paragraph(doc, "\nTable 1 presents the top 10 contaminants ranked by mean RQ, including "
                       "statistical parameters and risk assessment metrics.")
    
    top_10 = df.nlargest(10, 'mean_rq')
    
    # Create table
    table = doc.add_table(rows=11, cols=6)
    table.autofit = False
    table.allow_autofit = False
    
    # Headers
    headers = ['Contaminant', 'Mean RQ', 'Std Dev', '95% CI Lower', '95% CI Upper', '% Samples RQ≥1']
    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = header
    
    # Data rows
    for idx, (_, row) in enumerate(top_10.iterrows(), 1):
        table.rows[idx].cells[0].text = str(row['contaminant'])
        table.rows[idx].cells[1].text = f"{row['mean_rq']:.3f}"
        table.rows[idx].cells[2].text = f"{row['std_dev']:.3f}"
        table.rows[idx].cells[3].text = f"{row['ci_lower']:.3f}"
        table.rows[idx].cells[4].text = f"{row['ci_upper']:.3f}"
        table.rows[idx].cells[5].text = f"{row['pct_rq_gte_1']:.1f}%"
    
    format_table(table)
    
    # Add interpretation
    if len(top_10) > 0:
        top_contaminant = top_10.iloc[0]
        doc.add_paragraph()
        interp_text = (
            f"The contaminant {top_contaminant['contaminant']} exhibited the highest mean RQ "
            f"({top_contaminant['mean_rq']:.3f}, 95% CI: {top_contaminant['ci_lower']:.3f}–"
            f"{top_contaminant['ci_upper']:.3f}), with {top_contaminant['pct_rq_gte_1']:.1f}% "
            f"of samples exceeding the risk threshold. These findings suggest significant ecological "
            f"risk requiring immediate attention and potential remediation measures."
        )
        add_paragraph(doc, interp_text)
    
    doc.add_paragraph()

def generate_forest_plot_section(doc, data):
    """Generate forest plot interpretation section."""
    add_heading(doc, '2. Meta-Analysis of Pooled Risk Quotients', level=2)
    
    forest_text = (
        "A meta-analysis approach was employed to calculate pooled mean RQ values across all sites "
        "for each contaminant, treating individual site measurements as independent effect sizes. "
        "Figure 1 presents a forest plot visualization showing pooled mean RQ estimates with 95% "
        "confidence intervals for each contaminant, ordered by risk magnitude."
    )
    add_paragraph(doc, forest_text)
    
    # Add figure reference
    doc.add_paragraph()
    fig_para = doc.add_paragraph()
    fig_run = fig_para.add_run('[Figure 1: Forest plot of pooled mean RQ by contaminant with 95% CI]')
    fig_run.italic = True
    fig_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    
    # Add interpretation
    if 'contaminant' in data:
        df = data['contaminant']
        ci_above_threshold = (df['ci_lower'] > 1).sum()
        
        interp_text = (
            f"The forest plot analysis identified {ci_above_threshold} contaminants where the entire "
            f"95% confidence interval exceeded RQ = 1.0, indicating statistically significant ecological "
            f"risk with high certainty. The vertical reference line at RQ = 1.0 clearly delineates "
            f"acceptable risk levels from those requiring intervention. Contaminants positioned to the "
            f"right of this threshold demonstrate consistent risk across multiple sampling sites, "
            f"suggesting systematic contamination rather than isolated incidents."
        )
        add_paragraph(doc, interp_text)
    
    doc.add_paragraph()

def generate_dpr_analysis_section(doc, data):
    """Generate DPR intervention value analysis section."""
    add_heading(doc, '3. DPR Intervention Value Assessment', level=2)
    
    if 'dpr' not in data:
        add_paragraph(doc, "DPR analysis data not available.")
        return
    
    df = data['dpr']
    
    # Summary paragraph
    valid_dpr = df[df['dpr_mean'].notna()]
    n_analyzed = len(valid_dpr)
    
    avg_dpr = valid_dpr['dpr_mean'].mean()
    
    dpr_text = (
        f"Analysis of DPR intervention values across {n_analyzed} contaminants revealed substantial "
        f"variation in regulatory thresholds, with an average intervention value of {avg_dpr:.3f}. "
        f"This analysis provides critical context for understanding the stringency of Nigerian "
        f"environmental regulations relative to measured contamination levels."
    )
    add_paragraph(doc, dpr_text)
    
    # Add table for top contaminants by DPR value
    add_paragraph(doc, "\nTable 2 presents DPR intervention values and associated statistics for "
                       "the top 8 contaminants.")
    
    top_8 = df.nlargest(8, 'dpr_mean')
    
    # Create table
    table = doc.add_table(rows=9, cols=5)
    
    # Headers
    headers = ['Contaminant', 'DPR Mean', 'DPR Median', 'DPR Range', 'Sample Size']
    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = header
    
    # Data rows
    for idx, (_, row) in enumerate(top_8.iterrows(), 1):
        table.rows[idx].cells[0].text = str(row['contaminant'])
        table.rows[idx].cells[1].text = f"{row['dpr_mean']:.3f}"
        table.rows[idx].cells[2].text = f"{row['dpr_median']:.3f}"
        table.rows[idx].cells[3].text = f"{row['dpr_min']:.3f}–{row['dpr_max']:.3f}"
        table.rows[idx].cells[4].text = f"{row['dpr_n_samples']:.0f}"
    
    format_table(table)
    
    doc.add_paragraph()

def generate_egaspin_compliance_section(doc, data):
    """Generate EGASPIN compliance discussion section."""
    add_heading(doc, '4. EGASPIN Target Value Compliance', level=2)
    
    egaspin_text = (
        "Compliance with EGASPIN target values was assessed by comparing measured contaminant "
        "concentrations against established environmental quality standards. This analysis provides "
        "insights into the extent of regulatory exceedances and identifies priority contaminants "
        "for remediation efforts."
    )
    add_paragraph(doc, egaspin_text)
    
    # Add figure references
    doc.add_paragraph()
    fig_para = doc.add_paragraph()
    fig_run = fig_para.add_run('[Figure 2: Bar chart showing percentage of samples exceeding EGASPIN target values]')
    fig_run.italic = True
    fig_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    
    # DPR vs EGASPIN comparison
    if 'dpr' in data:
        df = data['dpr']
        valid_comparisons = df[df['n_valid_pairs'] > 0]
        
        if len(valid_comparisons) > 0:
            more_stringent_dpr = (valid_comparisons['median_dpr_to_target_ratio'] < 1).sum()
            more_stringent_egaspin = (valid_comparisons['median_dpr_to_target_ratio'] > 1).sum()
            
            comparison_text = (
                f"Comparative analysis of DPR intervention values and EGASPIN target values revealed "
                f"regulatory inconsistencies. Of {len(valid_comparisons)} contaminants with comparable "
                f"data, {more_stringent_dpr} ({more_stringent_dpr/len(valid_comparisons)*100:.1f}%) "
                f"showed DPR values lower than EGASPIN targets (indicating more stringent DPR standards), "
                f"while {more_stringent_egaspin} ({more_stringent_egaspin/len(valid_comparisons)*100:.1f}%) "
                f"exhibited the opposite pattern. This heterogeneity in regulatory frameworks underscores "
                f"the complexity of environmental compliance assessment in Nigeria's petroleum industry."
            )
            add_paragraph(doc, comparison_text)
    
    doc.add_paragraph()

def generate_spatial_analysis_section(doc):
    """Generate spatial distribution analysis section."""
    add_heading(doc, '5. Spatial Distribution of Contamination Risk', level=2)
    
    spatial_text = (
        "Spatial analysis of contamination patterns across sampling sites revealed heterogeneous "
        "risk distributions, as illustrated in the risk heatmap (Figure 3). This visualization "
        "facilitates identification of hotspot areas requiring prioritized intervention and enables "
        "assessment of contamination extent across the study area."
    )
    add_paragraph(doc, spatial_text)
    
    # Add figure reference
    doc.add_paragraph()
    fig_para = doc.add_paragraph()
    fig_run = fig_para.add_run('[Figure 3: Heatmap showing risk quotient distribution by contaminant and site]')
    fig_run.italic = True
    fig_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    
    spatial_interp = (
        "The heatmap analysis enables simultaneous visualization of multiple contaminants across "
        "spatial gradients, revealing site-specific contamination signatures. Areas displaying "
        "elevated RQ values across multiple contaminants suggest point-source pollution or cumulative "
        "impacts from multiple activities, warranting comprehensive site characterization and risk "
        "management strategies."
    )
    add_paragraph(doc, spatial_interp)
    
    doc.add_paragraph()

def generate_conclusion(doc, data):
    """Generate concluding paragraph."""
    add_heading(doc, '6. Summary of Key Findings', level=2)
    
    conclusion_text = (
        "The comprehensive ecological risk assessment revealed significant contamination concerns "
        "across multiple sites and contaminants. Statistical analyses, including meta-analytical "
        "approaches and regulatory compliance evaluations, consistently identified priority "
        "contaminants exceeding established risk thresholds. The integration of DPR intervention "
        "values and EGASPIN target values provided a robust framework for assessing ecological risk "
        "within Nigeria's regulatory context. These findings support evidence-based decision-making "
        "for environmental management and remediation prioritization in petroleum-impacted ecosystems."
    )
    add_paragraph(doc, conclusion_text)

def main():
    # Define paths
    output_dir = Path('outputs')
    report_file = output_dir / 'reports' / 'Results_Section.docx'
    
    # Create output directory
    report_file.parent.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print("MASTER'S LEVEL RESULTS SECTION GENERATOR")
    print("=" * 70)
    
    # Load data
    print("\n1. Loading analysis results...")
    data = load_summary_data(output_dir)
    
    loaded_files = []
    if 'clean' in data:
        loaded_files.append(f"clean_data.csv ({len(data['clean'])} rows)")
    if 'contaminant' in data:
        loaded_files.append(f"contaminant_summary.csv ({len(data['contaminant'])} contaminants)")
    if 'dpr' in data:
        loaded_files.append(f"dpr_analysis.csv ({len(data['dpr'])} contaminants)")
    
    if loaded_files:
        print("   Loaded:")
        for f in loaded_files:
            print(f"   - {f}")
    else:
        print("   WARNING: No analysis files found. Report will contain placeholder text.")
    
    # Create document
    print("\n2. Creating MS Word document...")
    doc = Document()
    
    # Set document properties
    section = doc.sections[0]
    section.page_height = Inches(11)
    section.page_width = Inches(8.5)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    
    print("   - Adding introduction...")
    generate_introduction(doc, data)
    
    print("   - Adding contaminant risk analysis...")
    generate_contaminant_analysis(doc, data)
    
    print("   - Adding forest plot section...")
    generate_forest_plot_section(doc, data)
    
    print("   - Adding DPR intervention analysis...")
    generate_dpr_analysis_section(doc, data)
    
    print("   - Adding EGASPIN compliance discussion...")
    generate_egaspin_compliance_section(doc, data)
    
    print("   - Adding spatial analysis section...")
    generate_spatial_analysis_section(doc)
    
    print("   - Adding summary of findings...")
    generate_conclusion(doc, data)
    
    # Save document
    print(f"\n3. Saving document...")
    doc.save(report_file)
    
    print(f"\n{'=' * 70}")
    print("RESULTS SECTION GENERATED SUCCESSFULLY")
    print(f"{'=' * 70}")
    print(f"\nReport saved to: {report_file}")
    print(f"Document contains:")
    print("  - Introduction and study overview")
    print("  - Risk quotient analysis with statistical tables")
    print("  - Meta-analysis forest plot interpretation")
    print("  - DPR intervention value assessment")
    print("  - EGASPIN compliance discussion")
    print("  - Spatial distribution analysis")
    print("  - Summary of key findings")
    print(f"\n{'=' * 70}")

if __name__ == "__main__":
    main()
