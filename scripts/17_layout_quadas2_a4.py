# -*- coding: utf-8 -*-
"""Rebuild the QUADAS-2 traffic-light chart as a two-column layout sized to
fit one A4 landscape page cleanly, so it can be inserted into Word as a
single image without overflowing or getting cropped.
"""
import re

MS = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev\manuscript"
SRC = f"{MS}\\quadas2_traffic_light.html"
OUT = f"{MS}\\quadas2_traffic_light_A4.html"

html = open(SRC, encoding="utf-8").read()

tbody = re.search(r"<tbody>(.*?)</tbody>", html, re.S).group(1)
row_html = re.findall(r"<tr>(.*?)</tr>", tbody, re.S)

CIRCLE_RE = re.compile(r'circle (\w+)">([^<]*)<')

rows = []
for r in row_html:
    name = re.search(r'class="study-name">([^<]*)<', r).group(1)
    judgements = CIRCLE_RE.findall(r)
    rows.append((name, judgements))

assert len(rows) == 55, len(rows)

# bar chart percentages and legend blocks, carried over unchanged from the source file
bar_rows_raw = re.findall(r'<div class="bar-row">(.*?)</div>\s*</div>', html, re.S)
SEGMENT_RE = re.compile(r'bar-segment (\w+)" style="width: ([\d.]+)%')
bar_rows = [SEGMENT_RE.findall(r) for r in bar_rows_raw]  # list of [(cls, pct), ...] per row

BAR_PX = 200  # total pixel width of each mini bar, must match .bar-row width in the CSS below

def build_bar_px(segments):
    parts = []
    for cls, pct in segments:
        w = round(float(pct) / 100 * BAR_PX, 1)
        parts.append(f'<span class="seg {cls}" style="width:{w}px;"></span>')
    return f'<span class="bar-row">{"".join(parts)}</span>'

def circle(sym, cls, size=17):
    return f'<div class="circle {cls}" style="width:{size}px;height:{size}px;font-size:{int(size*0.62)}px;line-height:{size}px;">{sym}</div>'

def build_table(block_rows, start_no):
    trs = []
    for i, (name, judgements) in enumerate(block_rows):
        cells = "".join(f'<td class="cell">{circle(sym, cls)}</td>' for cls, sym in judgements)
        trs.append(f'<tr><td class="study-name">{name}</td>{cells}</tr>')
    return (
        '<table class="rob-table"><thead><tr>'
        '<th class="corner"></th><th class="dh">D1</th><th class="dh">D2</th>'
        '<th class="dh">D3</th><th class="dh">D4</th><th class="dh ov">Overall</th>'
        '</tr></thead><tbody>' + "".join(trs) + '</tbody></table>'
    )

half = 28
table1 = build_table(rows[:half], 1)
table2 = build_table(rows[half:], half + 1)

bars_html = "\n".join(f'<div class="bar-row">{b}</div></div>' for b in bar_rows)

out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>QUADAS-2 Risk of Bias Traffic Light Plot</title>
<style>
    @page {{ size: A4 landscape; margin: 10mm; }}
    * {{ box-sizing: border-box; }}
    body {{
        font-family: Arial, Helvetica, sans-serif;
        background-color: #ffffff;
        color: #000000;
        margin: 0;
        padding: 14px 18px;
        width: fit-content;
    }}
    .page-title {{
        text-align: center;
        font-size: 15px;
        font-weight: bold;
        margin-bottom: 10px;
    }}
    .top-row {{
        display: flex;
        align-items: flex-start;
        gap: 22px;
        justify-content: center;
    }}
    .rob-table {{
        border-collapse: collapse;
        border: 1px solid #666;
    }}
    .rob-table th, .rob-table td {{
        border: 1px solid #777;
        text-align: center;
        padding: 0;
        height: 19px;
    }}
    .corner {{ background-color: #8F8F8F !important; width: 118px; }}
    .dh {{
        background-color: #8F8F8F !important;
        font-weight: normal;
        width: 26px;
        font-size: 10px;
    }}
    .dh.ov {{ width: 40px; }}
    .study-name {{
        background-color: #f2f2f2 !important;
        text-align: left !important;
        padding: 0 5px !important;
        font-size: 9.5px;
        color: #000;
        width: 118px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .cell {{ background-color: #ffffff; }}
    .circle {{
        border-radius: 50%;
        border: 1px solid #000;
        display: flex;
        justify-content: center;
        align-items: center;
        font-weight: bold;
        color: #000;
        margin: auto;
        box-shadow: 1px 1px 1px rgba(0,0,0,0.15);
    }}
    .circle.low {{ background-color: #00A800; }}
    .circle.moderate {{ background-color: #E6E600; }}
    .circle.serious {{ background-color: #B30000; color:#000; }}
    .circle.critical {{ background-color: #800000; color:#fff; }}
    .circle.ni {{ background-color: #5b9bd5; color:#fff; }}

    .side-panel {{
        display: flex;
        flex-direction: column;
        gap: 14px;
        font-size: 10px;
        width: 300px;
        flex: none;
    }}
    .domain-legend div {{ margin-bottom: 2px; }}
    .judgement-title {{ font-weight: bold; margin-bottom: 4px; }}
    .judgement-item {{ display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }}
    .judgement-item .circle {{ margin: 0; flex: none; }}
    .circle-sm {{
        width: 13px; height: 13px; border: 1px solid #000; border-radius: 50%;
        display: flex; justify-content: center; align-items: center;
        font-weight: bold; font-size: 9px; color: #000;
    }}
    .circle-sm.moderate {{ font-size: 11px; }}
    .circle-sm.serious, .circle-sm.critical, .circle-sm.ni {{ font-family: sans-serif; }}
    .circle-sm.low {{ background-color: #00A800; }}
    .circle-sm.moderate {{ background-color: #E6E600; }}
    .circle-sm.serious {{ background-color: #B30000; color:#000; }}
    .circle-sm.critical {{ background-color: #800000; color:#fff; }}
    .circle-sm.ni {{ background-color: #5b9bd5; color:#fff; }}

    .chart-title {{ font-weight: bold; margin-bottom: 6px; }}
    .chart-table {{ border-collapse: collapse; }}
    .chart-table td {{ padding: 0 0 5px 0; vertical-align: middle; }}
    .chart-label {{ width: 100px; text-align: right; padding-right: 6px !important; font-size: 9px; white-space: nowrap; }}
    .bar-row {{
        display: inline-block; width: {BAR_PX}px; height: 11px; border: 1px solid #000;
        box-sizing: border-box; white-space: nowrap; font-size: 0;
    }}
    .seg {{ display: inline-block; height: 100%; box-sizing: border-box; border-right: 1px solid #000; }}
    .seg.low {{ background-color: #00A800; }}
    .seg.moderate {{ background-color: #E6E600; }}
    .seg.serious {{ background-color: #B30000; }}
    .seg.critical {{ background-color: #800000; }}
    .seg.ni {{ background-color: #5b9bd5; }}
    .axis-row td {{ padding-top: 2px; }}
    .axis-ticks {{
        display: inline-block; width: {BAR_PX}px; position: relative; font-size: 8px;
        border-top: 1px solid #000; padding-top: 2px;
    }}
    .axis-ticks span {{ display: inline-block; width: 20%; text-align: center; }}
</style>
</head>
<body>

<div class="page-title">QUADAS-2 risk of bias, by domain and by study (n = 55)</div>

<div class="top-row">
    {table1}
    {table2}
    <div class="side-panel">
        <div>
            <div class="judgement-title">Domains</div>
            <div class="domain-legend">
                <div>D1: Patient selection</div>
                <div>D2: Index test</div>
                <div>D3: Reference standard</div>
                <div>D4: Flow and timing</div>
                <div>Overall: Overall risk of bias</div>
            </div>
        </div>
        <div>
            <div class="judgement-title">Judgement</div>
            <div class="judgement-item">{circle('X','critical',13)}<span>Critical</span></div>
            <div class="judgement-item">{circle('X','serious',13)}<span>High</span></div>
            <div class="judgement-item">{circle('-','moderate',13)}<span>Moderate</span></div>
            <div class="judgement-item">{circle('+','low',13)}<span>Low</span></div>
            <div class="judgement-item">{circle('?','ni',13)}<span>Unclear</span></div>
        </div>
        <div>
            <div class="chart-title">Risk of bias by domain</div>
            <table class="chart-table">
                <tr><td class="chart-label">Patient selection</td><td>{build_bar_px(bar_rows[0])}</td></tr>
                <tr><td class="chart-label">Index test</td><td>{build_bar_px(bar_rows[1])}</td></tr>
                <tr><td class="chart-label">Reference standard</td><td>{build_bar_px(bar_rows[2])}</td></tr>
                <tr><td class="chart-label">Flow and timing</td><td>{build_bar_px(bar_rows[3])}</td></tr>
                <tr class="axis-row"><td></td><td><span class="axis-ticks"><span>0%</span><span>25%</span><span>50%</span><span>75%</span><span>100%</span></span></td></tr>
            </table>
        </div>
    </div>
</div>

</body>
</html>
"""

open(OUT, "w", encoding="utf-8").write(out)
print("Saved:", OUT)
