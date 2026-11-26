from pathlib import Path
import json
import os
import csv

ROOT = Path("/Users/bytedance/AMR")
OUT = ROOT / "report_assets/semantic_multiscale_failure_analysis_20261026"
os.environ["MPLCONFIGDIR"] = str(Path(__file__).parent / "matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

r = json.loads((OUT / "RESULT.json").read_text())
models = ("gate", "attention")
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), dpi=170)
offset = np.arange(2)
before = [44, 42]
after = [39, 33]
rejected = [5, 9]
axes[0].bar(offset, after, color=["#227b91", "#ba5c55"], label="Correct and retained")
axes[0].bar(offset, rejected, bottom=after, color="#d8dde4",
            edgecolor="#707b89", hatch="//", label="Correct but rejected")
for i in range(2):
    axes[0].text(i, after[i]/2, str(after[i]), ha="center", color="white", weight="bold")
    axes[0].text(i, after[i]+rejected[i]/2, str(rejected[i]), ha="center", color="#26313c")
    axes[0].text(i, before[i]+1, f"{before[i]} before rejection", ha="center", fontsize=10)
axes[0].set_ylim(0, 58)
axes[0].set_xticks(offset, ["Simple gate", "Attention"])
axes[0].set_ylabel("Correct carriers (full denominator: 96)")
axes[0].set_title("The rejection rule widens the identity gap", loc="left", fontsize=11)
axes[0].legend(frameon=False, fontsize=9, loc="upper right")
axes[0].grid(axis="y", alpha=.18)
axes[0].set_axisbelow(True)
own = [28.93,22.97]
without = [28.07,26.50]
width=.32
axes[1].bar(offset-width/2, without, width, color="#8b96a6", label="No confidence rejection")
axes[1].bar(offset+width/2, own, width, color=["#227b91","#ba5c55"], label="Selected rejection threshold")
for i in range(2):
    axes[1].text(offset[i]-width/2, without[i]+.7, f"{without[i]:.2f}", ha="center", fontsize=9)
    axes[1].text(offset[i]+width/2, own[i]+.7, f"{own[i]:.2f}", ha="center", fontsize=9)
axes[1].set_ylim(0, 39)
axes[1].set_xticks(offset, ["Simple gate","Attention"])
axes[1].set_ylabel("Paraphrase blind event macro-F1 (%)")
axes[1].set_title("No-rejection scores are diagnostic only", loc="left", fontsize=11)
axes[1].legend(frameon=False, fontsize=9, loc="upper right")
axes[1].grid(axis="y",alpha=.18)
axes[1].set_axisbelow(True)
fig.suptitle("Why attention lost to a simple gate: identity and rejection",
             x=.055,ha="left",fontsize=14,weight="bold")
fig.text(.055,.022,"Source: diagnostic RESULT.json. 12 old scenarios; constructed/model-assisted labels. No retraining or new confirmation data.",fontsize=8,color="#596576")
fig.tight_layout(rect=(0,.07,1,.92))
fig.savefig(OUT / "DIAGNOSTIC.png",bbox_inches="tight")
fig.savefig(OUT / "DIAGNOSTIC.pdf",bbox_inches="tight")
plt.close(fig)
fields=["condition","mode","diagnostic","macro_f1","correct","raw_correct","correct_rejected","emitted","matched_nll"]
with (OUT / "DIAGNOSTIC_METRICS.csv").open("w",newline="") as stream:
    writer=csv.DictWriter(stream,fieldnames=fields)
    writer.writeheader()
    for row in r["summaries"]:
        writer.writerow({k:row[k] for k in fields})
print(json.dumps({"chart":str(OUT/"DIAGNOSTIC.png"),"report":str(OUT/"REPORT.md")}))
