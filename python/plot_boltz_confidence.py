#!/usr/bin/env python3
"""
직접 실행한 Boltz-2 co-folding 결과에서 조건별 결합면 신뢰도(ipTM)를 모아
그래프와 Welch t-검정 결과를 낸다.

조건당 diffusion_samples 5 로 얻은 모델 0~4 의 confidence_*.json 을 읽는다.
표본이 5개뿐이므로 막대 하나로 뭉개지 않고, 상자그림(사분위수) 위에 개별 모델 5개를
점으로 모두 겹쳐 보여 준다. y축은 0.84~1.00 구간만 확대했고 축에 그대로 적어 두었다.
양식(연한 파스텔 채움 + 진한 테두리, 유의성 브래킷, 양쪽 y축 눈금, 점선 격자)은
수업에서 예시로 보여 준 Boltz-2 논문 그림을 따랐다.

실행:
    python3 plot_boltz_confidence.py "라벨=결과폴더" "라벨=결과폴더" ...
    예) python3 plot_boltz_confidence.py \
            "PDZ2 + nNOS-PDZ (야생형)=results/01_pdz2_nnos" \
            "PDZ2 + nNOS-PDZ R121Q (음성 대조)=results/04_pdz2_nnos_R121Q" \
            "PDZ2 + GluN2B C-말단 9량체=results/02_pdz2_glun2b"

출력: boltz_confidence.csv, figure_boltz_iptm.png (400 dpi), figure_boltz_iptm.pdf
"""
import glob, json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from scipy import stats

# ─────────────────────────────────────────────────────────── 한글 글꼴
FONT_PATH = "/tmp/NotoKRfull.otf"
try:
    font_manager.fontManager.addfont(FONT_PATH)
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT_PATH).get_name()
except Exception:
    pass
plt.rcParams.update({"axes.unicode_minus": False, "axes.linewidth": 0.8,
                     "xtick.major.width": 0.8, "ytick.major.width": 0.8})

PALETTE = [("#CDE6D5", "#3E8E62"), ("#E8DCC8", "#A5813C"),
           ("#CFE0EC", "#2F6E96"), ("#E3D7EE", "#6B55A0")]

args = sys.argv[1:]
if not args:
    sys.exit(__doc__)
conds = [a.split("=", 1) for a in args]

# ─────────────────────────────────────────── 1) 모델별 신뢰도 지표 모으기
rows = []
for label, d in conds:
    files = sorted(glob.glob(os.path.join(d, "confidence_*_model_*.json")))
    if not files:
        sys.exit(f"결과 파일을 찾지 못했다: {d}")
    for f in files:
        j = json.load(open(f))
        rows.append({"조건": label,
                     "모델": int(os.path.basename(f).rsplit("_", 1)[1].split(".")[0]),
                     "ipTM": j["iptm"], "pTM": j["ptm"],
                     "complex_pLDDT": j["complex_plddt"],
                     "confidence_score": j["confidence_score"]})
df = pd.DataFrame(rows)
df.to_csv("boltz_confidence.csv", index=False, encoding="utf-8-sig")

labels = [l for l, _ in conds]
groups = [df[df["조건"] == l]["ipTM"].to_numpy() for l in labels]

# ─────────────────────────────────────────── 2) Welch t-검정
def stars(p):
    return "***" if p < .001 else "**" if p < .01 else "*" if p < .05 else "ns"

pairs = []
for i in range(len(labels)):
    for j in range(i + 1, len(labels)):
        t, p = stats.ttest_ind(groups[i], groups[j], equal_var=False)
        pairs.append((i, j, t, p))
        print(f"{labels[i]} vs {labels[j]}: t={t:.4f}, p={p:.4g} ({stars(p)})")

# ─────────────────────────────────────────── 3) 그래프
fig, ax = plt.subplots(figsize=(5.4, 2.8), dpi=400)
xs = np.arange(len(labels))
rng = np.random.default_rng(0)        # 점을 흩뿌리는 폭을 재현 가능하게 고정

bp = ax.boxplot(groups, positions=xs, widths=0.5, patch_artist=True,
                showfliers=False, zorder=2,
                medianprops=dict(linewidth=1.1),
                whiskerprops=dict(linewidth=0.9),
                capprops=dict(linewidth=0.9))
for k, (box, med, cap1, cap2, w1, w2) in enumerate(
        zip(bp["boxes"], bp["medians"], bp["caps"][0::2], bp["caps"][1::2],
            bp["whiskers"][0::2], bp["whiskers"][1::2])):
    face, edge = PALETTE[k % len(PALETTE)]
    box.set(facecolor=face, edgecolor=edge, linewidth=1.0)
    for el in (med, cap1, cap2, w1, w2):
        el.set_color(edge)

for k, (x, vals) in enumerate(zip(xs, groups)):
    face, edge = PALETTE[k % len(PALETTE)]
    jitter = rng.uniform(-0.11, 0.11, len(vals))
    ax.scatter(x + jitter, vals, s=18, facecolor="white", edgecolor=edge,
               linewidth=0.9, zorder=4)
    m, sd = vals.mean(), vals.std(ddof=1)
    ax.scatter([x], [m], marker="_", s=420, color=edge, linewidth=1.6, zorder=5)
    ax.text(x, vals.min() - 0.013, f"{m:.3f} ± {sd:.3f}", ha="center", va="top",
            fontsize=7.6, color="#333333", zorder=6)

# 유의성 브래킷: 이웃한 두 조건끼리만 그린다
top = max(v.max() for v in groups)
step = 0.016
for n, (i, j, t, p) in enumerate([x for x in pairs if x[1] - x[0] == 1]):
    y = top + step * (n + 1.1)
    ax.plot([i, i, j, j], [y - step * 0.28, y, y, y - step * 0.28],
            color="#6B6B6B", linewidth=0.8, zorder=5)
    ax.text((i + j) / 2, y + step * 0.08, f"{stars(p)}  p = {p:.3g}",
            ha="center", va="bottom", fontsize=7.6, color="#444444", zorder=5)

# 범례 대신 x축에 조건을 직접 적는다 (범례를 없애면 그림이 더 단순해진다)
SHORT = {l: l.replace("PDZ2 + ", "PDZ2\n+ ") for l in labels}
ax.set_xticks(xs)
ax.set_xticklabels([SHORT[l] for l in labels], fontsize=8.2)
ax.tick_params(axis="x", length=0, pad=4)
ax.set_ylim(0.830, 1.005)
ax.set_yticks(np.arange(0.84, 1.001, 0.04))
ax.set_ylabel("ipTM (결합면 신뢰도)", fontsize=9)
ax.tick_params(axis="y", labelsize=8, right=True, labelright=True)
ax.grid(axis="y", color="#DDDDDD", linewidth=0.6, linestyle=":", zorder=0)
ax.set_axisbelow(True)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
for side in ("left", "bottom"):
    ax.spines[side].set_color("#777777")

ax.annotate("상자 = 사분위수와 중앙값, 가로 막대 = 평균, 점 = 모델 5개, "
            "숫자는 평균 ± SD, y축은 0.84~1.00 구간만 확대",
            xy=(0.5, -0.20), xycoords="axes fraction", ha="center", va="top",
            fontsize=7.2, color="#666666")

fig.savefig("figure_boltz_iptm.png", bbox_inches="tight", facecolor="white")
fig.savefig("figure_boltz_iptm.pdf", bbox_inches="tight", facecolor="white")
print("saved: figure_boltz_iptm.png / .pdf, boltz_confidence.csv")
