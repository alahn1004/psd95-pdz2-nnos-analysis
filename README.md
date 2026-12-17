# PSD-95(DLG4)–nNOS 결합 선택적 차단 펩타이드 — 보고서 그림·데이터·코드

분자생물학 개별 연구 보고서 *「허혈성 뇌졸중 신경보호를 위한 PSD-95–nNOS 결합 선택적 차단
펩타이드 개발 제안」* 에 들어간 그림 3개의 원자료, 분석 코드, 최종 그림을 모아 둔 저장소다.

## 그림을 무엇으로 만들었나

| 보고서 | 최종 그림 | 만든 도구 | 같은 값을 재현하는 코드 |
|---|---|---|---|
| 그림 1 | `figures/figure1_ki_prism.png` | **GraphPad Prism** | `python/plot_ki_bach2015.py` |
| 그림 2 | `figures/figure2_structures_pymol.png` | **PyMOL** (레이트레이싱) + matplotlib 합성 | `structures/render_structures.py`, `structures/compose_structures.py` |
| 그림 3 | `figures/figure3_iptm_prism.png` | **GraphPad Prism** | `python/plot_boltz_confidence.py` |

- **그림 1과 그림 3은 Prism으로 그렸다.** Prism에 넣은 입력은 `prism/` 에 있고, 그 값은
  모두 이 저장소의 원자료(`boltz/results/`, 아래 출처)에서 나온 것이다.
- **같은 데이터로 파이썬 스크립트도 작성해 두었다.** `python/` 의 코드는 같은 원자료를 읽어
  같은 평균·SD·Welch t-검정 값을 계산하고 그래프를 그린다. 그 출력은
  `python/output/` 에 따로 두었으며, **보고서에 실린 그림이 아니라 재현 확인용**이다.
  (스타일만 다르고 수치는 `figures/` 의 Prism 그림과 같다.)
- **그림 2는 Prism이 아니라 PyMOL로 렌더링했다.** 패널 3장을 `structures/out/` 에 만든 뒤
  matplotlib으로 한 장에 합쳤다.

## 폴더 구조

```
figures/            보고서에 실제로 실린 최종 그림 3개
prism/              Prism 입력
  ├ prism_input.xlsx        시트별 입력표
  ├ prism_data.pzfx         Prism 파일
  └ figure1_ki.csv, figure3_iptm_raw.csv,
    figure3_iptm_prism_layout.csv, figure3_welch_ttest.csv
python/             재현용 파이썬 코드
  └ output/         파이썬이 그린 그래프 (보고서용 아님, 재현 확인용)
boltz/              Boltz-2 입력 YAML과 직접 돌린 결과
  ├ inputs/         조건별 입력 서열
  └ results/        모델 0~4의 confidence JSON, 모델 0 구조(mmCIF), 집계 CSV
structures/         PyMOL 렌더링 코드, PDB 1QAV 원본, 패널 이미지
```

## 데이터 출처

- **그림 1**: Bach A, et al. *Sci Rep* 2015;5:12157 (doi:10.1038/srep12157) **Fig. 4b에 보고된**
  Ki 값을 옮겨 다시 그린 것이다. 직접 측정한 값이 아니다. 오차는 원 논문의 SEM이고,
  개별 측정값이 공개되어 있지 않아 통계 검정은 하지 않았다.
- **그림 2 (A)**: PDB **1QAV** (X선, 1.90 Å). Hillier BJ, et al. *Science* 1999;284:812–815
  (PMID 10221915). 원본 좌표를 `structures/1qav.cif` 에 그대로 두었다.
- **그림 2 (B)(C), 그림 3**: 이 저장소에서 **직접 돌린** Boltz-2 결과(`boltz/results/`).
  예측 구조이며 실험 구조가 아니다.

## 결과 요약 (모델 5개, 평균 ± SD)

| 조건 | ipTM |
|---|---|
| PSD-95 PDZ2 + nNOS 확장 PDZ (야생형) | 0.923 ± 0.007 |
| PSD-95 PDZ2 + nNOS 확장 PDZ R121Q (음성 대조) | 0.876 ± 0.018 |
| PSD-95 PDZ2 + GluN2B C-말단 9량체 | 0.960 ± 0.006 |

Welch t-검정: 야생형 vs R121Q **p = 0.0028**, 야생형 vs GluN2B p = 2.4e-05,
R121Q vs GluN2B p = 2.4e-04.

## 해석할 때의 한계

- **ipTM은 예측 구조의 신뢰도 지표이지 결합 친화도가 아니다.** ipTM이 높다고 더 세게
  결합한다는 뜻이 아니며, 특히 **크기가 크게 다른 파트너끼리(확장 PDZ 도메인 vs 9량체
  펩타이드) 직접 비교하는 것은 제한적**이다.
- **n = 5는 독립적인 실험 반복이 아니라 같은 모델의 예측 시드(diffusion sample) 5개다.**
  따라서 위의 p 값은 시드 간 흩어짐에 대한 참고 수치로만 읽어야 하고, 실험적 유의성으로
  해석할 수 없다.
- **CPU 환경에서 돌렸고 메모리 제한 때문에 MSA를 줄여서(`--max_msa_seqs 1024`,
  `--num_subsampled_msa 256`) 예측했다.** GPU에서 전체 MSA로 돌리면 값이 달라질 수 있다.
- 제시된 결합 계면과 R121Q 변이 효과는 모두 **예측**이며 실험적 검증이 필요하다.

## 환경

```bash
python3.11 -m venv .venv && source .venv/bin/activate   # 3.13에서는 의존성 빌드가 실패한다
pip install boltz matplotlib pandas scipy pymol-open-source pillow numpy openpyxl
```

한글 라벨에는 Noto Sans KR을 쓴다. 파이썬 스크립트는 `/tmp/NotoKRfull.otf`,
`/tmp/NotoKRfull-B.otf` 경로를 보므로, 다른 곳에 설치했다면 그 경로만 고치면 된다.

## 재현 순서

```bash
# 1) Boltz-2 co-folding (CPU 기준 조건당 2~7분)
cd boltz
for f in 01_pdz2_nnos 02_pdz2_glun2b 04_pdz2_nnos_R121Q; do
  boltz predict inputs/$f.yaml --out_dir out --accelerator cpu --use_msa_server \
    --diffusion_samples 5 --recycling_steps 3 --sampling_steps 50 \
    --num_workers 0 --max_msa_seqs 1024 --num_subsampled_msa 256
done
# 메모리 15 GB 환경에서는 --max_msa_seqs / --num_subsampled_msa 를 꼭 줘야 OOM 이 안 난다.

# 2) ipTM 집계 + Welch t-검정 + 그래프 (그림 3 재현)
cd ../python
python3 plot_boltz_confidence.py \
  "PDZ2 + nNOS-PDZ (야생형)=../boltz/results/01_pdz2_nnos" \
  "PDZ2 + nNOS-PDZ R121Q (음성 대조)=../boltz/results/04_pdz2_nnos_R121Q" \
  "PDZ2 + GluN2B C-말단 9량체=../boltz/results/02_pdz2_glun2b"

# 3) Prism 입력 다시 만들기 (xlsx / csv / pzfx)
python3 make_prism_tables.py
python3 make_pzfx.py
python3 verify_pzfx.py        # pzfx 안의 값이 원자료와 같은지 대조

# 4) 구조 렌더링 (그림 2)
cd ../structures
pymol -cq render_structures.py      # out/panelA~C.png
python3 compose_structures.py       # out/figure_structures.png

# 5) 논문 보고 Ki 값 그래프 (그림 1 재현)
cd ../python && python3 plot_ki_bach2015.py
```

`boltz/inputs/03_pdz2_designed_peptide.yaml` 은 설계 펩타이드용 템플릿이며,
서열이 아직 정해지지 않아 **실행하지 않았다**. 결과도 들어 있지 않다.
