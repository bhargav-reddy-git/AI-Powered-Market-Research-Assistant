from pptx import Presentation
from pptx.util import Inches, Pt
import matplotlib.pyplot as plt
import os


def create_chart(pricing_data: dict, output_path: str = "chart.png") -> str:
    """pricing_data = {'Product A': 45.0, 'Product B': 52.0, ...}"""
    fig, ax = plt.subplots(figsize=(8, 4))
    names = list(pricing_data.keys())
    prices = list(pricing_data.values())
    ax.bar(names, prices, color="#4C72B0")
    ax.set_ylabel("Price ($)")
    ax.set_title("Competitor Pricing Comparison")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
    return output_path


def build_deck(findings: dict, output_path: str = "market_report.pptx") -> str:
    """
    findings must contain:
      title, subtitle, executive_summary, positioning_gaps (list),
      recommendation, pricing_data (dict)
    """
    chart_path = create_chart(findings["pricing_data"])

    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    # --- Slide 1: Title ---
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = findings["title"]
    slide.placeholders[1].text = findings["subtitle"]

    # --- Slide 2: Executive Summary ---
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Executive Summary"
    body = slide.placeholders[1].text_frame
    body.text = findings["executive_summary"]
    body.paragraphs[0].font.size = Pt(20)

    # --- Slide 3: Positioning Gaps ---
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Market Positioning Gaps"
    body = slide.placeholders[1].text_frame
    gaps = findings.get("positioning_gaps", [])
    if gaps:
        body.text = gaps[0]
        body.paragraphs[0].font.size = Pt(18)
        for gap in gaps[1:]:
            p = body.add_paragraph()
            p.text = gap
            p.font.size = Pt(18)

    # --- Slide 4: Pricing Chart ---
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.shapes.title.text = "Pricing Analysis"
    slide.shapes.add_picture(chart_path, Inches(1.5), Inches(1.4), width=Inches(10))

    # --- Slide 5: Recommendation ---
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Recommendation"
    body = slide.placeholders[1].text_frame
    body.text = findings["recommendation"]
    body.paragraphs[0].font.size = Pt(20)
    body.paragraphs[0].font.bold = True

    prs.save(output_path)

    # Clean up the intermediate chart image
    if os.path.exists(chart_path):
        os.remove(chart_path)

    print(f"\n✅ Deck saved to {output_path}")
    return output_path


if __name__ == "__main__":
    # Quick standalone test with dummy data
    sample_findings = {
        "title": "Market Positioning Analysis",
        "subtitle": "Competitive Pricing Review — Sample Run",
        "executive_summary": "This is a placeholder summary for testing the deck builder independently.",
        "positioning_gaps": ["Gap 1 placeholder", "Gap 2 placeholder"],
        "recommendation": "Competitor A is underpriced by 12% relative to its feature set; consider positioning at $48.",
        "pricing_data": {"Product A": 45.0, "Product B": 52.0, "Product C": 38.0},
    }
    build_deck(sample_findings)