"""
Conclusion and Policy Recommendations Report Generator
Creates Conclusion, Policy Recommendations, and Regulatory Implications sections in MS Word.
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

def add_bullet_point(doc, text):
    """Add a bullet point to the document."""
    para = doc.add_paragraph(text, style='List Bullet')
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

def generate_conclusion(doc, data):
    """Generate comprehensive conclusion section."""
    add_heading(doc, 'CONCLUSION', level=1)
    
    conclusion_para1 = (
        "This ecological risk assessment has systematically evaluated contamination patterns in "
        "petroleum-impacted environments within Nigeria's maritime zone, employing rigorous quantitative "
        "methodologies to characterize environmental hazards and assess regulatory compliance. The empirical "
        "evidence synthesized herein reveals a complex contamination landscape characterized by multiple "
        "inorganic contaminants exceeding established protective thresholds across distributed sampling sites."
    )
    add_paragraph(doc, conclusion_para1)
    
    # Add data-driven conclusion
    if 'contaminant' in data:
        df = data['contaminant']
        high_risk = (df['mean_rq'] >= 1).sum()
        total = len(df)
        
        conclusion_para2 = (
            f"The principal finding is unambiguous: {high_risk} of {total} analyzed contaminants "
            f"({high_risk/total*100:.1f}%) demonstrated mean Risk Quotient values exceeding unity, indicating "
            f"widespread ecological risk. Furthermore, {(df['pct_rq_gte_1'] > 50).sum()} contaminants exhibited "
            f"exceedance of risk thresholds in greater than 50% of samples, suggesting endemic contamination "
            f"rather than isolated incidents. These results establish a compelling case for urgent environmental "
            f"management intervention."
        )
        add_paragraph(doc, conclusion_para2)
    
    conclusion_para3 = (
        "The systematic comparison of measured concentrations with both DPR intervention values and EGASPIN "
        "target values reveals regulatory compliance failures. The spatial distribution of contamination hotspots "
        "provides essential targeting information for remediation prioritization. The meta-analytical forest plot "
        "assessment confirms consistency of risk signals across multiple sites, negating alternative hypotheses "
        "regarding localized contamination events or sampling artifacts."
    )
    add_paragraph(doc, conclusion_para3)
    
    conclusion_para4 = (
        "Beyond the technical environmental characterization, this assessment illuminates the tensions between "
        "petroleum industry development and environmental stewardship within Nigeria's blue economy framework. "
        "The contamination documented herein represents a substantial constraint on sustainable maritime development, "
        "compromising fisheries productivity, aquaculture viability, and tourism potential. The ecological carrying "
        "capacity for sustained petroleum extraction appears exceeded in several geographic zones, necessitating "
        "strategic reassessment of operational footprint and environmental management intensity."
    )
    add_paragraph(doc, conclusion_para4)
    
    conclusion_para5 = (
        "The institutional and regulatory dimensions merit particular emphasis. The existence of contamination "
        "exceeding DPR standards indicates deficiencies in operational environmental performance or enforcement "
        "capacity. The apparent regulatory inconsistencies between DPR and EGASPIN frameworks suggest governance "
        "fragmentation requiring reconciliation. The pathway forward demands integrated responses spanning "
        "operational improvements, legacy remediation, strengthened regulatory oversight, and enhanced environmental "
        "monitoring infrastructure."
    )
    add_paragraph(doc, conclusion_para5)
    
    doc.add_paragraph()

def generate_policy_recommendations(doc, data):
    """Generate policy recommendations section."""
    add_heading(doc, 'POLICY RECOMMENDATIONS', level=1)
    
    intro_text = (
        "Addressing the contamination challenges documented in this assessment requires coordinated policy "
        "actions spanning multiple institutional levels and incorporating diverse stakeholder perspectives. "
        "The following recommendations represent evidence-based approaches to mitigating ecological risk and "
        "advancing sustainable development objectives:"
    )
    add_paragraph(doc, intro_text)
    
    doc.add_paragraph()
    add_heading(doc, '1. Enhanced Operational Environmental Performance Standards', level=2)
    
    perf_text = (
        "Petroleum extraction operations must adopt environmentally protective practices that prevent "
        "future contamination escalation. Specific policy mechanisms include:"
    )
    add_paragraph(doc, perf_text)
    
    add_bullet_point(doc, 
        "Mandate implementation of Best Available Techniques (BAT) for pollution prevention and waste "
        "minimization, with enforcement mechanisms including facility audits, performance bonding, and "
        "operational permit revocation for non-compliance."
    )
    
    add_bullet_point(doc,
        "Establish quantitative discharge limits for inorganic contaminants in produced water and drilling "
        "fluid discharges, with limits derived from ecological risk assessment and set at concentrations "
        "protective of identified ecological endpoints."
    )
    
    add_bullet_point(doc,
        "Implement real-time environmental monitoring systems at petroleum facilities with automated reporting "
        "to regulatory authorities, enabling rapid detection of discharge exceedances and emergency response "
        "initiation."
    )
    
    add_bullet_point(doc,
        "Require environmental impact assessments for operational modifications, with particular emphasis on "
        "activities escalating environmental exposure such as deepwater drilling expansion or legacy field "
        "reactivation."
    )
    
    doc.add_paragraph()
    add_heading(doc, '2. Legacy Contamination Remediation Programs', level=2)
    
    legacy_text = (
        "The contamination identified in this assessment includes contributions from historical operations. "
        "Systematic remediation is essential for ecosystem recovery:"
    )
    add_paragraph(doc, legacy_text)
    
    add_bullet_point(doc,
        "Establish a prioritized remediation schedule targeting geographic hotspots identified through spatial "
        "analysis, with remediation intensity proportional to ecological risk severity and ecosystem recovery "
        "trajectory projections."
    )
    
    add_bullet_point(doc,
        "Implement sediment remediation protocols including dredging, capping, and in-situ chemical treatment "
        "approaches, with technology selection informed by site-specific contamination characteristics and "
        "ecosystem sensitivity."
    )
    
    add_bullet_point(doc,
        "Establish monitoring programs tracking remediation effectiveness with performance metrics including "
        "contaminant concentration reductions, ecosystem recovery indicators, and ecological community composition "
        "shifts reflecting contamination decline."
    )
    
    add_bullet_point(doc,
        "Implement financing mechanisms ensuring polluter responsibility for remediation costs, including "
        "environmental bonds, remediation fees, or trust funds securing long-term restoration investment."
    )
    
    doc.add_paragraph()
    add_heading(doc, '3. Regulatory Framework Strengthening and Integration', level=2)
    
    reg_text = (
        "Regulatory institutions require capacity enhancement and framework harmonization to ensure "
        "environmental protectiveness:"
    )
    add_paragraph(doc, reg_text)
    
    add_bullet_point(doc,
        "Harmonize DPR intervention values with EGASPIN standards and international best practice guidelines, "
        "ensuring regulatory consistency and eliminating gaps enabling non-compliance through regulatory arbitrage."
    )
    
    add_bullet_point(doc,
        "Establish an integrated environmental regulatory authority consolidating petroleum industry oversight "
        "with broader environmental management functions, reducing coordination delays and institutional fragmentation."
    )
    
    add_bullet_point(doc,
        "Invest in regulatory capacity building including personnel recruitment, laboratory infrastructure, "
        "monitoring technology acquisition, and professional training in environmental assessment methodologies."
    )
    
    add_bullet_point(doc,
        "Implement transparent enforcement protocols with clear consequences for regulatory non-compliance, "
        "including graduated enforcement responses (warnings, operational modifications, permits suspension, facility "
        "closure) proportionate to violation severity and compliance history."
    )
    
    add_bullet_point(doc,
        "Establish independent oversight mechanisms including environmental audits, citizen monitoring programs, "
        "and environmental accountability frameworks reducing regulatory capture risk."
    )
    
    doc.add_paragraph()
    add_heading(doc, '4. Environmental Monitoring and Information Systems', level=2)
    
    monitoring_text = (
        "Sustained environmental monitoring provides the evidentiary foundation for adaptive management and "
        "regulatory accountability:"
    )
    add_paragraph(doc, monitoring_text)
    
    add_bullet_point(doc,
        "Establish a comprehensive environmental monitoring network with geographic distribution covering "
        "high-risk contamination zones, pristine reference sites, and transitional areas, enabling spatial "
        "contamination pattern characterization."
    )
    
    add_bullet_point(doc,
        "Implement standardized sampling protocols, analytical methods, and quality assurance procedures ensuring "
        "data comparability across space and time, facilitating trend detection and inter-annual assessment."
    )
    
    add_bullet_point(doc,
        "Develop public information systems enabling transparent access to environmental monitoring data, "
        "remediation progress indicators, and regulatory compliance status, enhancing stakeholder engagement and "
        "institutional accountability."
    )
    
    add_bullet_point(doc,
        "Integrate ecological community monitoring (benthic fauna, fish populations, zooplankton assemblages) "
        "with chemical analysis, enabling ecosystem-level response assessment beyond contaminant concentration "
        "characterization."
    )
    
    doc.add_paragraph()
    add_heading(doc, '5. Blue Economy Integration and Sustainable Development Alignment', level=2)
    
    blue_text = (
        "Petroleum industry management must explicitly integrate with Nigeria's blue economy development strategy:"
    )
    add_paragraph(doc, blue_text)
    
    add_bullet_point(doc,
        "Designate contamination-sensitive blue economy zones (artisanal fisheries, aquaculture facilities, "
        "ecotourism sites) with enhanced environmental protection status requiring petroleum operations to meet "
        "higher protective standards or relocation away from incompatible uses."
    )
    
    add_bullet_point(doc,
        "Implement spatial planning frameworks delineating zones for alternative maritime uses where petroleum "
        "extraction is incompatible with ecosystem services provision or where contamination risks are unacceptably "
        "high."
    )
    
    add_bullet_point(doc,
        "Establish benefit-sharing mechanisms ensuring coastal communities directly affected by petroleum operations "
        "receive environmental compensation, remediation investments, and economic opportunities aligned with blue "
        "economy sectors."
    )
    
    add_bullet_point(doc,
        "Support transition strategies for petroleum-dependent communities toward diversified maritime economies "
        "including sustainable fisheries, aquaculture, tourism, and renewable energy development."
    )
    
    doc.add_paragraph()
    add_heading(doc, '6. Research, Development, and Knowledge Advancement', level=2)
    
    research_text = (
        "Scientific advancement underpins effective environmental management:"
    )
    add_paragraph(doc, research_text)
    
    add_bullet_point(doc,
        "Support research elucidating inorganic contaminant fate, transport, and bioaccumulation processes in "
        "Nigerian coastal environments, enabling refinement of risk assessment models and protective standard derivation."
    )
    
    add_bullet_point(doc,
        "Fund ecotoxicological research characterizing species-specific sensitivity to priority contaminants, "
        "particularly for indigenous fish species and invertebrates central to Nigerian fisheries."
    )
    
    add_bullet_point(doc,
        "Develop remediation technology research focusing on in-situ treatment approaches suited to tropical coastal "
        "environments, including phytoremediation, microbial treatment, and passive containment systems."
    )
    
    add_bullet_point(doc,
        "Establish institutional research capacity within Nigerian universities and institutions, fostering indigenous "
        "scientific expertise in environmental assessment and supporting long-term monitoring program sustainability."
    )
    
    doc.add_paragraph()

def generate_regulatory_implications(doc, data):
    """Generate regulatory implications section."""
    add_heading(doc, 'REGULATORY IMPLICATIONS', level=1)
    
    reg_intro = (
        "The contamination patterns and compliance assessment documented herein carry significant regulatory "
        "implications requiring institutional response:"
    )
    add_paragraph(doc, reg_intro)
    
    doc.add_paragraph()
    add_heading(doc, '1. Immediate Compliance Requirements', level=2)
    
    immediate_text = (
        "The identification of contamination exceeding DPR intervention values constitutes evidence of regulatory "
        "non-compliance. Immediate regulatory actions required include:"
    )
    add_paragraph(doc, immediate_text)
    
    add_bullet_point(doc,
        "Issuance of Notices of Violation (NOVs) to petroleum operators responsible for contamination sources, "
        "specifying contamination extent, responsible operators, and remedial action timelines."
    )
    
    add_bullet_point(doc,
        "Initiation of administrative proceedings determining liability, assessing civil penalties proportionate "
        "to violation severity and compliance history, and establishing compliance achievement timelines."
    )
    
    add_bullet_point(doc,
        "Imposition of environmental bonds or financial assurances ensuring operator capacity to implement "
        "remediation and prevent future contamination through secured compliance mechanisms."
    )
    
    add_bullet_point(doc,
        "Development of facility-specific remedial action plans specifying contamination source control measures, "
        "site cleanup objectives, monitoring protocols, and completion timelines subject to regulatory approval and "
        "enforcement."
    )
    
    doc.add_paragraph()
    add_heading(doc, '2. Operational Permit Modifications', level=2)
    
    permit_text = (
        "Petroleum extraction permits require modification to incorporate contamination prevention requirements:"
    )
    add_paragraph(doc, permit_text)
    
    add_bullet_point(doc,
        "Incorporation of quantitative discharge limits into operational permits, with limits reflecting current risk "
        "assessment findings and requiring progressively stricter standards as remediation advances and contamination "
        "baseline decreases."
    )
    
    add_bullet_point(doc,
        "Addition of mandatory environmental monitoring conditions requiring operators to conduct baseline studies, "
        "routine monitoring, and submission of compliance reports to regulatory authorities."
    )
    
    add_bullet_point(doc,
        "Inclusion of adaptive management provisions enabling permit modification as new contamination information "
        "emerges or remediation effectiveness data becomes available."
    )
    
    add_bullet_point(doc,
        "Implementation of permit renewal contingent upon demonstrated operational environmental performance, "
        "including compliance history evaluation, environmental audit results, and community consultation outcomes."
    )
    
    doc.add_paragraph()
    add_heading(doc, '3. Standard-Setting and Regulatory Framework Development', level=2)
    
    standards_text = (
        "Regulatory authorities should prioritize harmonization and strengthening of environmental standards:"
    )
    add_paragraph(doc, standards_text)
    
    add_bullet_point(doc,
        "Reconciliation of DPR intervention values with EGASPIN targets and international standards through "
        "collaborative review processes involving regulatory agencies, scientific experts, industry representatives, "
        "and environmental stakeholders."
    )
    
    add_bullet_point(doc,
        "Derivation of location-specific protective standards reflecting site-particular ecosystem characteristics, "
        "species sensitivity, and use patterns, enabling risk-based differentiation rather than uniform standards "
        "applied across heterogeneous environments."
    )
    
    add_bullet_point(doc,
        "Establishment of marine protected areas (MPAs) in contamination-sensitive zones where petroleum operations "
        "are prohibited or subjected to heightened environmental performance requirements incompatible with petroleum "
        "extraction."
    )
    
    doc.add_paragraph()
    add_heading(doc, '4. Enforcement and Accountability Mechanisms', level=2)
    
    enforcement_text = (
        "Strengthened enforcement mechanisms are essential for regulatory credibility and environmental protectiveness:"
    )
    add_paragraph(doc, enforcement_text)
    
    add_bullet_point(doc,
        "Establishment of presumptive remediation requirements upon identification of contamination exceeding "
        "regulatory standards, shifting burden to operators to demonstrate non-liability or contamination natural origin."
    )
    
    add_bullet_point(doc,
        "Implementation of escalating enforcement responses progressing from administrative warnings through permit "
        "suspension to criminal prosecution for egregious violations or repeated non-compliance, ensuring enforcement "
        "credibility and deterrent effect."
    )
    
    add_bullet_point(doc,
        "Allocation of adequate funding for regulatory enforcement activities, including investigation capacity, "
        "legal expertise, and environmental laboratory resources enabling detection and prosecution of violations."
    )
    
    add_bullet_point(doc,
        "Support for citizen enforcement mechanisms including environmental advocacy group standing for administrative "
        "or judicial review of regulatory decisions, reducing reliance on government resources and enhancing accountability."
    )
    
    doc.add_paragraph()
    add_heading(doc, '5. Multi-Level Governance and Stakeholder Engagement', level=2)
    
    governance_text = (
        "Regulatory effectiveness requires coordination across governmental levels and inclusive stakeholder participation:"
    )
    add_paragraph(doc, governance_text)
    
    add_bullet_point(doc,
        "Establishment of inter-agency coordination mechanisms integrating DPR petroleum oversight with environmental "
        "management responsibilities of Federal Ministry of Environment, state agencies, and local government authorities."
    )
    
    add_bullet_point(doc,
        "Implementation of mandatory consultation processes incorporating affected community perspectives, indigenous "
        "knowledge, and civil society input into regulatory decisions regarding petroleum operations and environmental "
        "standards."
    )
    
    add_bullet_point(doc,
        "Development of community monitoring programs enabling coastal stakeholders to conduct environmental observations, "
        "report violations, and contribute to regulatory oversight through structured participation mechanisms."
    )
    
    add_bullet_point(doc,
        "Establishment of environmental justice frameworks ensuring equitable distribution of petroleum operation benefits "
        "and impacts, with particular attention to vulnerable populations dependent upon contamination-sensitive marine "
        "resources."
    )
    
    doc.add_paragraph()

def generate_closing_statement(doc):
    """Generate closing statement."""
    add_heading(doc, 'FINAL STATEMENT', level=1)
    
    closing_text = (
        "The contamination challenges documented in this assessment demand decisive institutional action grounded in "
        "scientific evidence and guided by principles of environmental stewardship, intergenerational equity, and sustainable "
        "development. The regulatory framework governing petroleum operations in Nigeria possesses the legal authority and "
        "institutional mandate to implement the recommendations presented herein. The question before policymakers and regulatory "
        "authorities is not technical capability—the scientific basis for action exists—but rather political will to prioritize "
        "long-term ecological integrity and sustainable development over short-term extraction maximization."
        "\n\n"
        "Nigeria's blue economy aspirations, food security imperatives, and climate change adaptation requirements all demand "
        "healthy, productive marine ecosystems. The petroleum industry can continue contributing to national economic development "
        "while simultaneously meeting stringent environmental protection requirements, provided adequate policy commitment and "
        "investment support this dual objective. The evidence presented herein establishes that current circumstances do not meet "
        "acceptable environmental protection standards, necessitating urgent action. The pathway forward is clear; execution demands "
        "sustained commitment to implementation."
    )
    add_paragraph(doc, closing_text)

def main():
    # Define paths
    output_dir = Path('outputs')
    report_file = output_dir / 'reports' / 'Conclusion_and_Policy.docx'
    
    # Create output directory
    report_file.parent.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print("CONCLUSION AND POLICY RECOMMENDATIONS GENERATOR")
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
    
    print("   - Adding conclusion section...")
    generate_conclusion(doc, data)
    
    print("   - Adding policy recommendations...")
    generate_policy_recommendations(doc, data)
    
    print("   - Adding regulatory implications...")
    generate_regulatory_implications(doc, data)
    
    print("   - Adding closing statement...")
    generate_closing_statement(doc)
    
    # Save document
    print(f"\n3. Saving document...")
    doc.save(report_file)
    
    print(f"\n{'=' * 70}")
    print("CONCLUSION AND POLICY REPORT GENERATED SUCCESSFULLY")
    print(f"{'=' * 70}")
    print(f"\nReport saved to: {report_file}")
    print(f"\nDocument sections:")
    print("  1. Conclusion - Synthesis of key findings")
    print("  2. Policy Recommendations (6 major areas):")
    print("     - Enhanced operational environmental standards")
    print("     - Legacy contamination remediation")
    print("     - Regulatory framework strengthening")
    print("     - Environmental monitoring systems")
    print("     - Blue economy integration")
    print("     - Research and development")
    print("  3. Regulatory Implications (5 components):")
    print("     - Immediate compliance requirements")
    print("     - Operational permit modifications")
    print("     - Standard-setting and framework development")
    print("     - Enforcement and accountability")
    print("     - Multi-level governance")
    print("  4. Final Statement")
    print(f"\n{'=' * 70}")

if __name__ == "__main__":
    main()
