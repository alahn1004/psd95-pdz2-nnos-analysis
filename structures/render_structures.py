#!/usr/bin/env python3
"""
단백질 구조 그림 렌더링 (PyMOL 헤드리스)

- 패널 A : 실험 구조 PDB 1QAV (X-ray, 1.90 A)
           nNOS 확장 PDZ 의 beta-finger 가 syntrophin PDZ 홈에 삽입된 모습.
           Asp62-Arg121 염다리(3.5 A)를 스틱으로 표시.
- 패널 B : Boltz-2 예측 구조 PSD-95 PDZ2 + nNOS 확장 PDZ (야생형)
- 패널 C : Boltz-2 예측 구조 PSD-95 PDZ2 + GluN2B C-말단 9량체
           B, C 는 B-factor 컬럼에 들어 있는 pLDDT 로 색칠 (AlphaFold 관례 색)

실행:  pymol -cq render_structures.py
출력:  out/panelA.png, out/panelB.png, out/panelC.png
"""
from pymol import cmd

PDB_DIR = "pdb"
BOLTZ = "../boltz/results"   # 저장소 기준 상대 경로
OUT = "out"
W, H = 1200, 1000

# 그래프 그림과 맞춘 색 (연한 면 + 진한 강조)
cmd.set_color("pdzgrey",  [0.80, 0.80, 0.82])   # 상대 PDZ (회색)
cmd.set_color("nnospale", [0.69, 0.86, 0.75])   # nNOS 전체 (연녹)
cmd.set_color("nnosdeep", [0.24, 0.56, 0.38])   # beta-finger (진녹)
# pLDDT 구간색 (AlphaFold 관례, 약간 연하게)
cmd.set_color("plddt_vh", [0.00, 0.33, 0.73])   # >90  매우 높음
cmd.set_color("plddt_h",  [0.40, 0.76, 0.92])   # 70-90 높음
cmd.set_color("plddt_m",  [1.00, 0.86, 0.33])   # 50-70 낮음
cmd.set_color("plddt_l",  [1.00, 0.49, 0.27])   # <50  매우 낮음


def base_setup():
    cmd.bg_color("white")
    cmd.set("ray_opaque_background", 1)
    cmd.set("antialias", 2)
    cmd.set("cartoon_fancy_helices", 1)
    cmd.set("ray_shadows", 0)
    cmd.set("specular", 0.15)


def color_by_plddt(obj):
    """B-factor(=pLDDT, 0-100)를 구간별로 색칠한다."""
    cmd.color("plddt_l", f"{obj} and b < 50")
    cmd.color("plddt_m", f"{obj} and b > 50 and b < 70")
    cmd.color("plddt_h", f"{obj} and b > 70 and b < 90")
    cmd.color("plddt_vh", f"{obj} and b > 90")


def panel_A():
    cmd.delete("all"); base_setup()
    cmd.load(f"{PDB_DIR}/1qav.cif", "qav")
    cmd.hide("everything")
    cmd.show("cartoon", "qav and polymer")
    cmd.color("pdzgrey", "qav and chain A")              # syntrophin PDZ
    cmd.color("nnospale", "qav and chain B")             # nNOS 확장 PDZ
    cmd.color("nnosdeep", "qav and chain B and resi 1100-1126")  # beta-finger
    # Asp62 - Arg121 염다리 (1QAV 에서는 1000 번대로 번호가 매겨져 있다)
    cmd.show("sticks", "qav and chain B and resi 1062+1121 and sidechain")
    cmd.color("grey20", "qav and chain B and resi 1062+1121 and elem C")
    cmd.distance("sb", "qav and chain B and resi 1062 and name OD1",
                 "qav and chain B and resi 1121 and name NH1")
    cmd.color("grey30", "sb"); cmd.hide("labels", "sb")
    cmd.set("dash_width", 2.5); cmd.set("dash_gap", 0.35)
    cmd.orient("qav"); cmd.turn("y", 20); cmd.zoom("qav", 1)
    cmd.ray(W, H); cmd.png(f"{OUT}/panelA.png", dpi=300)


def panel_boltz(tag, cif, out, ligand_label):
    cmd.delete("all"); base_setup()
    cmd.load(cif, tag)
    cmd.hide("everything")
    cmd.show("cartoon", f"{tag} and polymer")
    color_by_plddt(tag)
    # 수용체(PSD-95 PDZ2)는 반투명, 결합 상대는 불투명하게 그려 구분한다
    chains = cmd.get_chains(tag)
    cmd.set("cartoon_transparency", 0.55, f"{tag} and chain {chains[0]}")
    cmd.set("cartoon_transparency", 0.0, f"{tag} and chain {chains[-1]}")
    if cmd.count_atoms(f"{tag} and chain {chains[-1]} and name CA") <= 15:
        # 짧은 펩타이드는 측쇄까지 스틱으로 보여 준다
        cmd.show("sticks", f"{tag} and chain {chains[-1]} and sidechain")
        cmd.set("stick_radius", 0.14)
    cmd.orient(tag); cmd.zoom(tag, 1)
    cmd.ray(W, H); cmd.png(out, dpi=300)
    print(tag, "chains", chains, "->", out)


panel_A()
panel_boltz("nnos", f"{BOLTZ}/01_pdz2_nnos/01_pdz2_nnos_model_0.cif",
            f"{OUT}/panelB.png", "nNOS 확장 PDZ")
panel_boltz("glun2b", f"{BOLTZ}/02_pdz2_glun2b/02_pdz2_glun2b_model_0.cif",
            f"{OUT}/panelC.png", "GluN2B C-말단 9량체")
print("done")
