#!/usr/bin/env python3
"""render_structures.py 가 만든 패널 3장을 한 장의 그림으로 합치고
한글 라벨과 색 범례를 붙인다.  출력: figure_structures.png / .pdf"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
from matplotlib import font_manager
from PIL import Image
import numpy as np

for p in ("/tmp/NotoKRfull.otf", "/tmp/NotoKRfull-B.otf"):
    font_manager.fontManager.addfont(p)
plt.rcParams["font.family"] = "Noto Sans KR"
plt.rcParams["axes.unicode_minus"] = False


def trim(path, pad=12):
    """흰 여백을 잘라낸다."""
    im = Image.open(path).convert("RGB")
    a = np.asarray(im)
    mask = (a < 247).any(axis=2)
    ys, xs = np.where(mask)
    box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0),
           min(xs.max() + pad, a.shape[1]), min(ys.max() + pad, a.shape[0]))
    return im.crop(box)


PANELS = [
    ("out/panelA.png", "(A) 실험 구조 · PDB 1QAV (1.90 Å)"),
    ("out/panelB.png", "(B) 예측 · PDZ2 + nNOS 확장 PDZ"),
    ("out/panelC.png", "(C) 예측 · PDZ2 + GluN2B 9량체"),
]

def pad_to(im, ratio):
    """세 패널의 가로세로비를 맞춰 같은 크기로 보이게 한다."""
    w, h = im.size
    tw, th = (w, int(round(w / ratio))) if w / h > ratio else (int(round(h * ratio)), h)
    canvas = Image.new("RGB", (max(tw, w), max(th, h)), "white")
    canvas.paste(im, ((canvas.width - w) // 2, (canvas.height - h) // 2))
    return canvas


imgs = [trim(p) for p, _ in PANELS]
RATIO = max(im.size[0] / im.size[1] for im in imgs)
imgs = [pad_to(im, RATIO) for im in imgs]

fig = plt.figure(figsize=(6.2, 2.75), dpi=400)
gs = fig.add_gridspec(2, 3, height_ratios=[1, 0.22], hspace=0.02, wspace=0.02,
                      left=0.012, right=0.988, top=0.90, bottom=0.03)

for i, ((path, title), im) in enumerate(zip(PANELS, imgs)):
    ax = fig.add_subplot(gs[0, i])
    ax.imshow(im)
    ax.set_axis_off()
    fig.text((i + 0.5) / 3, 0.955, title, ha="center", va="center", fontsize=7.4)

# (A) 범례
axl = fig.add_subplot(gs[1, 0]); axl.set_axis_off()
axl.legend(handles=[
    Patch(facecolor="#CCCCD1", edgecolor="#8A8A92", label="syntrophin PDZ"),
    Patch(facecolor="#B0DBBF", edgecolor="#3E8E62", label="nNOS 확장 PDZ"),
    Patch(facecolor="#3D8F61", edgecolor="#2A6845", label="β-finger"),
], loc="upper center", ncol=3, fontsize=6.4, frameon=False,
    handlelength=1.1, handleheight=0.9, columnspacing=1.0)
axl.text(0.5, 0.06, "진회색 스틱: Asp62–Arg121 염다리 (3.5 Å)", ha="center",
         va="top", fontsize=6.4, transform=axl.transAxes, color="0.25")

# (B)(C) pLDDT 색 막대
axc = fig.add_subplot(gs[1, 1:]); axc.set_axis_off()
bands = [("#FF7C45", "< 50"), ("#FFDB54", "50–70"),
         ("#66C2EB", "70–90"), ("#0054BA", "> 90")]
x0, w, y0, h = 0.30, 0.10, 0.52, 0.22
for j, (c, lab) in enumerate(bands):
    axc.add_patch(Rectangle((x0 + j * w, y0), w, h, facecolor=c,
                            edgecolor="0.4", lw=0.5, transform=axc.transAxes,
                            clip_on=False))
    axc.text(x0 + (j + 0.5) * w, y0 - 0.04, lab, ha="center", va="top",
             fontsize=6.2, transform=axc.transAxes)
axc.text(x0 - 0.02, y0 + h / 2, "pLDDT", ha="right", va="center",
         fontsize=6.8, transform=axc.transAxes)
axc.text(0.5, 0.06, "연한 쪽이 PSD-95 PDZ2, 진한 쪽이 결합 상대",
         ha="center", va="top", fontsize=6.4, transform=axc.transAxes, color="0.25")

fig.savefig("out/figure_structures.png", dpi=400, facecolor="white")
fig.savefig("out/figure_structures.pdf", facecolor="white")
print("saved")
