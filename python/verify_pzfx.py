#!/usr/bin/env python3
"""만든 .pzfx 를 다시 읽어 원자료와 값이 일치하는지 확인한다.
R 패키지 pzfx 의 read_pzfx 와 같은 방식(Table > YColumn > Subcolumn > d)으로 읽는다."""
import glob, json, sys
import xml.etree.ElementTree as ET

PATH = "../prism/prism_data.pzfx"
root = ET.parse(PATH).getroot()
assert root.tag == "GraphPadPrismFile", root.tag
print("XML 파싱 OK, PrismXMLVersion =", root.get("PrismXMLVersion"))

tables = root.findall("Table")
refs = [r.get("ID") for r in root.find("TableSequence")]
assert refs == [t.get("ID") for t in tables], (refs, [t.get("ID") for t in tables])
print("TableSequence 와 Table ID 일치:", refs)

ok = True
for t in tables:
    title = t.findtext("Title")
    nsub = int(t.get("Replicates"))
    print(f"\n[{t.get('ID')}] {title}  (YFormat={t.get('YFormat')}, Replicates={nsub})")
    rows = [d.text for d in t.find("RowTitlesColumn/Subcolumn")]
    print("  행 제목:", rows)
    for y in t.findall("YColumn"):
        subs = y.findall("Subcolumn")
        assert len(subs) == nsub == int(y.get("Subcolumns")), (len(subs), nsub)
        vals = [[d.text for d in s] for s in subs]
        for v in vals:
            assert len(v) == len(rows), (len(v), len(rows))
        print(f"  {y.findtext('Title')}: {vals}")

# 그림 3 값이 Boltz 원본 JSON 과 같은지 대조
expected = {}
for label, d in [("PDZ2 + nNOS-PDZ (야생형)", "01_pdz2_nnos"),
                 ("PDZ2 + nNOS-PDZ R121Q (음성 대조)", "04_pdz2_nnos_R121Q"),
                 ("PDZ2 + GluN2B C-말단 9량체", "02_pdz2_glun2b")]:
    expected[label] = [round(json.load(open(f))["iptm"], 4) for f in
        sorted(glob.glob(f"../boltz/results/{d}/confidence_*_model_*.json"))]

t1 = [t for t in tables if t.get("ID") == "Table1"][0]
for y in t1.findall("YColumn"):
    label = y.findtext("Title")
    got = [float(d.text) for d in y.find("Subcolumn")]
    if got != expected[label]:
        ok = False
        print("불일치!", label, got, expected[label])
print("\n그림 3 ipTM 값이 Boltz 원본 JSON 과 일치:", ok)

# 그림 1 값 대조
t0 = [t for t in tables if t.get("ID") == "Table0"][0]
want = {"nNOS-PDZ (β-finger)": (["88", "810"], ["14", "23"]),
        "GluN2B C-말단 5량체": (["1600", "4800"], ["20", "300"])}
for y in t0.findall("YColumn"):
    subs = y.findall("Subcolumn")
    mean = [d.text for d in subs[0]]
    err = [d.text for d in subs[1]]
    exp_mean, exp_err = want[y.findtext("Title")]
    if (mean, err) != (exp_mean, exp_err):
        ok = False
        print("불일치!", y.findtext("Title"), mean, err)
print("그림 1 Ki 값이 Bach 2015 보고값과 일치:", ok)
sys.exit(0 if ok else 1)
