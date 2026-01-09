#!/bin/bash

set -e  # Exit on any error

echo "========================================================================="
echo "ECOLOGICAL RISK ASSESSMENT - COMPLETE ANALYSIS PIPELINE"
echo "========================================================================="
echo ""

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed. Please install Python 3."
    exit 1
fi

echo "Step 0: Setting up Python virtual environment..."
echo "========================================================================="

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv 2>&1
    if [ ! -d "venv/bin" ]; then
        echo "✗ Error creating virtual environment"
        echo "Attempting alternative method..."
        python3 -m venv --copies venv 2>&1
        if [ ! -d "venv/bin" ]; then
            echo "✗ Failed to create virtual environment"
            exit 1
        fi
    fi
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Use venv's Python directly by default
VENV_PY="venv/bin/python"
PY_BIN="$VENV_PY"
USE_SYSTEM_PY=0

echo "Bootstrapping pip inside the virtual environment..."
# Try to ensure pip is available inside the venv
"$VENV_PY" -m ensurepip --upgrade >/dev/null 2>&1 || true

# Check if pip is now available in venv
if ! "$VENV_PY" -m pip --version >/dev/null 2>&1; then
    echo "Pip not available in venv. Attempting to install Python venv support system-wide..."
    if command -v apt-get >/dev/null 2>&1; then
        echo "Installing 'python3-venv' (and 'python3-full' if needed) via apt..."
        if sudo -n true 2>/dev/null; then SUDO="sudo"; else SUDO=""; fi
        $SUDO apt-get update -qq || true
        $SUDO apt-get install -y -qq python3-venv python3-full || $SUDO apt-get install -y -qq python3-venv || true
        # Recreate venv and retry ensurepip
        rm -rf venv
        python3 -m venv venv || python3 -m venv --copies venv
        VENV_PY="venv/bin/python"
        PY_BIN="$VENV_PY"
        echo "Retrying pip bootstrap inside venv..."
        "$VENV_PY" -m ensurepip --upgrade >/dev/null 2>&1 || true
    else
        echo "apt-get not available. Will fallback to system Python packages."
    fi
fi

# If pip still isn't available, fallback to system Python + apt packages
if ! "$VENV_PY" -m pip --version >/dev/null 2>&1; then
    echo "Falling back to system Python and Debian-packaged dependencies..."
    USE_SYSTEM_PY=1
    PY_BIN="python3"
    if command -v apt-get >/dev/null 2>&1; then
        if sudo -n true 2>/dev/null; then SUDO="sudo"; else SUDO=""; fi
        $SUDO apt-get update -qq || true
        echo "Installing system Python packages: pandas, numpy, scipy, matplotlib, seaborn, scikit-learn, openpyxl, python-docx"
        $SUDO apt-get install -y -qq \
            python3-pandas python3-numpy python3-scipy python3-matplotlib \
            python3-seaborn python3-sklearn python3-openpyxl python3-docx || {
            echo "✗ Failed to install system Python packages via apt."
            echo "Please run the pipeline with sudo, or install packages manually, then re-run."
            exit 1
        }
        echo "✓ System Python packages installed"
    else
        echo "✗ Neither pip in venv nor apt-get available for dependencies."
        echo "Please install dependencies manually and re-run."
        exit 1
    fi
else
    echo "Installing required Python packages into venv..."
    # Upgrade pip, setuptools, and wheel inside venv
    "$VENV_PY" -m pip install --upgrade pip setuptools wheel -q || true
    # Install required packages inside venv - with fallback to apt if pip fails
    "$VENV_PY" -m pip install pandas numpy scipy matplotlib seaborn scikit-learn openpyxl python-docx -q 2>/dev/null || {
        echo "Note: pip installation had issues (likely network). Falling back to system packages via apt..."
        USE_SYSTEM_PY=1
        PY_BIN="python3"
        if command -v apt-get >/dev/null 2>&1; then
            if sudo -n true 2>/dev/null; then SUDO="sudo"; else SUDO=""; fi
            $SUDO apt-get update -qq || true
            echo "Installing system Python packages..."
            $SUDO apt-get install -y -qq \
                python3-pandas python3-numpy python3-scipy python3-matplotlib \
                python3-seaborn python3-sklearn python3-openpyxl python3-docx 2>&1 | grep -v "^Get:" | grep -v "^Reading" | grep -v "^Building" || true
            echo "✓ Switched to system Python packages"
        else
            echo "✗ Neither pip in venv nor apt-get available for dependencies."
            exit 1
        fi
    }
    if [ $USE_SYSTEM_PY -eq 0 ]; then
        echo "✓ All packages installed successfully in venv"
    fi
fi

echo ""
echo "========================================================================="
echo "Step 1: Loading and Cleaning Data"
echo "========================================================================="
# This step reads the raw Excel file from data-sources/meta-analysis-data-source.xlsx
# and performs comprehensive data cleaning:
#   - Normalizes column names (lowercase, underscores)
#   - Converts numeric columns (DPR_intervention_value, value_of_contaminant, target_value, RQ)
#   - Flags zero values as valid measurements (not missing data)
#   - Removes duplicate rows
#   - Outputs: outputs/tables/clean_data.csv (536 cleaned records, 9 columns)
"$PY_BIN" scripts/load_and_clean.py
if [ $? -eq 0 ]; then
    echo "✓ Data loading and cleaning completed"
else
    echo "✗ Error in data loading and cleaning"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "Step 2: Contaminant Statistical Analysis"
echo "=========================================================================="
# Groups cleaned data by contaminant and computes statistical metrics:
#   - Mean RQ (Risk Quotient)
#   - Standard deviation and standard error
#   - 95% confidence interval using t-distribution
#   - Percentage of samples where RQ >= 1 (risk threshold)
#   - Outputs: outputs/tables/contaminant_summary.csv (19 contaminants analyzed)
"$PY_BIN" scripts/contaminant_analysis.py
if [ $? -eq 0 ]; then
    echo "✓ Contaminant analysis completed"
else
    echo "✗ Error in contaminant analysis"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "Step 3: DPR Intervention Value Analysis"
echo "=========================================================================="
# Analyzes DPR (Dredged material Potentially Risky) intervention values and EGASPIN target values:
#   - Computes descriptive statistics for DPR values per contaminant (mean, median, min, max, quartiles)
#   - Computes EGASPIN target value statistics
#   - Compares DPR vs Target (ratios, counts where DPR > Target or DPR < Target)
#   - Identifies regulatory stringency patterns
#   - Outputs: outputs/tables/dpr_analysis.csv (regulatory framework assessment)
"$PY_BIN" scripts/dpr_analysis.py
if [ $? -eq 0 ]; then
    echo "✓ DPR analysis completed"
else
    echo "✗ Error in DPR analysis"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "Step 4: Meta-Analysis Forest Plot Generation"
echo "=========================================================================="
# Performs meta-analysis treatment of site RQ data as effect sizes:
#   - Calculates pooled mean RQ per contaminant with 95% confidence intervals
#   - Generates forest plot visualization with:
#     • Point estimates (circles) sized by number of sites
#     • Error bars showing 95% confidence intervals
#     • Vertical reference line at RQ = 1 (risk threshold)
#   - Identifies contaminants with CI entirely above threshold (high risk)
#   - Outputs: outputs/plots/forest_plot.png
"$PY_BIN" scripts/forest_plot.py
if [ $? -eq 0 ]; then
    echo "✓ Forest plot generation completed"
else
    echo "✗ Error in forest plot generation"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "Step 5: Visualization - Boxplot"
echo "=========================================================================="
# Creates boxplot showing RQ distribution by contaminant:
#   - Displays median, quartiles, outliers for each contaminant
#   - Sorted by median RQ (descending) - highest risk contaminants first
#   - Limited to top 20 contaminants for readability
#   - Red reference line at RQ = 1
#   - Shaded high-risk region (RQ > 1)
#   - Outputs: outputs/plots/rq_boxplot.png
"$PY_BIN" scripts/plot_boxplot.py
if [ $? -eq 0 ]; then
    echo "✓ Boxplot generated"
else
    echo "✗ Error generating boxplot"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "Step 6: Visualization - EGASPIN Exceedance Bar Chart"
echo "=========================================================================="
# Generates horizontal bar chart of EGASPIN target exceedance:
#   - Shows % of samples exceeding EGASPIN target per contaminant
#   - Color-coded severity:
#     • Dark red: >75% exceedance (critical)
#     • Orange-red: 50-75% (high)
#     • Orange: 25-50% (moderate)
#     • Blue: <25% (low)
#   - 50% threshold reference line
#   - Sample count labels on bars
#   - Outputs: outputs/plots/egaspin_exceedance.png
"$PY_BIN" scripts/plot_exceedance.py
if [ $? -eq 0 ]; then
    echo "✓ Exceedance bar chart generated"
else
    echo "✗ Error generating exceedance bar chart"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "Step 7: Visualization - DPR vs RQ Scatter Plot"
echo "=========================================================================="
# Creates scatter plot analyzing relationship between DPR and RQ:
#   - X-axis: DPR intervention value, Y-axis: Risk Quotient (RQ)
#   - Color-coded by contaminant type
#   - Linear regression line with R² and p-value
#   - RQ = 1 reference line (risk threshold)
#   - Shaded high-risk region (RQ > 1)
#   - Shows correlation between regulatory standard and observed risk
#   - Outputs: outputs/plots/dpr_vs_rq_scatter.png
"$PY_BIN" scripts/plot_scatter.py
if [ $? -eq 0 ]; then
    echo "✓ Scatter plot generated"
else
    echo "✗ Error generating scatter plot"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "Step 8: Visualization - Risk Heatmap"
echo "=========================================================================="
# Generates 2D heatmap of RQ by contaminant × site:
#   - Custom colormap: blue (low RQ) → white (RQ = 1) → red (high RQ)
#   - Sorted by mean RQ on both axes for pattern recognition
#   - Limited to 30 contaminants × 40 sites for readability
#   - Displays spatial distribution of risk across sampling locations
#   - Identifies hotspots and patterns
#   - Outputs: outputs/plots/risk_heatmap.png
"$PY_BIN" scripts/plot_heatmap.py
if [ $? -eq 0 ]; then
    echo "✓ Heatmap generated"
else
    echo "✗ Error generating heatmap"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "Step 9: Generating Results Section Report"
echo "=========================================================================="
# Generates Master's-level Results section in MS Word format:
#   - Loads all statistical analysis and visualization outputs
#   - Creates professional academic document with:
#     • Study overview and dataset description
#     • Table 1: Top 10 contaminants with RQ statistics
#     • Forest plot interpretation
#     • DPR intervention value assessment
#     • EGASPIN compliance discussion
#     • Spatial analysis summary
#     • Key findings synthesis
#   - Professional formatting (fonts, styles, table layouts)
#   - Figure/table cross-references
#   - Outputs: outputs/reports/Results_Section.docx
"$PY_BIN" scripts/generate_results_report.py
if [ $? -eq 0 ]; then
    echo "✓ Results section report generated"
else
    echo "✗ Error generating results report"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "Step 10: Generating Discussion Section Report"
echo "=========================================================================="
# Generates academic Discussion section in MS Word format:
#   - Contextualizes findings within literature and policy
#   - Six major sections:
#     1. Offshore drilling operations and environmental contamination
#     2. Blue economy implications and ecological constraints
#     3. Inorganic contaminant risk patterns and mechanisms
#     4. DPR regulatory framework and compliance implications
#     5. Integrated perspectives and management implications
#     6. Study limitations and research gaps
#   - Master's-level academic writing
#   - Professional MS Word formatting
#   - Outputs: outputs/reports/Discussion_Section.docx
"$PY_BIN" scripts/generate_discussion_report.py
if [ $? -eq 0 ]; then
    echo "✓ Discussion section report generated"
else
    echo "✗ Error generating discussion report"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "Step 11: Generating Conclusion and Policy Report"
echo "=========================================================================="
# Generates Conclusion and Policy Recommendations section in MS Word:
#   - Synthesis of key findings
#   - Six policy recommendation areas:
#     1. Enhanced operational environmental standards
#     2. Legacy contamination remediation strategies
#     3. Regulatory framework strengthening
#     4. Environmental monitoring systems improvement
#     5. Blue economy integration considerations
#     6. Research and development priorities
#   - Five regulatory implications components:
#     1. Immediate compliance requirements
#     2. Operational permit modifications
#     3. Standard-setting and framework development
#     4. Enforcement and accountability mechanisms
#     5. Multi-level governance coordination
#   - Actionable bullet-point format
#   - Outputs: outputs/reports/Conclusion_and_Policy.docx
"$PY_BIN" scripts/generate_conclusion_policy.py
if [ $? -eq 0 ]; then
    echo "✓ Conclusion and policy report generated"
else
    echo "✗ Error generating conclusion and policy report"
    exit 1
fi

echo ""
echo "=========================================================================="
echo "Step 12: Merging All Reports into Final Thesis"
echo "=========================================================================="
# Merges all three report sections into single comprehensive thesis document:
#   - Combines:
#     • Results_Section.docx
#     • Discussion_Section.docx
#     • Conclusion_and_Policy.docx
#   - Adds professional front matter:
#     • Title page
#     • Table of contents (auto-generated)
#     • Executive summary
#   - Preserves all formatting (fonts, colors, styles, tables, images)
#   - Adds page breaks between sections
#   - Final document ~38 pages, publication-ready
#   - Outputs: outputs/reports/Final_Thesis_Report.docx
"$PY_BIN" scripts/merge_reports.py
if [ $? -eq 0 ]; then
    echo "✓ Final thesis report generated"
else
    echo "✗ Error merging reports"
    exit 1
fi

echo ""
echo "========================================================================="
echo "PIPELINE COMPLETED SUCCESSFULLY!"
echo "========================================================================="
echo ""
echo "Generated outputs:"
echo "  Data Tables:"
echo "    • outputs/tables/clean_data.csv"
echo "    • outputs/tables/contaminant_summary.csv"
echo "    • outputs/tables/dpr_analysis.csv"
echo ""
echo "  Visualizations:"
echo "    • outputs/plots/forest_plot.png"
echo "    • outputs/plots/rq_boxplot.png"
echo "    • outputs/plots/egaspin_exceedance.png"
echo "    • outputs/plots/dpr_vs_rq_scatter.png"
echo "    • outputs/plots/risk_heatmap.png"
echo ""
echo "  Reports:"
echo "    • outputs/reports/Results_Section.docx"
echo "    • outputs/reports/Discussion_Section.docx"
echo "    • outputs/reports/Conclusion_and_Policy.docx"
echo "    • outputs/reports/Final_Thesis_Report.docx"
echo ""
echo "========================================================================="
echo "Total execution time: $(date)"
echo "========================================================================="
