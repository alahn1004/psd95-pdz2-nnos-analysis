#!/usr/bin/env python3
"""
PSD-95 PDZ 도메인에 대한 nNOS-PDZ와 GluN2B C-말단의 결합 친화도(Ki) 비교 그래프.

양식은 수업에서 예시로 보여 준 Boltz-2 논문 그림을 따랐다.
(연한 파스텔 채움 + 진한 테두리, 오차막대, 양쪽 y축 눈금, 점선 격자, 아래쪽 가로 범례)

데이터 출처 (논문 보고값이며 직접 측정한 데이터가 아님):
    Bach A, et al. (2015) Biochemical investigations of the mechanism of action of
    small molecules ZL006 and IC87201 as potential inhibitors of the
    nNOS-PDZ/PSD-95-PDZ interactions. Sci Rep 5:12157. doi:10.1038/srep12157
    Fig. 4b, 형광편광(FP) 경쟁 실험의 Ki (평균 ± SEM)
        PSD-95 PDZ2   vs nNOS-PDZ  :   88 ± 14  nM
        PSD-95 PDZ2   vs GluN2B-C5 :  1.6 ± 0.02 µM
        PSD-95 PDZ1-2 vs nNOS-PDZ  :  810 ± 23  nM
        PSD-95 PDZ1-2 vs GluN2B-C5 :  4.8 ± 0.3 µM
    원 논문의 그림을 복제한 것이 아니라 보고된 수치를 옮겨 새로 그렸다.

주의: 원저자가 개별 측정값을 공개하지 않았으므로 통계 검정은 하지 않는다.
      막대 위 배수는 같은 PDZ 구성 안에서 두 Ki 의 비(선택성 창)일 뿐 검정 결과가 아니다.

실행: python3 plot_ki_bach2015.py
출력: figure_ki_bach2015.png (400 dpi), figure_ki_bach2015.pdf
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib import font_manager

# ─────────────────────────────────────────────────────────── 한글 글꼴
# 한글이 깨지면 아래 경로를 자신의 환경에 있는 한글 글꼴로 바꾼다.
#   Windows: C:/Windows/Fonts/malgun.ttf   macOS: /Library/Fonts/AppleGothic.ttf
FONT_PATH = "/tmp/NotoKRfull.otf"
try:
    font_manager.fontManager.addfont(FONT_PATH)
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT_PATH).get_name()
except Exception:
    pass
plt.rcParams.update({
    "axes.unicode_minus": False,
    "axes.linewidth": 0.8,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "ytick.minor.width": 0.6,
})

# ─────────────────────────────────────────────────────────── 데이터
LIGANDS = ["nNOS-PDZ (β-finger)", "GluN2B C-말단 5량체"]
GROUPS = ["PDZ2", "PDZ1-2"]
# Ki[nM], SEM[nM]
KI = {
    ("PDZ2", LIGANDS[0]): (88, 14),
    ("PDZ2", LIGANDS[1]): (1600, 20),
    ("PDZ1-2", LIGANDS[0]): (810, 23),
    ("PDZ1-2", LIGANDS[1]): (4800, 300),
}
STYLE = {                       # 색맹을 고려한 연한 색: (채움, 테두리)
    LIGANDS[0]: ("#CDE6D5", "#3E8E62"),
    LIGANDS[1]: ("#CFE0EC", "#2F6E96"),
}
TEXT = "#333333"


def label(v, e):
    """논문 표기와 같은 단위로 쓴다."""
    return f"{v:.0f} ± {e:.0f} nM" if v < 1000 else f"{v/1000:.1f} ± {e/1000:.2f} µM"


fig, ax = plt.subplots(figsize=(5.6, 2.6), dpi=400)

BAR_W, GAP = 0.34, 0.42
centres = [i * (2 * BAR_W + GAP) for i in range(len(GROUPS))]
for gi, g in enumerate(GROUPS):
    for li, lig in enumerate(LIGANDS):
        ki, sem = KI[(g, lig)]
        x = centres[gi] + (li - 0.5) * BAR_W * 1.06
        face, edge = STYLE[lig]
        ax.bar(x, ki, width=BAR_W, color=face, edgecolor=edge, linewidth=1.0, zorder=2)
        ax.errorbar(x, ki, yerr=sem, fmt="none", ecolor=edge,
                    elinewidth=0.9, capsize=2.5, capthick=0.9, zorder=3)
        ax.text(x, (ki + sem) * 1.12, label(ki, sem), ha="center", va="bottom",
                fontsize=7.4, color=TEXT, zorder=4)

    # 같은 PDZ 구성 안에서 두 Ki 의 비(선택성 창)를 브래킷으로 표시한다
    lo = KI[(g, LIGANDS[0])][0]
    hi = KI[(g, LIGANDS[1])][0]
    xs = centres[gi] - 0.5 * BAR_W * 1.06
    xe = centres[gi] + 0.5 * BAR_W * 1.06
    y = hi * 3.6
    ax.plot([xs, xs, xe, xe], [y / 1.30, y, y, y / 1.30],
            color="#6B6B6B", linewidth=0.8, zorder=5)
    ax.text(centres[gi], y * 1.10, f"{hi / lo:.1f}배", ha="center", va="bottom",
            fontsize=8.4, color="#444444", zorder=5)

ax.set_yscale("log")
ax.set_ylim(40, 4.5e4)
ax.set_yticks([1e2, 1e3, 1e4])
ax.set_ylabel("Ki (nM, 로그 눈금)", fontsize=9)
ax.set_xticks(centres)
ax.set_xticklabels(GROUPS, fontsize=9)
ax.set_xlim(centres[0] - BAR_W * 1.5, centres[-1] + BAR_W * 1.5)
ax.set_xlabel("PSD-95 PDZ 구성", fontsize=9, labelpad=5)
ax.tick_params(axis="y", labelsize=8, right=True, labelright=True, which="both")
ax.tick_params(axis="x", length=0)
ax.grid(axis="y", color="#DDDDDD", linewidth=0.6, linestyle=":", zorder=0)
ax.set_axisbelow(True)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
for side in ("left", "bottom"):
    ax.spines[side].set_color("#777777")

ax.legend(handles=[Patch(facecolor=f, edgecolor=e, label=k) for k, (f, e) in STYLE.items()],
          loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2, frameon=False,
          fontsize=8.2, handlelength=1.3, handleheight=0.9, columnspacing=1.6)
ax.annotate("배수 = 같은 PDZ 구성에서 GluN2B / nNOS 의 Ki 비 (선택성 창)",
            xy=(0.5, -0.33), xycoords="axes fraction", ha="center", va="top",
            fontsize=7.2, color="#666666")

fig.savefig("figure_ki_bach2015.png", bbox_inches="tight", facecolor="white")
fig.savefig("figure_ki_bach2015.pdf", bbox_inches="tight", facecolor="white")
print("saved: figure_ki_bach2015.png / .pdf")
