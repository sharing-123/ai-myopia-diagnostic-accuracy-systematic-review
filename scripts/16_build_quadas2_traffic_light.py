# -*- coding: utf-8 -*-
import json

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"
MS = f"{OUT}\\manuscript"

final55 = json.load(open(f"{OUT}\\extraction\\FINAL_merged_extraction_v2.json", encoding="utf-8"))
studies = [r for r in final55 if r.get("data_source") == "full_text"]
refnum = json.load(open(f"{MS}\\ext_id_to_refnum.json", encoding="utf-8"))
crossref = json.load(open(f"{MS}\\crossref_meta.json", encoding="utf-8"))
studies.sort(key=lambda r: refnum.get(str(r["ext_id"]), 999))

JUDGE_MAP = {"Rendah": "low", "Tinggi": "serious", "Tidak jelas": "ni"}
SYMBOL_MAP = {"low": "+", "serious": "X", "ni": "?"}

DOMAIN_FIELDS = [
    "domain1_patient_selection_risk",
    "domain2_index_test_risk",
    "domain3_reference_standard_risk",
    "domain4_flow_timing_risk",
]

def study_label(r):
    eid = r["ext_id"]
    c = crossref.get(str(eid), {})
    authors = c.get("authors", [])
    year = c.get("year", r["raw"].get("year", ""))
    if authors:
        last = authors[0].rsplit(" ", 1)[0]
        suffix = " et al" if len(authors) > 1 else ""
        return f"{last}{suffix} {year}"
    return r["raw"].get("first_author_year", "NR")

rows_html = []
for r in studies:
    label = study_label(r)
    cells = []
    for field in DOMAIN_FIELDS:
        j = JUDGE_MAP.get(r["quadas2"].get(field), "ni")
        sym = SYMBOL_MAP[j]
        cells.append(f'<td class="bg-white-cell"><div class="circle-wrapper"><div class="circle {j}">{sym}</div></div></td>')
    overall_j = JUDGE_MAP.get(r["quadas2"].get("overall_risk_of_bias"), "ni")
    overall_sym = SYMBOL_MAP[overall_j]
    cells.append(f'<td class="bg-white-cell"><div class="circle-wrapper"><div class="circle {overall_j}">{overall_sym}</div></div></td>')
    row = f'<tr><td class="study-name">{label}</td>' + "".join(cells) + "</tr>"
    rows_html.append(row)

n = len(studies)
domain_counts = []
for field in DOMAIN_FIELDS:
    c = {"low": 0, "serious": 0, "ni": 0}
    for r in studies:
        j = JUDGE_MAP.get(r["quadas2"].get(field), "ni")
        c[j] += 1
    domain_counts.append(c)

bar_rows_html = []
for c in domain_counts:
    segs = []
    for cls in ["low", "serious", "ni"]:
        pct = c[cls] / n * 100
        if pct > 0:
            segs.append(f'<div class="bar-segment {cls}" style="width: {pct:.2f}%;"></div>')
    bar_rows_html.append('<div class="bar-row">' + "".join(segs) + "</div>")

table_rows = "\n".join(rows_html)
bar_rows = "\n".join(bar_rows_html)

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Risk of Bias Plot</title>
<style>
    body {{
        font-family: Arial, Helvetica, sans-serif;
        background-color: #ffffff;
        color: #000000;
        margin: 0;
        padding: 40px 20px;
        display: flex;
        justify-content: center;
    }}

    .main-container {{
        width: 100%;
        max-width: 800px;
    }}

    .table-section {{
        display: flex;
        justify-content: center;
        align-items: center;
        margin-bottom: 10px;
    }}

    .study-label-wrapper {{
        display: flex;
        align-items: center;
        justify-content: center;
        width: 40px;
        height: 100%;
    }}

    .study-label {{
        transform: rotate(-90deg);
        text-align: center;
        font-size: 15px;
        color: #000;
        white-space: nowrap;
    }}

    .rob-table {{
        border-collapse: collapse;
        width: auto;
        border: 1px solid #666;
    }}

    .rob-table th, .rob-table td {{
        border: 1px solid #777;
        text-align: center;
        padding: 2px;
        height: 32px;
    }}

    .domain-header {{
        background-color: #8F8F8F !important;
        font-weight: normal;
        width: 40px;
        font-size: 13px;
        border: 1px solid #777 !important;
    }}

    .study-name {{
        background-color: #8F8F8F !important;
        text-align: center !important;
        padding: 2px 5px !important;
        font-weight: normal;
        font-size: 13px;
        color: #000;
        width: 150px;
        border: 1px solid #777 !important;
    }}

    .bg-white-cell {{
        background-color: #ffffff;
    }}

    .circle-wrapper {{
        display: flex;
        justify-content: center;
        align-items: center;
        width: 100%;
        height: 100%;
    }}

    .circle {{
        width: 24px;
        height: 24px;
        border-radius: 50%;
        border: 1px solid #000;
        display: flex;
        justify-content: center;
        align-items: center;
        font-weight: bold;
        color: #000;
        box-sizing: border-box;
        box-shadow: 1px 1px 2px rgba(0,0,0,0.15);
    }}

    .circle.low {{ background-color: #00A800; font-size: 18px; line-height: 18px; }}
    .circle.moderate {{ background-color: #E6E600; font-size: 20px; line-height: 20px; font-weight: bold; }}
    .circle.serious {{ background-color: #B30000; font-size: 14px; font-family: sans-serif; color: #000;}}
    .circle.critical {{ background-color: #800000; font-size: 14px; font-family: sans-serif; color: #fff;}}
    .circle.ni {{ background-color: #5b9bd5; font-size: 14px; font-family: sans-serif; color: #fff;}}

    .top-legend-container {{
        display: flex;
        justify-content: flex-start;
        gap: 50px;
        margin-top: 5px;
        margin-bottom: 30px;
        margin-left: 205px;
        font-size: 11px;
        line-height: 1.3;
    }}

    .domain-legend {{
        display: flex;
        flex-direction: column;
        gap: 3px;
    }}

    .judgement-legend {{
        display: flex;
        flex-direction: column;
        gap: 5px;
    }}

    .judgement-title {{
        margin-bottom: 2px;
        font-size: 11px;
        font-weight: bold;
    }}

    .judgement-item {{
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 11px;
    }}

    .circle-sm {{
        width: 14px;
        height: 14px;
        border: 1px solid #000;
        border-radius: 50%;
        display: flex;
        justify-content: center;
        align-items: center;
        font-weight: bold;
        color: #000;
    }}

    .circle-sm.low {{ background-color: #00A800; font-size: 12px; line-height: 12px;}}
    .circle-sm.moderate {{ background-color: #E6E600; font-size: 14px; line-height: 14px;}}
    .circle-sm.serious {{ background-color: #B30000; font-size: 9px; color: #000;}}
    .circle-sm.critical {{ background-color: #800000; font-size: 9px; color: #fff;}}
    .circle-sm.ni {{ background-color: #5b9bd5; font-size: 9px; color: #fff;}}

    .chart-wrapper {{
        display: flex;
        margin-bottom: 5px;
        padding-left: 10px;
    }}

    .chart-labels {{
        width: 260px;
        text-align: right;
        padding-right: 10px;
        font-size: 11px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        padding-top: 1px;
        padding-bottom: 1px;
    }}

    .chart-bars-container {{
        flex: 1;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}

    .bar-row {{
        height: 12px;
        display: flex;
        width: 100%;
        margin: 3.5px 0;
        border: 1px solid #000;
        box-sizing: border-box;
    }}

    .bar-segment {{
        height: 100%;
        box-sizing: border-box;
        border-right: 1px solid #000;
    }}

    .bar-segment:last-child {{
        border-right: none;
    }}

    .bar-segment.low {{ background-color: #00A800; }}
    .bar-segment.moderate {{ background-color: #E6E600; }}
    .bar-segment.serious {{ background-color: #B30000; }}
    .bar-segment.critical {{ background-color: #800000; }}
    .bar-segment.ni {{ background-color: #5b9bd5; }}

    .x-axis-wrapper {{
        display: flex;
        padding-left: 10px;
    }}

    .x-axis-spacer {{
        width: 270px;
    }}

    .x-axis {{
        flex: 1;
        position: relative;
        height: 25px;
        border-top: 1px solid #000;
        margin-top: 5px;
        font-size: 10px;
        color: #000;
    }}

    .x-tick {{
        position: absolute;
        transform: translateX(-50%);
        top: 6px;
    }}

    .x-tick::before {{
        content: '';
        position: absolute;
        top: -6px;
        left: 50%;
        width: 1px;
        height: 5px;
        background-color: #000;
    }}

    .bottom-legend-wrapper {{
        display: flex;
        justify-content: center;
        margin-top: 25px;
        margin-left: 70px;
    }}

    .bottom-legend-box {{
        border: 1px solid #000;
        padding: 5px 10px;
        display: flex;
        gap: 15px;
        background: #fff;
    }}

    .bottom-legend-item {{
        display: flex;
        align-items: center;
        gap: 5px;
        font-size: 10px;
    }}

    .legend-color-box {{
        width: 12px;
        height: 12px;
        border: 1px solid #000;
    }}
</style>
</head>
<body>

<div class="main-container">

    <div>
        <div style="text-align: center; margin-left: 205px; font-size: 13px; margin-bottom: 5px;">
            Risk of bias
        </div>

        <div class="table-section">
            <div class="study-label-wrapper">
                <div class="study-label">Study</div>
            </div>
            <div>
                <table class="rob-table">
                    <thead>
                        <tr>
                            <th style="background-color: #8F8F8F !important; border: 1px solid #777; width: 150px;"></th>
                            <th class="domain-header">D1</th>
                            <th class="domain-header">D2</th>
                            <th class="domain-header">D3</th>
                            <th class="domain-header">D4</th>
                            <th class="domain-header" style="width: 55px;">Overall</th>
                        </tr>
                    </thead>
                    <tbody>
{table_rows}
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <div class="top-legend-container">
        <div class="domain-legend">
            <div>D1: Patient selection</div>
            <div>D2: Index test</div>
            <div>D3: Reference standard</div>
            <div>D4: Flow and timing</div>
            <div>Overall: Overall risk of bias</div>
        </div>
        <div class="judgement-legend">
            <div class="judgement-title">Judgement</div>
            <div class="judgement-item">
                <div class="circle-sm critical">X</div> Critical
            </div>
            <div class="judgement-item">
                <div class="circle-sm serious">X</div> High
            </div>
            <div class="judgement-item">
                <div class="circle-sm moderate">-</div> Moderate
            </div>
            <div class="judgement-item">
                <div class="circle-sm low">+</div> Low
            </div>
            <div class="judgement-item">
                <div class="circle-sm ni">?</div> Unclear
            </div>
        </div>
    </div>

    <div class="chart-wrapper">
        <div class="chart-labels">
            <div>Patient selection</div>
            <div>Index test</div>
            <div>Reference standard</div>
            <div>Flow and timing</div>
        </div>
        <div class="chart-bars-container">
{bar_rows}
        </div>
    </div>

    <div class="x-axis-wrapper">
        <div class="x-axis-spacer"></div>
        <div class="x-axis">
            <div class="x-tick" style="left: 0%;">0%</div>
            <div class="x-tick" style="left: 25%;">25%</div>
            <div class="x-tick" style="left: 50%;">50%</div>
            <div class="x-tick" style="left: 75%;">75%</div>
            <div class="x-tick" style="left: 100%;">100%</div>
        </div>
    </div>

    <div class="bottom-legend-wrapper">
        <div class="bottom-legend-box">
            <div class="bottom-legend-item">
                <div class="legend-color-box" style="background: #5b9bd5;"></div>
                <span>Unclear</span>
            </div>
            <div class="bottom-legend-item">
                <div class="legend-color-box" style="background: #800000;"></div>
                <span>Critical</span>
            </div>
            <div class="bottom-legend-item">
                <div class="legend-color-box" style="background: #B30000;"></div>
                <span>High</span>
            </div>
            <div class="bottom-legend-item">
                <div class="legend-color-box" style="background: #E6E600;"></div>
                <span>Moderate</span>
            </div>
            <div class="bottom-legend-item">
                <div class="legend-color-box" style="background: #00A800;"></div>
                <span>Low</span>
            </div>
        </div>
    </div>

</div>

</body>
</html>
""".format(table_rows=table_rows, bar_rows=bar_rows)

open(f"{MS}\\quadas2_traffic_light.html", "w", encoding="utf-8").write(html)
print("saved quadas2_traffic_light.html")
print("rows:", len(studies))
for c, field in zip(domain_counts, DOMAIN_FIELDS):
    print(field, c)
