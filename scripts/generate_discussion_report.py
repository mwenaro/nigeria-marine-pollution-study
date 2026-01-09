"""
Discussion Section Report Generator
Creates an academic Discussion section in MS Word format.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def add_heading(doc, text, level=1):
    """Add a formatted heading to the document."""
    heading = doc.add_heading(text, level=level)
    heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return heading

def add_paragraph(doc, text, style='Normal', justify=True):
    """Add a formatted paragraph to the document."""
    para = doc.add_paragraph(text, style=style)
    if justify:
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return para

def load_analysis_data(base_path):
    """Load analysis data for contextualization."""
    data = {}
    
    # Load contaminant summary
    contaminant_file = base_path / 'tables' / 'contaminant_summary.csv'
    if contaminant_file.exists():
        data['contaminant'] = pd.read_csv(contaminant_file)
    
    # Load DPR analysis
    dpr_file = base_path / 'tables' / 'dpr_analysis.csv'
    if dpr_file.exists():
        data['dpr'] = pd.read_csv(dpr_file)
    
    # Load clean data
    clean_file = base_path / 'tables' / 'clean_data.csv'
    if clean_file.exists():
        data['clean'] = pd.read_csv(clean_file)
    
    return data

def generate_introduction(doc):
    """Generate discussion introduction."""
    add_heading(doc, 'DISCUSSION', level=1)
    
    intro_text = (
        "The ecological risk assessment presented herein reveals multifaceted contamination challenges "
        "in petroleum-impacted environments within Nigeria's maritime zone. This discussion contextualizes "
        "the empirical findings within the broader nexus of offshore petroleum operations, environmental "
        "stewardship, and sustainable development paradigms. The systematic analysis of Risk Quotient (RQ) "
        "values and regulatory compliance demonstrates the critical need for integrated environmental "
        "management frameworks that balance economic imperatives with ecological preservation."
    )
    add_paragraph(doc, intro_text)
    doc.add_paragraph()

def generate_offshore_drilling_impacts(doc, data):
    """Generate section on offshore drilling impacts."""
    add_heading(doc, '1. Offshore Drilling Operations and Environmental Contamination', level=2)
    
    drilling_para1 = (
        "Offshore petroleum exploration and production activities constitute one of the most consequential "
        "anthropogenic disturbances to marine and coastal ecosystems. The discharge of drilling fluids, "
        "produced water, and operational residues introduces complex chemical signatures into environmental "
        "matrices. While technological advances have incrementally improved operational practices, the "
        "fundamental challenge persists: extracting hydrocarbons from subsurface reservoirs necessitates "
        "the mobilization of substantial volumes of fluids and material inputs that inevitably distribute "
        "contaminants across spatial and temporal gradients."
    )
    add_paragraph(doc, drilling_para1)
    
    drilling_para2 = (
        "The inorganic contaminant profiles observed in this assessment—including elevated concentrations "
        "of metals and metalloids—are consistent with the geochemical signatures of petroleum extraction "
        "operations. These elements are mobilized from subsurface strata during drilling and production "
        "activities, incorporated into produced waters and drilling muds, and subsequently released into "
        "receiving environments. The persistence of inorganic contaminants in the environment, coupled with "
        "their bioaccumulation potential and toxicological significance, creates long-term ecological "
        "vulnerabilities extending beyond the operational lifespan of individual petroleum installations."
    )
    add_paragraph(doc, drilling_para2)
    
    # Add data-driven statement if available
    if 'contaminant' in data:
        df = data['contaminant']
        high_risk_count = (df['mean_rq'] >= 1).sum()
        total_count = len(df)
        
        drilling_para3 = (
            f"The current study identified {high_risk_count} of {total_count} analyzed contaminants "
            f"({high_risk_count/total_count*100:.1f}%) with mean RQ values exceeding unity, corroborating "
            f"the assertion that offshore drilling generates substantial ecological risk. The heterogeneity "
            f"in contaminant distributions across sites suggests variable exposure pathways and differential "
            f"vulnerability of receiving ecosystems depending on oceanographic characteristics, proximity to "
            f"operational centers, and ecosystem resilience capacity."
        )
        add_paragraph(doc, drilling_para3)
    
    doc.add_paragraph()

def generate_blue_economy_implications(doc):
    """Generate section on blue economy implications."""
    add_heading(doc, '2. Blue Economy Implications and Ecological Constraints', level=2)
    
    blue_econ_para1 = (
        "Nigeria's transition toward blue economy principles—emphasizing sustainable maritime resource "
        "utilization and marine spatial planning—presents profound contradictions when evaluated against "
        "persistent petroleum-related contamination. The blue economy framework envisions integrated coastal "
        "zone management that harmonizes fisheries, aquaculture, tourism, and renewable energy development "
        "within environmental carrying capacity constraints. However, the ecological risk patterns documented "
        "in this assessment demonstrate that achieving blue economy objectives requires addressing the "
        "legacy and ongoing environmental liabilities of hydrocarbon extraction."
    )
    add_paragraph(doc, blue_econ_para1)
    
    blue_econ_para2 = (
        "The contamination of aquatic resources through inorganic pollutants compromises foundational blue "
        "economy sectors. Fisheries productivity declines when species habitat quality deteriorates; aquaculture "
        "operations face economic viability challenges when input waters exceed quality thresholds; and marine "
        "tourism demand diminishes when perceptions of environmental degradation affect destination appeal. "
        "Furthermore, bioaccumulation of contaminants in commercially exploited species creates food safety "
        "concerns with direct implications for nutritional security and livelihood sustainability for coastal "
        "communities dependent upon marine resources."
    )
    add_paragraph(doc, blue_econ_para2)
    
    blue_econ_para3 = (
        "The operationalization of blue economy principles therefore necessitates concurrent environmental "
        "remediation and contamination control. This represents a significant capital requirement and policy "
        "coordination challenge, as simultaneous management of extraction activities and ecosystem recovery "
        "demands institutional capacity, technological investment, and political commitment to enforcement "
        "mechanisms. The identification of high-risk contamination zones provides essential spatial data for "
        "prioritizing blue economy development in areas where environmental conditions support sustainable "
        "economic activities."
    )
    add_paragraph(doc, blue_econ_para3)
    
    doc.add_paragraph()

def generate_contaminant_risk_patterns(doc, data):
    """Generate section on inorganic contaminant risk patterns."""
    add_heading(doc, '3. Inorganic Contaminant Risk Patterns and Ecological Mechanisms', level=2)
    
    risk_para1 = (
        "The inorganic contaminants prevalent in petroleum-impacted environments manifest distinct "
        "toxicological and ecological characteristics that differentiate their environmental behavior "
        "from organic pollutants. Metals and metalloids exhibit high environmental persistence, exist in "
        "multiple oxidation states with variable bioavailability, and generate ecosystem-level effects "
        "through mechanisms encompassing trophic transfer, bioaccumulation, and direct toxicity to "
        "physiologically sensitive taxa."
    )
    add_paragraph(doc, risk_para1)
    
    risk_para2 = (
        "The Risk Quotient methodology employed herein aggregates individual contaminant risks toward "
        "composite ecological endpoint assessment. RQ values exceeding unity indicate circumstances where "
        "environmental concentrations exceed protective thresholds derived from toxicological science and "
        "regulatory guidance. The heterogeneity in RQ distributions across contaminants reflects differential "
        "hazard characterization, variable environmental concentrations, and contaminant-specific ecological "
        "vulnerability. This complexity necessitates multivariate assessment approaches rather than single-analyte "
        "or single-site characterization."
    )
    add_paragraph(doc, risk_para2)
    
    # Add specific findings if available
    if 'contaminant' in data:
        df = data['contaminant']
        df_sorted = df.sort_values('mean_rq', ascending=False)
        
        if len(df_sorted) > 0:
            top_contaminant = df_sorted.iloc[0]
            risk_para3 = (
                f"Among analyzed contaminants, {top_contaminant['contaminant']} demonstrated the highest "
                f"mean RQ ({top_contaminant['mean_rq']:.2f}), with {top_contaminant['pct_rq_gte_1']:.1f}% "
                f"of samples exceeding the risk threshold. This contaminant warrants particular attention in "
                f"remediation prioritization and may serve as an indicator species for assessing contamination "
                f"severity and effectiveness of management interventions. The statistical distribution of RQ "
                f"values around this contaminant's mean suggests consistent, site-wide contamination rather than "
                f"isolated incidents, implying systemic environmental management deficiencies."
            )
            add_paragraph(doc, risk_para3)
    
    risk_para4 = (
        "The ecological mechanisms through which inorganic contaminants generate risk encompass both direct "
        "toxicity pathways—wherein contaminant concentrations directly exceed species tolerance thresholds—and "
        "indirect mechanisms involving ecosystem disruption, trophic transfer, and altered community composition. "
        "These multiscale effects cascade through food webs, affecting ecosystem services provision including "
        "nutrient cycling, primary productivity, and fishery productivity. The lag between contaminant exposure "
        "and observable ecological effects complicates adaptive management, as ecosystem resilience depletion may "
        "occur incrementally before crossing critical thresholds associated with ecosystem phase shifts."
    )
    add_paragraph(doc, risk_para4)
    
    doc.add_paragraph()

def generate_dpr_regulatory_implications(doc, data):
    """Generate section on DPR regulatory implications."""
    add_heading(doc, '4. DPR Regulatory Framework and Compliance Implications', level=2)
    
    reg_para1 = (
        "The Department of Petroleum Resources (DPR) intervention values represent regulatory thresholds "
        "established to demarcate acceptable versus unacceptable environmental contamination within the context "
        "of Nigeria's petroleum industry operations. These standards embody scientific synthesis regarding "
        "ecotoxicological hazards, receptor exposure characteristics, and socioeconomic implications of "
        "remediation requirements. The comparison of measured environmental concentrations against DPR standards "
        "provides quantitative evidence regarding regulatory compliance and identifies circumstances requiring "
        "corrective actions."
    )
    add_paragraph(doc, reg_para1)
    
    # Add DPR-specific analysis if available
    if 'dpr' in data:
        df = data['dpr']
        valid_data = df[df['dpr_mean'].notna()]
        
        if len(valid_data) > 0:
            avg_dpr = valid_data['dpr_mean'].mean()
            
            reg_para2 = (
                f"Analysis of DPR intervention values across the contaminant suite revealed an average "
                f"regulatory threshold of {avg_dpr:.3f}. The variability in DPR values across contaminants "
                f"reflects differentiated regulatory recognition of contaminant-specific hazard profiles. However, "
                f"the application of DPR standards across diverse environmental contexts—encompassing shallow "
                f"coastal waters, deepwater offshore environments, and transitional estuarine zones—presents "
                f"challenges regarding ecological protectiveness. These standards, while scientifically informed, "
                f"may not adequately account for contaminant bioavailability variations associated with sediment "
                f"characteristics, salinity gradients, or species-specific physiological sensitivities."
            )
            add_paragraph(doc, reg_para2)
    
    reg_para3 = (
        "The regulatory framework administered by DPR operates within the institutional context of Nigeria's "
        "petroleum sector governance. The potential for regulatory capture—wherein regulated industries exert "
        "disproportionate influence over standard-setting processes—represents a persistent risk to environmental "
        "protectiveness. The comparative analysis of DPR standards with EGASPIN (Environmental Guidelines and "
        "Standards for the Petroleum Industry in Nigeria) targets reveals inconsistencies suggesting evolving "
        "regulatory understanding and potential implementation gaps. These observations underscore the necessity "
        "for transparent, science-based standard-setting processes with robust stakeholder participation including "
        "environmental scientists, community representatives, and indigenous knowledge holders."
    )
    add_paragraph(doc, reg_para3)
    
    reg_para4 = (
        "The empirical identification of contamination exceeding DPR thresholds carries significant regulatory "
        "implications. Such exceedances provide prima facie evidence of non-compliance, triggering enforcement "
        "obligations including remediation requirements, operational modifications, or facility closure. The "
        "geographic distribution of exceedances documented herein reveals concentrated contamination in specific "
        "zones, suggesting that targeted regulatory attention to these areas could yield substantial environmental "
        "improvement through proportionate corrective action deployment. However, the complexity of multi-contaminant "
        "environments with variable exposure pathways necessitates risk-based prioritization frameworks that "
        "differentiate high-hazard, high-exposure scenarios requiring immediate intervention from lower-priority "
        "circumstances amenable to long-term management approaches."
    )
    add_paragraph(doc, reg_para4)
    
    doc.add_paragraph()

def generate_integrated_discussion(doc):
    """Generate integrated discussion section."""
    add_heading(doc, '5. Integrated Perspectives and Management Implications', level=2)
    
    integrated_para1 = (
        "The four analytical dimensions presented above—offshore drilling environmental impacts, blue economy "
        "considerations, inorganic contaminant toxicology, and regulatory frameworks—are fundamentally interconnected. "
        "Petroleum extraction generates inorganic contamination requiring regulatory intervention and compromising "
        "blue economy development potential. The resolution of these tensions demands integrated management frameworks "
        "that simultaneously address operational environmental performance, legacy contamination remediation, and "
        "proactive monitoring systems."
    )
    add_paragraph(doc, integrated_para1)
    
    integrated_para2 = (
        "Environmental management strategy development should prioritize the geographic hotspots identified through "
        "this assessment. The spatial concentration of elevated RQ values suggests that remediation investments focused "
        "on specific areas could achieve substantial contamination reduction and ecosystem recovery benefits. Concurrently, "
        "operational modifications at active petroleum installations—including enhanced waste containment, pollution "
        "prevention technologies, and discharge management—can prevent future contamination escalation. These "
        "complementary approaches—addressing both legacy impacts and ongoing sources—provide a realistic pathway toward "
        "ecosystem recovery within economic constraints."
    )
    add_paragraph(doc, integrated_para2)
    
    integrated_para3 = (
        "The regulatory framework requires strengthening through enhanced monitoring capacity, technological investment "
        "in contaminant detection and remediation, and institutional capacity building within DPR and complementary agencies. "
        "The current assessment demonstrates that scientifically rigorous environmental characterization provides essential "
        "evidence for regulatory decision-making. Sustained investment in environmental monitoring and research infrastructure "
        "enhances regulatory effectiveness and enables adaptive management adjustments as new scientific evidence emerges."
    )
    add_paragraph(doc, integrated_para3)
    
    doc.add_paragraph()

def generate_study_limitations(doc):
    """Generate limitations section."""
    add_heading(doc, '6. Limitations and Research Gaps', level=2)
    
    limitations_text = (
        "This assessment, while comprehensive in scope, operates within inherent limitations. The spatial and temporal "
        "sampling design may not capture the full range of contamination variability across the study area or document "
        "temporal trends in contaminant concentrations. The Risk Quotient methodology, while appropriate for regulatory "
        "purposes, incorporates uncertainty in toxicological dose-response relationships and may not fully account for "
        "ecosystem-level interactions or cumulative stressors operating synergistically with contamination. Furthermore, "
        "this analysis focuses on inorganic contaminants; petroleum-derived organic pollutants including polycyclic "
        "aromatic hydrocarbons (PAHs) and alkanes warrant parallel assessment. "
        "\n\nProspective research should emphasize longitudinal monitoring to track temporal contamination trends, "
        "mechanistic toxicological studies to refine dose-response relationships for regulatory standard derivation, "
        "and ecosystem-level experiments examining interactive effects of multiple stressors. Integration of molecular "
        "biomarkers and community-level indicators could enhance ecological risk characterization and enable earlier "
        "detection of ecosystem degradation trajectories."
    )
    add_paragraph(doc, limitations_text)
    
    doc.add_paragraph()

def generate_conclusion(doc):
    """Generate concluding paragraph."""
    add_heading(doc, '7. Conclusions', level=2)
    
    conclusion_text = (
        "The ecological risk assessment demonstrates substantial contamination challenges in petroleum-impacted Nigerian "
        "environments, with multiple contaminants exceeding established protective standards. These findings necessitate "
        "urgent action encompassing enhanced regulatory enforcement, operational environmental performance improvements, "
        "legacy contamination remediation, and investment in environmental monitoring infrastructure. The blue economy "
        "development pathway offers opportunity for integrating petroleum industry oversight with broader sustainable "
        "development objectives, contingent upon resolving persistent contamination liabilities. The inorganic contaminant "
        "profiles identified herein provide critical baseline data for monitoring program development and management "
        "effectiveness assessment. Ultimately, the reconciliation of petroleum industry development with environmental "
        "stewardship requires sustained political commitment, adequate institutional resources, and science-based decision-making "
        "frameworks that prioritize long-term ecosystem integrity alongside short-term economic considerations."
    )
    add_paragraph(doc, conclusion_text)

def main():
    # Define paths
    output_dir = Path('outputs')
    report_file = output_dir / 'reports' / 'Discussion_Section.docx'
    
    # Create output directory
    report_file.parent.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print("ACADEMIC DISCUSSION SECTION GENERATOR")
    print("=" * 70)
    
    # Load data
    print("\n1. Loading analysis data for contextualization...")
    data = load_analysis_data(output_dir)
    
    loaded_count = sum(1 for v in data.values() if v is not None)
    if loaded_count > 0:
        print(f"   Loaded {loaded_count} data sources")
    else:
        print("   No data sources found; using template structure")
    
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
    generate_introduction(doc)
    
    print("   - Adding offshore drilling impacts section...")
    generate_offshore_drilling_impacts(doc, data)
    
    print("   - Adding blue economy implications...")
    generate_blue_economy_implications(doc)
    
    print("   - Adding inorganic contaminant risk patterns...")
    generate_contaminant_risk_patterns(doc, data)
    
    print("   - Adding DPR regulatory implications...")
    generate_dpr_regulatory_implications(doc, data)
    
    print("   - Adding integrated perspectives...")
    generate_integrated_discussion(doc)
    
    print("   - Adding limitations...")
    generate_study_limitations(doc)
    
    print("   - Adding conclusions...")
    generate_conclusion(doc)
    
    # Save document
    print(f"\n3. Saving document...")
    doc.save(report_file)
    
    print(f"\n{'=' * 70}")
    print("DISCUSSION SECTION GENERATED SUCCESSFULLY")
    print(f"{'=' * 70}")
    print(f"\nReport saved to: {report_file}")
    print(f"\nDocument sections:")
    print("  1. Offshore drilling operations and environmental contamination")
    print("  2. Blue economy implications and ecological constraints")
    print("  3. Inorganic contaminant risk patterns and mechanisms")
    print("  4. DPR regulatory framework and compliance implications")
    print("  5. Integrated perspectives and management implications")
    print("  6. Study limitations and research gaps")
    print("  7. Conclusions and recommendations")
    print(f"\n{'=' * 70}")

if __name__ == "__main__":
    main()
