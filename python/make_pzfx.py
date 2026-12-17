#!/usr/bin/env python3
"""보고서 그림 1·그림 3의 수치를 GraphPad Prism .pzfx 파일로 쓴다.

.pzfx 는 XML 이다. 구조는 GraphPad 가 공개한 pzfx 스키마와, 그 형식을 읽고 쓰는
공개 구현(R 패키지 pzfx 의 write_pzfx, 파이썬 pypzfx)의 출력 구조를 따랐다.

  <GraphPadPrismFile PrismXMLVersion="5.00">
    <Created><OriginalVersion .../></Created>
    <InfoSequence><Ref ID="Info0" Selected="1"/></InfoSequence>
    <Info ID="Info0"> ... </Info>
    <TableSequence><Ref ID="Table0" Selected="1"/>...</TableSequence>
    <Table ID="Table0" XFormat=".." YFormat=".." Replicates=".." TableType=".."
           EVFormat="AsteriskAfterNumber">
      <Title/><RowTitlesColumn/><YColumn><Title/><Subcolumn><d>값</d>...</Subcolumn></YColumn>
    </Table>
  </GraphPadPrismFile>
"""
import datetime as dt
import glob, json, os
import xml.etree.ElementTree as ET

BOLTZ = "../boltz/results"   # 저장소 기준 상대 경로
OUT = "../prism/prism_data.pzfx"

CONDS = [
    ("PDZ2 + nNOS-PDZ (야생형)", "01_pdz2_nnos"),
    ("PDZ2 + nNOS-PDZ R121Q (음성 대조)", "04_pdz2_nnos_R121Q"),
    ("PDZ2 + GluN2B C-말단 9량체", "02_pdz2_glun2b"),
]


def iptm_values(d):
    out = []
    for f in sorted(glob.glob(f"{BOLTZ}/{d}/confidence_*_model_*.json")):
        out.append(round(json.load(open(f))["iptm"], 4))
    return out


def sub(parent, tag, text=None, **attrs):
    e = ET.SubElement(parent, tag, {k: str(v) for k, v in attrs.items()})
    if text is not None:
        e.text = str(text)
    return e


def add_column(table, tag, title, subcolumns, decimals, width=None):
    """subcolumns: 값 리스트의 리스트. None 은 빈 칸."""
    col = ET.SubElement(table, tag, {
        "Width": str(width if width else 89 * len(subcolumns)),
        "Decimals": str(decimals),
        "Subcolumns": str(len(subcolumns)),
    })
    sub(col, "Title", title)
    for vals in subcolumns:
        sc = ET.SubElement(col, "Subcolumn")
        for v in vals:
            sub(sc, "d", "" if v is None else v)
    return col


root = ET.Element("GraphPadPrismFile", {"PrismXMLVersion": "5.00"})
created = ET.SubElement(root, "Created")
ET.SubElement(created, "OriginalVersion", {
    "CreatedByProgram": "GraphPad Prism",
    "CreatedByVersion": "6.0f.254",
    "Login": "",
    "DateTime": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00"),
})

# ── 프로젝트 정보(출처 메모) ────────────────────────────────────────
ET.SubElement(ET.SubElement(root, "InfoSequence"), "Ref", {"ID": "Info0", "Selected": "1"})
info = ET.SubElement(root, "Info", {"ID": "Info0"})
sub(info, "Title", "Project info")
notes = ET.SubElement(info, "Notes")
font = ET.SubElement(notes, "Font", {"Color": "#000000", "Face": "Helvetica"})
NOTE_LINES = [
    "PSD-95(DLG4)–nNOS 결합 선택적 차단 펩타이드 제안서 그림 데이터",
    "[Table 1] 그림 1 Ki — Bach A, et al. Sci Rep 2015;5:12157 (doi:10.1038/srep12157) Fig. 4b 에 "
    "보고된 값. 직접 측정한 값이 아님. 오차는 SEM 이고, 원 논문에 n 과 개별 측정값이 없어 "
    "N 칸은 비워 두었다. 표 형식은 Mean/SD/N 으로 저장되어 있으므로 Prism 에서 "
    "Change > Format Data Table 로 Mean/SEM/N 으로 바꾸면 라벨이 맞는다. "
    "Y축은 Format Axis > Scale 에서 Log10 으로 바꾼다.",
    "[Table 2] 그림 3 ipTM — 직접 실행한 Boltz-2 co-folding 결과. 조건당 diffusion_samples 5 로 "
    "얻은 모델 0~4 의 ipTM. Analyze > t tests > Unpaired t test 에서 Welch's correction 을 켜면 "
    "야생형 vs R121Q p=0.0028 이 나온다.",
]
# Notes 본문: 첫 줄은 Font 의 텍스트, 이후 줄은 <BR/> 뒤에 붙인다
font.text = NOTE_LINES[0]
for line in NOTE_LINES[1:]:
    ET.SubElement(font, "BR").tail = line

for name, value in [
    ("그림 1 출처", "Bach et al., Sci Rep 2015;5:12157, Fig. 4b (보고값)"),
    ("그림 3 출처", "직접 실행한 Boltz-2 co-folding (모델 5개)"),
    ("그림 3 Welch t-검정", "야생형 vs R121Q p=0.0028; 야생형 vs GluN2B p=2.38e-05; R121Q vs GluN2B p=0.000243"),
]:
    c = ET.SubElement(info, "Constant")
    sub(c, "Name", name)
    sub(c, "Value", value)

# ── 표 차례 ─────────────────────────────────────────────────────────
seq = ET.SubElement(root, "TableSequence")
ET.SubElement(seq, "Ref", {"ID": "Table0", "Selected": "1"})
ET.SubElement(seq, "Ref", {"ID": "Table1"})

# ── Table0: 그림 1 Ki (Mean / SD(=SEM) / N) ────────────────────────
t0 = ET.SubElement(root, "Table", {
    "ID": "Table0", "XFormat": "none", "YFormat": "SDN", "Replicates": "3",
    "TableType": "OneWay", "EVFormat": "AsteriskAfterNumber"})
sub(t0, "Title", "그림 1. Ki (nM) — Bach et al. 2015 Fig. 4b 보고값, 오차는 SEM")
rt = ET.SubElement(t0, "RowTitlesColumn", {"Width": "70"})
sc = ET.SubElement(rt, "Subcolumn")
for r in ["PDZ2", "PDZ1-2"]:
    sub(sc, "d", r)
# 열 = 리간드, 행 = PSD-95 구성, 소수점 아래 자리 2
add_column(t0, "YColumn", "nNOS-PDZ (β-finger)",
           [[88, 810], [14, 23], [None, None]], decimals=2)
add_column(t0, "YColumn", "GluN2B C-말단 5량체",
           [[1600, 4800], [20, 300], [None, None]], decimals=2)

# ── Table1: 그림 3 ipTM (조건 3열 × 모델 5행) ──────────────────────
t1 = ET.SubElement(root, "Table", {
    "ID": "Table1", "XFormat": "none", "YFormat": "replicates", "Replicates": "1",
    "TableType": "OneWay", "EVFormat": "AsteriskAfterNumber"})
sub(t1, "Title", "그림 3. Boltz-2 ipTM (조건당 모델 5개)")
rt = ET.SubElement(t1, "RowTitlesColumn", {"Width": "70"})
sc = ET.SubElement(rt, "Subcolumn")
for i in range(5):
    sub(sc, "d", f"model_{i}")
IPTM = {}
for label, d in CONDS:
    vals = iptm_values(d)
    IPTM[label] = vals
    add_column(t1, "YColumn", label, [vals], decimals=4, width=89)

ET.indent(root, space="  ")
ET.ElementTree(root).write(OUT, encoding="UTF-8", xml_declaration=True)
print("saved", OUT, os.path.getsize(OUT), "bytes")
json.dump(IPTM, open("output/expected_iptm.json", "w"), ensure_ascii=False)
