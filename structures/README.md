# 구조 그림 (보고서 그림 2)

PSD-95 PDZ2–nNOS 결합의 구조적 근거를 보여 주는 3패널 그림을 만드는 코드.

## 파일
- `render_structures.py` — PyMOL 헤드리스 렌더링. 패널 3장(PNG)을 만든다.
- `compose_structures.py` — 패널 3장을 한 장으로 합치고 한글 라벨·색 범례를 붙인다.
- `1qav.cif` — RCSB PDB에서 내려받은 실험 구조 원본.
- `out/panelA|B|C.png` — 렌더링한 패널 3장. 합친 최종 그림은 저장소의 `figures/figure2_structures_pymol.png`.

## 데이터 출처
- **패널 A (실험 구조)**: PDB **1QAV**, X-ray, 해상도 **1.90 Å**.
  Hillier BJ, Christopherson KS, Prehoda KE, Bredt DS, Lim WA.
  *Unexpected modes of PDZ domain scaffolding revealed by structure of nNOS-syntrophin complex.*
  Science 1999;284:812–815. PMID 10221915, doi:10.1126/science.284.5415.812
  `curl -O https://files.rcsb.org/download/1QAV.cif`
  체인 A = α1-syntrophin PDZ, 체인 B = nNOS 확장 PDZ(잔기 번호가 1000번대로 매겨져 있어 Asp62→1062, Arg121→1121).
  염다리 Asp62 OD1 – Arg121 NH1 거리는 PyMOL로 측정해 3.46 Å.
- **패널 B, C (예측 구조)**: 직접 돌린 Boltz-2 결과(`../boltz/results/*/\*_model_0.cif`).
  실험 구조가 아니며, 색은 mmCIF B-factor 칸에 들어 있는 잔기별 pLDDT이다.

## 실행
```bash
pip install pymol-open-source matplotlib pillow numpy
pymol -cq render_structures.py     # out/panelA.png, panelB.png, panelC.png
python3 compose_structures.py      # out/figure_structures.png, .pdf
```
한글 라벨에는 Noto Sans KR(`/tmp/NotoKRfull.otf`, `NotoKRfull-B.otf`)을 쓴다.
