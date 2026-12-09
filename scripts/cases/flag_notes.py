"""Notes beside disputed flags and codes on case pages (user decision 2026-12-09: "口径争议用附注的形式标注").

The flag and code values are not changed (they stay as in data/cases/flags_manual_v3.csv and the labels). Each note
only says what the filing or letter says and what the value is based on. apply(d, cid) is called from the batch-4 and
batch-5 deep patches; `python -I scripts/cases/flag_notes.py` writes the data-layer copy
data/cases/flags_notes_v1.csv (a new file; flags_manual_* are left as they are).
Same rail layout as the DNUT note (build_deep_batch3.patch_dnut): a value row with a marker, then a "<marker> Note"
row whose value carries the source key.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKS = ["*", "†", "‡"]


def B(en, zh):
    return {"en": en, "zh": zh}


YES, NO = ("Yes", "是"), ("No", "否")
# kind "row": add a row (label, Yes/No + marker); kind "mark": add the marker to an existing row's value.
NOTES = {
    "WST": [
        ("row", B("Ransomware", "勒索软件"), NO, "k8_1",
         "The flag is off. The 8-K does not use the word “ransomware”; it says data was exfiltrated and “certain systems were encrypted”.",
         "该标记为否。8-K 没有使用“勒索软件”一词；它称数据被窃取，并且“certain systems were encrypted”（部分系统被加密）。"),
        ("row", B("Outside experts", "外部专家"), NO, "k8_1",
         "The flag is off. The 8-K says the company responded by “engaging external cyber-forensic experts”.",
         "该标记为否。8-K 称公司在应对中“engaging external cyber-forensic experts”（聘请外部网络取证专家）。"),
    ],
    "STLN": [
        ("row", B("Third party", "涉及第三方"), NO, "k8_1",
         "The flag is off. The 8-K describes an incident “affecting a software service provider (“Vendor”) utilized by the Company”.",
         "该标记为否。8-K 称事件“affecting a software service provider (“Vendor”) utilized by the Company”（影响了公司使用的一家软件服务供应商）。"),
        ("row", B("Data taken", "数据被窃取"), YES, "k8_1",
         "The flag is on. The 8-K reports “unauthorized access by a third party to certain information systems of the Company”; exfiltrated data is mentioned only among the risks in its forward-looking statements.",
         "该标记为是。8-K 报告的是“unauthorized access by a third party to certain information systems of the Company”（第三方未经授权访问公司部分信息系统）；“被窃取的数据”只出现在前瞻性陈述的风险列举中。"),
    ],
    "NUTX": [
        ("row", B("Outside experts", "外部专家"), NO, "k8_1",
         "The flag is off. The 8-K says the company “engaged an independent third-party cybersecurity response team and forensic experts”.",
         "该标记为否。8-K 称公司“engaged an independent third-party cybersecurity response team and forensic experts”（聘请了独立的第三方网络安全响应团队和取证专家）。"),
    ],
    "OSUR": [
        ("mark", B("Materiality (hand-coded)", "重大性（人工编码）"), None, "c_reply1",
         "Coded from the 8-K, which says the incident “has not had a material impact” on operations, financial systems or financial condition. In its reply to the SEC staff of 10 June 2024 the company wrote that it “determined that the Incident was material based on qualitative considerations”.",
         "依据 8-K 编码：8-K 称事件“has not had a material impact”（未产生重大影响）于运营、财务系统或财务状况。公司 2024年6月10日 回复 SEC 工作人员时写道，公司“determined that the Incident was material based on qualitative considerations”（基于定性因素认定事件重大）。"),
    ],
    "ST": [
        ("row", B("Data taken", "数据被窃取"), NO, "q250508",
         "The flag is off; the 8-K does not say data was taken. The 10-Q for the first quarter of 2025, filed on 8 May 2025, says “Our ongoing investigation has identified evidence that files were taken from our environment.”",
         "该标记为否；8-K 没有说数据被窃取。2025年5月8日 提交的 2025 年一季度 10-Q 称：“Our ongoing investigation has identified evidence that files were taken from our environment.”（调查发现了文件被取走的证据。）"),
    ],
    "EGHT": [
        ("row", B("Operations disrupted", "运营中断"), YES, "k8_1",
         "The flag is on. The 8-K says that, other than response and remediation, the incident has not had an impact on the business or operations, and that information systems “remain operational and undisrupted”.",
         "该标记为是。8-K 称，除应对和修复工作外，事件没有影响业务或运营，信息系统“remain operational and undisrupted”（保持运行，未受干扰）。"),
        ("row", B("Third party", "涉及第三方"), NO, "k8_1",
         "The flag is off. The 8-K says the actor exploited the Klue “third-party application programming integration” connected to the company’s Salesforce system.",
         "该标记为否。8-K 称攻击者利用了连接公司 Salesforce 系统的 Klue“third-party application programming integration”（第三方应用程序集成）。"),
    ],
    "IRTC": [
        ("mark", B("Automatic code", "自动编码"), None, "k8_1",
         "The automatic code reads “not yet determined”. The 8-K says “On June 10, 2026, the Company determined that the incident is material”; the hand-coded value is “material”.",
         "自动编码为“尚未确定”。8-K 称“On June 10, 2026, the Company determined that the incident is material”（公司于 2026年6月10日 认定事件重大）；人工编码为“重大”。"),
        ("row", B("Third party", "涉及第三方"), NO, "k8_1",
         "The flag is off. The 8-K says the data was maintained on “certain third-party-hosted business applications” and was obtained through social engineering.",
         "该标记为否。8-K 称数据存放在“certain third-party-hosted business applications”（部分第三方托管的业务应用）中，是通过社会工程获取的。"),
    ],
    "AHCO": [
        ("mark", B("Automatic code", "自动编码"), None, "k8_1",
         "The automatic code reads “not material”. The 8-K says “the Company determined that the incident is material”; the hand-coded value is “material”.",
         "自动编码为“不重大”。8-K 称“the Company determined that the incident is material”（公司认定事件重大）；人工编码为“重大”。"),
        ("row", B("Third party", "涉及第三方"), NO, "k8_1",
         "The flag is off. The 8-K says the attack “compromised a user session associated with a third-party contractor”; the 10-Q for the second quarter of 2026 says “a single Company user session”.",
         "该标记为否。8-K 称攻击“compromised a user session associated with a third-party contractor”（危及与一家第三方承包商有关的用户会话）；2026 年二季度 10-Q 则称“a single Company user session”（公司的单个用户会话）。"),
    ],
    "AMGN": [
        ("mark", B("Automatic code", "自动编码"), None, "k8_1",
         "The automatic code reads “not yet determined”. The 8-K says “On July 29, 2026, … the Company determined that this incident is material”; the hand-coded value is “material”.",
         "自动编码为“尚未确定”。8-K 称“On July 29, 2026, … the Company determined that this incident is material”（公司于 2026年7月29日 认定事件重大）；人工编码为“重大”。"),
        ("row", B("Third party", "涉及第三方"), NO, "k8_1",
         "The flag is off. The 8-K says the data were stored “in cloud environments hosted by third-party cloud service providers”.",
         "该标记为否。8-K 称数据存放在“cloud environments hosted by third-party cloud service providers”（第三方云服务商托管的云环境）中。"),
    ],
    "ASTH": [
        ("mark", B("Automatic code", "自动编码"), None, "k8_1",
         "The automatic code reads “not yet determined”. The 8-K says “the Company has determined that the incident is material as of September 22, 2026”; the hand-coded value is “material”.",
         "自动编码为“尚未确定”。8-K 称“the Company has determined that the incident is material as of September 22, 2026”（公司已于 2026年9月22日 认定事件重大）；人工编码为“重大”。"),
    ],
    "NPK": [
        ("row", B("Ransomware", "勒索软件"), NO, "k8_1",
         "The flag is off; no National Presto filing uses the word “ransomware”. A ransomware group’s claim was reported in the security trade press only.",
         "该标记为否；National Presto 的申报中没有出现“勒索软件”一词。勒索软件组织的认领只见于安全行业媒体的报道。"),
    ],
}


def apply(d, cid):
    rows = None
    for g in d["rail"]:
        if g["h"]["en"] == "Incident":
            rows = g["rows"]
    if rows is None or cid not in NOTES:
        return
    for i, (kind, label, yn, src, en, zh) in enumerate(NOTES[cid]):
        m = MARKS[i]
        if kind == "row":
            r = [label, B(yn[0] + m, yn[1] + m)]
            if r not in rows:
                rows.append(r)
        else:
            for r in rows:
                if isinstance(r[0], dict) and r[0]["en"] == label["en"] and isinstance(r[1], dict) and not r[1]["en"].endswith(m):
                    r[1] = B(r[1]["en"] + m, r[1]["zh"] + m)
        note = [B(f"{m} Note", f"{m} 注"), [B(en, zh), src]]
        if note not in rows:
            rows.append(note)


def write_csv():
    out = ROOT / "data" / "cases" / "flags_notes_v1.csv"
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case", "marker", "field", "value_kept", "source_key", "note_en", "note_zh", "decided"])
        for cid, items in NOTES.items():
            for i, (kind, label, yn, src, en, zh) in enumerate(items):
                w.writerow([cid, MARKS[i], label["en"], yn[0] if yn else "(existing code)", src, en, zh, "2026-12-09 user: annotate, do not change values"])
    print("wrote", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    write_csv()
