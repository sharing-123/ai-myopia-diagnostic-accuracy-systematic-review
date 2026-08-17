# -*- coding: utf-8 -*-
"""Build the animated 3D banner used at the top of README.md. The animation is
a real data visualisation, not a decorative graphic: it is a three-dimensional
version of the evidence map, one bar per target-condition-by-modality
combination, height equal to the number of contributing studies. Every one of
the 55 included studies is represented, since target condition and input
modality are categorical fields captured for all of them (unlike sensitivity
and specificity, which only a minority of studies report as a single
directly comparable number). The camera rotates through one full turn and the
frames are assembled into a looping GIF.
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
from PIL import Image
import io

REPO = r"C:\Users\allam\Downloads\ai-myopia-diagnostic-accuracy-systematic-review"

TARGET_LABELS = {
    1: "Myopia\nstatus",
    2: "High\nmyopia",
    3: "Pathologic\nmyopia",
    4: "Refraction\nvalue",
    5: "Other",
}
MODALITY_LABELS = {
    1: "Fundus photo",
    2: "OCT",
    3: "Biometric",
    4: "Multimodal",
    5: "Other",
}

data = json.load(open(f"{REPO}\\data\\extraction\\final_extraction_dataset.json", encoding="utf-8"))
studies = [r for r in data if r.get("data_source") == "full_text"]

from collections import Counter
counts = Counter()
for r in studies:
    t = r.get("coded", {}).get("target_code")
    m = r.get("coded", {}).get("modality_code")
    if t in TARGET_LABELS and m in MODALITY_LABELS:
        counts[(t, m)] += 1

assert sum(counts.values()) == 55, sum(counts.values())

t_codes = sorted(TARGET_LABELS)
m_codes = sorted(MODALITY_LABELS)
xpos, ypos, zpos, dz, colors = [], [], [], [], []
cmap = plt.get_cmap("plasma")
for ti, t in enumerate(t_codes):
    for mi, m in enumerate(m_codes):
        n = counts.get((t, m), 0)
        if n == 0:
            continue
        xpos.append(ti)
        ypos.append(mi)
        zpos.append(0)
        dz.append(n)
        colors.append(cmap(0.15 + 0.75 * n / 12))

fig = plt.figure(figsize=(9, 5.4), dpi=140)
fig.patch.set_facecolor("#0b1220")
ax = fig.add_subplot(111, projection="3d")
ax.set_facecolor("#0b1220")

for pane in (ax.xaxis, ax.yaxis, ax.zaxis):
    pane.pane.set_facecolor((1, 1, 1, 0.03))
    pane.pane.set_edgecolor((1, 1, 1, 0.15))
    pane.line.set_color((1, 1, 1, 0.2))
ax.tick_params(colors="#9fb3c8", labelsize=7)
ax.set_xticks([i + 0.3 for i in range(len(t_codes))])
ax.set_xticklabels([TARGET_LABELS[c] for c in t_codes], fontsize=6.5, color="#c7d6e5")
ax.set_yticks([i + 0.3 for i in range(len(m_codes))])
ax.set_yticklabels([MODALITY_LABELS[c] for c in m_codes], fontsize=7, color="#c7d6e5")
ax.set_zlabel("Studies", color="#c7d6e5", fontsize=9, labelpad=2)
ax.grid(False)

ax.bar3d(xpos, ypos, zpos, 0.6, 0.6, dz, color=colors, edgecolor="white", linewidth=0.3, shade=True)

fig.text(0.5, 0.94, "AI Diagnostic Accuracy for Myopia", ha="center", va="top",
          color="white", fontsize=15, fontweight="bold", family="Georgia")
fig.text(0.5, 0.885, "Evidence map of all 55 included studies, by target condition and modality",
          ha="center", va="top", color="#9fb3c8", fontsize=9.5, family="Georgia")

frames = []
n_frames = 72
for i in range(n_frames):
    azim = 360 * i / n_frames
    ax.view_init(elev=18, azim=azim)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=fig.get_facecolor())
    buf.seek(0)
    frames.append(Image.open(buf).convert("P", palette=Image.ADAPTIVE, colors=200))

out_path = f"{REPO}\\docs\\banner.gif"
frames[0].save(
    out_path, save_all=True, append_images=frames[1:], duration=70, loop=0, optimize=False
)
print("Saved:", out_path)
