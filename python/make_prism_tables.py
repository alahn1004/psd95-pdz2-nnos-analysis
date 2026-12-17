#!/usr/bin/env python3
"""Prism에 그대로 붙여 넣을 수 있게 그림 1, 그림 3의 수치를 시트별로 정리한다."""
import json, glob, os
import pandas as pd
from scipy import stats

BOLTZ = "../boltz/results"   # 저장소 기준 상대 경로
CONDS = [
    ("PDZ2 + nNOS-PDZ (야생형)", "01_pdz2_nnos"),
    ("PDZ2 + nNOS-PDZ R121Q (음성 대조)", "04_pdz2_nnos_R121Q"),
    ("PDZ2 + GluN2B C-말단 9량체", "02_pdz2_glun2b"),
]

# ── 그림 3: Boltz-2 모델별 원자료 ────────────────────────────────────
rows = []
for label, d in CONDS:
    for f in sorted(glob.glob(f"{BOLTZ}/{d}/confidence_*_model_*.json")):
        j = json.load(open(f))
        rows.append({
            "조건": label,
            "모델": int(os.path.basename(f).rsplit("_", 1)[1].split(".")[0]),
            "ipTM": j["iptm"],
            "pTM": round(j["ptm"], 4),
            "complex_pLDDT": round(j["complex_plddt"], 4),
            "complex_ipLDDT": round(j["complex_iplddt"], 4),
            "confidence_score": round(j["confidence_score"], 4),
        })
raw = pd.DataFrame(rows).sort_values(["조건", "모델"], key=lambda s: s.map(
    {l: i for i, (l, _) in enumerate(CONDS)}) if s.name == "조건" else s)

# 검정은 반올림하지 않은 값으로 한다 (그래프에 쓴 p 값과 똑같이 나오도록)
# Prism Column table 형식: 조건이 열, 모델 5개가 행
wide = raw.pivot(index="모델", columns="조건", values="ipTM")[[l for l, _ in CONDS]].round(4)
wide.index = [f"model_{i}" for i in wide.index]

summary = raw.groupby("조건", sort=False).agg(
    n=("ipTM", "size"), 평균=("ipTM", "mean"), SD=("ipTM", "std"),
    SEM=("ipTM", lambda s: s.std() / len(s) ** 0.5),
    최솟값=("ipTM", "min"), 최댓값=("ipTM", "max")).round(4).reset_index()

# Welch t-검정 (Prism의 unpaired t test with Welch's correction 과 같다)
tests = []
for i in range(len(CONDS)):
    for j in range(i + 1, len(CONDS)):
        a = raw[raw["조건"] == CONDS[i][0]]["ipTM"]
        b = raw[raw["조건"] == CONDS[j][0]]["ipTM"]
        t, p = stats.ttest_ind(a, b, equal_var=False)
        tests.append({"비교 1": CONDS[i][0], "비교 2": CONDS[j][0],
                      "t": round(t, 4), "p (Welch)": f"{p:.3g}",
                      "유의 표기": "***" if p < .001 else "**" if p < .01 else "*" if p < .05 else "ns"})
tests = pd.DataFrame(tests)

# ── 그림 1: Bach et al. 2015 Sci Rep 5:12157, Fig. 4b 보고값 ─────────
ki = pd.DataFrame([
    {"PSD-95 구성": "PDZ2",   "리간드": "nNOS-PDZ (β-finger)", "Ki (nM)": 88,   "오차 (nM)": 14,  "오차 종류": "SEM"},
    {"PSD-95 구성": "PDZ2",   "리간드": "GluN2B C-말단 5량체", "Ki (nM)": 1600, "오차 (nM)": 20,  "오차 종류": "SEM"},
    {"PSD-95 구성": "PDZ1-2", "리간드": "nNOS-PDZ (β-finger)", "Ki (nM)": 810,  "오차 (nM)": 23,  "오차 종류": "SEM"},
    {"PSD-95 구성": "PDZ1-2", "리간드": "GluN2B C-말단 5량체", "Ki (nM)": 4800, "오차 (nM)": 300, "오차 종류": "SEM"},
])
ki["원 논문 표기"] = ["88 ± 14 nM", "1.6 ± 0.02 µM", "810 ± 23 nM", "4.8 ± 0.3 µM"]

readme = pd.DataFrame({"항목": [
    "그림 1 (Ki) 데이터", "그림 1 출처", "그림 1 Prism 입력",
    "그림 1 주의",
    "그림 3 (ipTM) 데이터", "그림 3 출처", "그림 3 Prism 입력",
    "그림 3 Prism 검정", "그림 3 그래프 설정",
], "내용": [
    "시트 '그림1_Ki'",
    "Bach A, et al. Sci Rep 2015;5:12157 (doi:10.1038/srep12157) Fig. 4b 보고값. 직접 측정한 값이 아님",
    "Grouped 표를 'Mean, SD/SEM, N' 입력 형식으로 만들고 Ki 와 오차를 넣는다. "
    "Y축은 Format Axis > Scale 에서 Log10 으로 바꾼다",
    "원 논문에 개별 측정값이 없어 통계 검정은 할 수 없다. 오차막대는 SEM 이다",
    "시트 '그림3_ipTM_원자료'(긴 형식)와 '그림3_ipTM_Prism'(열=조건, 행=모델 5개)",
    "직접 실행한 Boltz-2 결과. 조건당 diffusion_samples 5 로 얻은 모델 0~4",
    "'그림3_ipTM_Prism' 시트를 그대로 복사해 Prism 의 Column 표에 붙여 넣는다",
    "Analyze > Column analyses > t tests (and nonparametric tests) 에서 "
    "Unpaired t test 를 고르고 'Welch's correction' 을 체크한다. 세 조건을 한 번에 비교하려면 "
    "One-way ANOVA > Brown-Forsythe and Welch ANOVA + Dunnett T3 를 쓴다",
    "막대는 평균, 오차막대는 SD, 개별 모델 5개는 점으로 겹쳐 표시(Scatter with bar)",
]})

out = "../prism/prism_input.xlsx"
with pd.ExcelWriter(out, engine="openpyxl") as xl:
    readme.to_excel(xl, sheet_name="읽어보기", index=False)
    ki.to_excel(xl, sheet_name="그림1_Ki", index=False)
    wide.to_excel(xl, sheet_name="그림3_ipTM_Prism")
    raw.to_excel(xl, sheet_name="그림3_ipTM_원자료", index=False)
    summary.to_excel(xl, sheet_name="그림3_요약통계", index=False)
    tests.to_excel(xl, sheet_name="그림3_Welch_t검정", index=False)
    for ws in xl.book.worksheets:
        for col in ws.columns:
            w = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(w + 2, 10), 64)

# csv 도 같이 (Prism 에 바로 붙여 넣기 편하게)
cdir = "../prism"
os.makedirs(cdir, exist_ok=True)
ki.to_csv(f"{cdir}/figure1_ki.csv", index=False, encoding="utf-8-sig")
wide.to_csv(f"{cdir}/figure3_iptm_prism_layout.csv", encoding="utf-8-sig")
raw.to_csv(f"{cdir}/figure3_iptm_raw.csv", index=False, encoding="utf-8-sig")
tests.to_csv(f"{cdir}/figure3_welch_ttest.csv", index=False, encoding="utf-8-sig")

print(wide.to_string(), "\n")
print(summary.to_string(index=False), "\n")
print(tests.to_string(index=False))
print("\nsaved", out)
