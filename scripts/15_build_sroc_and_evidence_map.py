# -*- coding: utf-8 -*-
import json, re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = r"C:\Users\allam\AppData\Local\Temp\claude\C--Users-allam-Downloads-Coding-Zenodo\bd54ceac-cefe-4f82-bd85-76cca310d663\scratchpad\sysrev"
MS = f"{OUT}\\manuscript"

final55 = json.load(open(f"{OUT}\\extraction\\FINAL_merged_extraction_v2.json", encoding="utf-8"))
studies = [r for r in final55 if r.get("data_source") == "full_text"]

TARGET_LABEL = {1: "Myopia status classification", 2: "High myopia detection",
                3: "Pathologic myopia / maculopathy", 4: "Refraction estimation", 5: "Other"}
TARGET_COLOR = {1: "#1f77b4", 2: "#ff7f0e", 3: "#2ca02c", 4: "#d62728", 5: "#7f7f7f"}
MOD_LABEL = {1: "Fundus photograph", 2: "OCT", 3: "Biometric/clinical", 4: "Multimodal", 5: "Other"}

def first_pct(s):
    if not s or s == "NR":
        return None
    m = re.search(r"\d{1,3}(?:[.,]\d+)?", s.replace("%", ""))
    if not m:
        return None
    v = float(m.group(0).replace(",", "."))
    return v if v > 1.5 else v * 100

# ---------------- Figure 3: sensitivity vs specificity scatter (SROC-style space) ----------------
fig, ax = plt.subplots(figsize=(7.6, 7.0))
seen_targets = set()
for r in studies:
    sens = first_pct(r["raw"].get("sensitivity_value", "NR"))
    spec = first_pct(r["raw"].get("specificity_value", "NR"))
    if sens is None or spec is None:
        continue
    tc = r["coded"].get("target_code", 5)
    color = TARGET_COLOR.get(tc, "#7f7f7f")
    label = TARGET_LABEL.get(tc) if tc not in seen_targets else None
    seen_targets.add(tc)
    rob = r["quadas2"].get("overall_risk_of_bias", "")
    marker = "o" if rob == "Rendah" else ("^" if rob == "Tinggi" else "s")
    ax.scatter(spec, sens, s=70, color=color, marker=marker, edgecolor="black",
               linewidth=0.5, alpha=0.85, label=label)

ax.set_xlabel("Specificity (%)", fontsize=11, family="serif")
ax.set_ylabel("Sensitivity (%)", fontsize=11, family="serif")
ax.set_xlim(0, 102)
ax.set_ylim(0, 102)
ax.invert_xaxis()
ax.plot([0, 100], [100, 0], color="lightgray", linestyle="--", linewidth=0.8, zorder=0)
ax.set_title("Reported sensitivity and specificity across the 55 included studies", fontsize=11.5, family="serif")

handles, labels = ax.get_legend_handles_labels()
by_label = dict(zip(labels, handles))
leg1 = ax.legend(by_label.values(), by_label.keys(), loc="lower left", fontsize=8.3, frameon=True, title="Target condition", title_fontsize=8.6)
ax.add_artist(leg1)

shape_handles = [
    plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="gray", markeredgecolor="black", markersize=8, label="Low risk of bias"),
    plt.Line2D([0], [0], marker="^", color="w", markerfacecolor="gray", markeredgecolor="black", markersize=8, label="High risk of bias"),
    plt.Line2D([0], [0], marker="s", color="w", markerfacecolor="gray", markeredgecolor="black", markersize=8, label="Unclear risk of bias"),
]
ax.legend(handles=shape_handles, loc="lower right", fontsize=8.3, frameon=True, title="Overall QUADAS-2 rating", title_fontsize=8.6)
ax.add_artist(leg1)

for spine in ["top", "right"]:
    ax.spines[spine].set_visible(False)
plt.tight_layout()
plt.savefig(f"{MS}\\figure3_sroc.png", dpi=220, bbox_inches="tight")
plt.close()
print("saved figure3_sroc.png")

# ---------------- Figure 4: evidence map heatmap (target condition x modality) ----------------
targets = [1, 2, 3, 4, 5]
modalities = [1, 2, 3, 4, 5]
grid = np.zeros((len(targets), len(modalities)))
for r in studies:
    tc = r["coded"].get("target_code", 5)
    mc = r["coded"].get("modality_code", 5)
    if tc in targets and mc in modalities:
        grid[targets.index(tc), modalities.index(mc)] += 1

fig2, ax2 = plt.subplots(figsize=(8.6, 5.6))
im = ax2.imshow(grid, cmap="YlGnBu", aspect="auto")
ax2.set_xticks(range(len(modalities)))
ax2.set_xticklabels([MOD_LABEL[m] for m in modalities], fontsize=9.5, family="serif", rotation=20, ha="right")
ax2.set_yticks(range(len(targets)))
ax2.set_yticklabels([TARGET_LABEL[t] for t in targets], fontsize=9.5, family="serif")
for i in range(len(targets)):
    for j in range(len(modalities)):
        v = int(grid[i, j])
        if v > 0:
            color = "white" if v >= grid.max() * 0.6 else "black"
            ax2.text(j, i, str(v), ha="center", va="center", fontsize=11, color=color, family="serif")
ax2.set_title("Evidence map: number of studies by target condition and input modality", fontsize=11.5, family="serif")
cbar = fig2.colorbar(im, ax=ax2, shrink=0.8)
cbar.set_label("Number of studies", fontsize=9.5, family="serif")
plt.tight_layout()
plt.savefig(f"{MS}\\figure4_evidence_map.png", dpi=220, bbox_inches="tight")
plt.close()
print("saved figure4_evidence_map.png")
