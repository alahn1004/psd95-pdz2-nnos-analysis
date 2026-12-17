# PSD-95 PDZ2 결합 파트너 비교 — 구조 예측 및 그래프 코드

허혈성 뇌졸중 신경보호 펩타이드 제안서(PSD-95–nNOS 결합 선택적 차단)에 쓰인
데이터 처리·시각화 코드입니다.

## 1. 폴더 구성

```
python/
  plot_ki_bach2015.py        # 논문 보고값(Ki) 그래프 — 그림 1 재현
  plot_boltz_confidence.py   # Boltz 출력(JSON)을 모아 그래프 + Welch t-검정 — 그림 3 재현
boltz/
  inputs/                    # Boltz-2 co-folding 입력 YAML
  results/                   # 모델 0~4 confidence JSON, 모델 0 mmCIF, 집계 CSV
```

보고서에 실린 그림 1·3은 Prism으로 그렸고, 위 스크립트는 같은 원자료에서 같은 값을
재현하는 코드다. 자세한 내용은 저장소 최상위 README.md 참고.

## 2. 서열 출처 (2026-12-17 UniProt에서 직접 내려받음)

| 사슬 | 단백질 | UniProt | 사용 구간 | 길이 |
|---|---|---|---|---|
| A | PSD-95 (DLG4), 사람 | P78352 | 155–249 (PDZ2) | 95 aa |
| B | nNOS (NOS1), 생쥐 | Q9JJ30 | 12–134 (β-finger 포함 확장 PDZ) | 123 aa |
| B | GluN2B (GRIN2B), 사람 | Q13224 | C-말단 9량체 KLSSIESDV | 9 aa |

구간은 Bach et al. (2015) *Sci Rep* 5:12157의 Methods에 적힌 재조합 단백질 구간과
같게 맞추었습니다. 그래야 그림 1의 Ki 값과 같은 분자를 비교하게 됩니다.

## 3. Boltz-2 실행 방법

```bash
# 설치 (Python 3.11 권장. 3.13에서는 의존성 빌드가 실패한다)
python3.11 -m venv .venv && . .venv/bin/activate
pip install boltz

# 실제로 사용한 실행 명령 (GPU 없이 CPU로 실행)
for f in 01_pdz2_nnos 02_pdz2_glun2b 04_pdz2_nnos_R121Q; do
  boltz predict inputs/$f.yaml --out_dir out --accelerator cpu --use_msa_server \
        --diffusion_samples 5 --recycling_steps 3 --sampling_steps 50 \
        --num_workers 0 --max_msa_seqs 1024 --num_subsampled_msa 256
done
```

- `--accelerator cpu`: GPU가 없는 환경이라 CPU로 돌렸다. PDZ2+9량체는 약 2분, PDZ2+nNOS(218잔기)는
  약 7분 걸렸다(4코어).
- `--max_msa_seqs 1024 --num_subsampled_msa 256`: 기본값으로는 메모리(15 GB)가 부족해 중단되어 줄였다.
- `--sampling_steps 50`: 기본값(200)보다 줄여 실행 시간을 맞추었다. 설정을 바꾸면 값이 달라지므로
  캡션에 실행 설정을 함께 적었다.

- `03_pdz2_designed_peptide.yaml`의 B 사슬 자리에 본인이 설계한 펩타이드 서열을 넣고 돌립니다.
- 기본값으로 모델이 5개(seed 0–4) 나오며, 각 모델의 `confidence_*.json`에
  `iptm`, `ptm`, `complex_plddt`, `confidence_score`가 들어 있습니다.
- 웹에서 돌릴 경우(래퍼 사이트, 월 10건 무료)도 같은 JSON/CSV를 내려받을 수 있습니다.
- **단백질–단백질 복합체에는 Boltz-2의 결합친화도(affinity) 예측이 적용되지 않습니다.**
  소분자 리간드에만 해당하므로, 여기서는 ipTM·pTM·pLDDT만 비교합니다.

## 4. 그래프와 통계

```bash
pip install matplotlib pandas scipy
python plot_boltz_confidence.py out/01_pdz2_nnos out/02_pdz2_glun2b out/03_pdz2_designed
```

- `boltz_confidence.csv` : 모든 모델의 지표를 모은 표
- `figure_boltz_iptm.png` : 조건별 ipTM 비교(개별 점 + 평균 ± SD)
- 조건 쌍마다 Welch t-검정(`scipy.stats.ttest_ind(equal_var=False)`) 결과를 출력합니다.

## 5. 실제 실행 결과 (2026-12-17)

조건당 모델 5개, ipTM 평균 ± SD:

| 조건 | ipTM | complex pLDDT |
|---|---|---|
| PDZ2 + nNOS 확장 PDZ (야생형) | 0.923 ± 0.007 | 0.928 |
| PDZ2 + nNOS 확장 PDZ R121Q | 0.876 ± 0.018 | 0.924 |
| PDZ2 + GluN2B C-말단 9량체 | 0.960 ± 0.006 | 0.965 |

Welch t-검정: 야생형 vs R121Q p = 0.0028, 야생형 vs GluN2B p = 2.4e-05,
R121Q vs GluN2B p = 2.4e-04.

R121Q는 Tochio et al. (2000)에서 β-finger 구조를 무너뜨린다고 보고된 변이로, 음성 대조로 넣었다.
예측 신뢰도가 유의하게 낮아진 것은 모델이 이 잔기의 기여를 반영한다는 뜻이지만, ipTM은 구조
예측의 신뢰도이지 결합력이 아니다. 9잔기 펩타이드와 123잔기 도메인의 ipTM을 직접 비교하는 것도
한계가 있으므로, 해석은 조건 사이의 상대 비교에 한정한다.

## 6. 원칙

- 실제로 실행해서 나온 출력만 그래프와 본문에 씁니다. 수치를 손으로 만들어 넣지 않습니다.
- 모델 수가 적으므로(조건당 5개) t-검정 결과는 참고치이며, 표본 수를 캡션에 밝힙니다.
- 그림 1은 Bach et al. (2015)에 **보고된 값**을 다시 그린 것이며 직접 측정한 데이터가
  아니라는 점을 캡션에 명시했습니다. 원 논문의 그림을 복제하지 않았습니다.
