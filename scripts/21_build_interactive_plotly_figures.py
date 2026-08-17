# -*- coding: utf-8 -*-
"""Build the interactive Plotly figures published in figures/interactive/.
Reads the same extraction dataset used throughout the review, so every point
on these charts traces back to data/extraction/final_extraction_dataset.json.
"""
import json
import plotly.graph_objects as go
import plotly.io as pio

REPO = r"C:\Users\allam\Downloads\ai-myopia-diagnostic-accuracy-systematic-review"

TARGET_LABELS = {
    1: "Myopia status classification",
    2: "High myopia detection",
    3: "Pathologic myopia / maculopathy",
    4: "Refraction value estimation",
    5: "Other",
}
MODALITY_LABELS = {
    1: "Fundus photograph",
    2: "Optical coherence tomography",
    3: "Biometric / clinical data",
    4: "Multimodal",
    5: "Other",
}
COLORS = {
    1: "#2E86AB", 2: "#A23B72", 3: "#F18F01", 4: "#6A994E", 5: "#8B8C89",
}

data = json.load(open(f"{REPO}\\data\\extraction\\final_extraction_dataset.json", encoding="utf-8"))
studies = [r for r in data if r.get("data_source") == "full_text"]

PLOTLY_TEMPLATE = dict(
    layout=go.Layout(
        font=dict(family="Georgia, Times New Roman, serif", size=13, color="#1a1a1a"),
        paper_bgcolor="white",
        plot_bgcolor="#fbfbfa",
        margin=dict(l=70, r=40, t=70, b=60),
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Georgia, serif"),
    )
)

# ------------------------------------------------------------ 1. SROC scatter
import re

def parse_num(s):
    if not s:
        return None
    s = s.strip()
    m = re.findall(r"[\d.]+", s)
    if len(m) != 1:
        return None
    v = float(m[0])
    if v > 100:
        return None
    if v <= 1.0 and "%" not in s:
        v *= 100
    return v

fig1 = go.Figure()
for code, label in TARGET_LABELS.items():
    xs, ys, texts = [], [], []
    for r in studies:
        if r.get("coded", {}).get("target_code") != code:
            continue
        raw = r.get("raw", {})
        sens = parse_num(raw.get("sensitivity_value", ""))
        spec = parse_num(raw.get("specificity_value", ""))
        if sens is None or spec is None:
            continue
        xs.append(spec)
        ys.append(sens)
        rob = r.get("quadas2", {}).get("overall_risk_of_bias", "NR")
        texts.append(
            f"{raw.get('first_author_year','')}<br>"
            f"Sensitivity {sens:.1f}%, specificity {spec:.1f}%<br>"
            f"Overall risk of bias: {rob}"
        )
    if not xs:
        continue
    fig1.add_trace(go.Scatter(
        x=xs, y=ys, mode="markers", name=label,
        marker=dict(size=11, color=COLORS[code], line=dict(width=1, color="white"), opacity=0.85),
        text=texts, hoverinfo="text",
    ))

fig1.update_layout(
    template=PLOTLY_TEMPLATE,
    title="Sensitivity and specificity of the included studies",
    xaxis=dict(title="Specificity (%)", range=[0, 105], gridcolor="#e8e8e6"),
    yaxis=dict(title="Sensitivity (%)", range=[0, 105], gridcolor="#e8e8e6"),
    legend=dict(title="Target condition", orientation="h", yanchor="bottom", y=1.02, x=0),
    height=600,
)
pio.write_html(fig1, f"{REPO}\\figures\\interactive\\sensitivity_specificity.html",
                include_plotlyjs="cdn", full_html=True)

# --------------------------------------------------------- 2. Evidence map
from collections import Counter
counts = Counter()
for r in studies:
    t = r.get("coded", {}).get("target_code")
    m = r.get("coded", {}).get("modality_code")
    if t and m:
        counts[(t, m)] += 1

targets = list(TARGET_LABELS.values())
modalities = list(MODALITY_LABELS.values())
z = [[counts.get((tc, mc), 0) for tc in TARGET_LABELS] for mc in MODALITY_LABELS]

fig2 = go.Figure(data=go.Heatmap(
    z=z, x=targets, y=modalities,
    colorscale=[[0, "#fbfbfa"], [0.5, "#F0C987"], [1, "#A23B72"]],
    text=z, texttemplate="%{text}", textfont=dict(size=14),
    hovertemplate="%{y} × %{x}<br>%{z} studies<extra></extra>",
    colorbar=dict(title="Studies"),
))
fig2.update_layout(
    template=PLOTLY_TEMPLATE,
    title="Evidence map: target condition by input modality",
    xaxis=dict(tickangle=-20),
    height=520,
)
pio.write_html(fig2, f"{REPO}\\figures\\interactive\\evidence_map.html",
                include_plotlyjs="cdn", full_html=True)

# ---------------------------------------------------- 3. Risk of bias by domain
domains = [
    ("domain1_patient_selection_risk", "Patient selection"),
    ("domain2_index_test_risk", "Index test"),
    ("domain3_reference_standard_risk", "Reference standard"),
    ("domain4_flow_timing_risk", "Flow and timing"),
]
tiers = [("Rendah", "Low", "#6A994E"), ("Tidak jelas", "Unclear", "#5b9bd5"), ("Tinggi", "High", "#B30000")]

fig3 = go.Figure()
for tier_key, tier_label, color in tiers:
    ys = []
    for field, _ in domains:
        n = sum(1 for r in studies if r.get("quadas2", {}).get(field) == tier_key)
        ys.append(n)
    fig3.add_trace(go.Bar(
        x=[label for _, label in domains], y=ys, name=tier_label,
        marker_color=color,
        hovertemplate="%{x}<br>" + tier_label + ": %{y} studies<extra></extra>",
    ))
fig3.update_layout(
    template=PLOTLY_TEMPLATE,
    title="QUADAS-2 risk of bias by domain (n = 55 studies)",
    barmode="stack",
    yaxis=dict(title="Number of studies", gridcolor="#e8e8e6"),
    legend=dict(title="Judgement", orientation="h", yanchor="bottom", y=1.02, x=0),
    height=520,
)
pio.write_html(fig3, f"{REPO}\\figures\\interactive\\risk_of_bias_by_domain.html",
                include_plotlyjs="cdn", full_html=True)

print("Interactive figures written to figures/interactive/")
