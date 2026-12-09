"""Build the manual labelling pack for the Item 1C rule coder (P0 validation). Writes only into data/labels/.

Usage: python scripts/build_label_pack.py [--n 150] [--seed 20261208]

Sample: usable v2 10-K filings (curated disclosures.csv, text_usable) stratified by size bucket x cohort with equal
allocation (150 / 9 strata), sectors allocated within each stratum in proportion to their counts, one filing per
company. Each filing gets one row per rule feature (22 binary + lead_role + reports_to) with the rule value, up to
two evidence passages (the matched sentence with the sentences before and after it) and empty human columns.
Also writes vendor_risk_quick20.xlsx: 20 other filings where vendor_risk_program is true, to check the rule's breadth.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from src import config, features as F  # noqa: E402
from src.xlsx_lite import write_xlsx  # noqa: E402

SCOPE = "russell3000"
OUT = ROOT / "data" / "labels"
LABELS = ["y", "n", "unclear"]
ROLE_VALUES = [r[0] for r in F.ROLE_PATTERNS] + ["Other/Unspecified"]
TARGET_VALUES = [t[0] for t in F.TARGETS] + ["Unspecified"]

# feature -> (priority, question). Priority A = shown on the web page; B = the rest.
QUESTIONS = {
    "has_ciso": ("A", "是否提到首席信息安全官（CISO）这一职位？"),
    "lead_role": ("A", "规则判定的网络安全牵头人类别是否正确？否则在 human_value 填正确类别"),
    "reports_to": ("A", "规则判定的安全负责人汇报对象是否正确？否则在 human_value 填正确对象"),
    "board_audit_committee": ("A", "审计委员会是否负责监督网络安全风险？"),
    "board_risk_committee": ("A", "风险委员会是否负责监督网络安全风险？"),
    "board_tech_committee": ("A", "技术/网络安全/创新类委员会是否负责监督网络安全风险？"),
    "freq_quarterly": ("A", "董事会或其委员会是否至少每季度听取网络安全汇报？"),
    "fw_nist": ("A", "是否说明参考或采用 NIST 框架？"),
    "fw_iso27001": ("A", "是否说明参考或采用 ISO 27001？"),
    "third_party_assessor": ("A", "是否聘请外部评估方、顾问或审计师评估网络安全？"),
    "pen_testing": ("A", "是否进行渗透测试？"),
    "tabletop": ("A", "是否进行桌面演练？"),
    "incident_response_plan": ("A", "是否有事件响应计划、政策或流程？"),
    "vendor_risk_program": ("A", "是否有识别或监督第三方/供应商网络安全风险的流程？"),
    "cyber_insurance": ("A", "是否说明持有网络安全保险？"),
    "cert_cissp_cism": ("A", "是否提到 CISSP 或 CISM 认证？"),
    "board_governance_committee": ("B", "提名/治理委员会是否负责监督网络安全风险？"),
    "freq_annual": ("B", "董事会或其委员会是否至少每年听取一次网络安全汇报？"),
    "fw_cis": ("B", "是否说明参考 CIS Controls？"),
    "fw_soc2": ("B", "是否提到 SOC 2？"),
    "fw_pci": ("B", "是否提到 PCI DSS？"),
    "employee_training": ("B", "是否对员工进行网络安全培训或意识教育？"),
    "no_material_effect_statement": ("B", "是否声明网络安全风险或事件未（或不太可能）产生重大影响？"),
    "prior_incident_mentioned": ("B", "是否提到公司曾经历过具体的网络安全事件？"),
}
# loose cues shown when the rule did not fire, so the labeller can check for misses quickly
HINTS = {
    "has_ciso": r"security\s+officer|information\s+security|chief\s+information",
    "board_audit_committee": r"committee", "board_risk_committee": r"committee",
    "board_tech_committee": r"committee", "board_governance_committee": r"committee",
    "freq_quarterly": r"quarter|regular|periodic|times\s+(?:a|per)\s+year",
    "freq_annual": r"annual|year", "fw_nist": r"framework|standard", "fw_iso27001": r"ISO|standard|certif",
    "fw_cis": r"CIS\b|control", "fw_soc2": r"SOC|attest", "fw_pci": r"PCI|payment\s+card",
    "third_party_assessor": r"third[\s-]part|external|independent|consultant|auditor",
    "pen_testing": r"penetration|vulnerab|test", "tabletop": r"exercise|simulat|drill",
    "cyber_insurance": r"insurance", "employee_training": r"train|awareness|educat",
    "vendor_risk_program": r"vendor|supplier|third[\s-]part|service\s+provider",
    "incident_response_plan": r"incident\s+response|response\s+plan|respond", "cert_cissp_cism": r"certif|credential",
    "no_material_effect_statement": r"material", "prior_incident_mentioned": r"incident|breach|attack",
    "lead_role": r"officer|director|head\s+of|vice\s+president|responsib|lead", "reports_to": r"report",
}
CTX = 280  # characters of context kept on each side


def _clip(s, n, left=False):
    return s if len(s) <= n else ("…" + s[-n:] if left else s[:n] + "…")


def passages(text, rx, limit=2):
    """Up to `limit` passages: previous sentence + matched sentence (span in 【】) + next sentence."""
    sents = F._sentences(text)
    out = []
    for i, s in enumerate(sents):
        m = rx.search(s)
        if not m:
            continue
        hit = s[:m.start()] + "【" + m.group(0) + "】" + s[m.end():]
        prev = _clip(sents[i - 1], CTX, left=True) if i else ""
        nxt = _clip(sents[i + 1], CTX) if i + 1 < len(sents) else ""
        out.append(" ".join(x for x in (prev, "▶ " + hit + " ◀", nxt) if x))
        if len(out) == limit:
            break
    if not out:  # pattern spans a sentence break: show a window around the match in the raw text
        flat = re.sub(r"\s+", " ", text)
        m = rx.search(flat)
        if m:
            a, b = max(0, m.start() - CTX), min(len(flat), m.end() + CTX)
            out.append("…" + flat[a:m.start()] + "【" + m.group(0) + "】" + flat[m.end():b] + "…")
    return out, sum(bool(rx.search(s)) for s in sents)


def reports_passages(text):
    out = []
    for s in F._sentences(text):
        if F.SECURITY_ROLE.search(s):
            m = F.REPORTS_TO.search(s)
            if m:
                out.append(s[:m.start()] + "【" + m.group(0) + "】" + s[m.end():])
                break
    return out


def evidence(feature, value, text):
    """Return (kind, [passages], n_matching_sentences)."""
    if feature == "lead_role":
        pat = dict(F.ROLE_PATTERNS).get(value)
        if pat:
            p, n = passages(text, re.compile(pat, re.I))
            return "rule_match", p, n
    elif feature == "reports_to" and value != "Unspecified":
        p = reports_passages(text)
        return "rule_match", p, len(p)
    elif feature in F.BINARY_RE and bool(value):
        p, n = passages(text, F.BINARY_RE[feature])
        return "rule_match", p, n
    p, n = passages(text, re.compile(HINTS[feature], re.I))
    return ("hint" if p else "none"), p, n


def sample(disc, n, seed):
    rng = np.random.default_rng(seed)
    strata = sorted(disc.groupby(["size_bucket", "cohort"]).groups)
    base, extra = divmod(n, len(strata))
    # the extra filings go to the largest strata
    sizes = disc.groupby(["size_bucket", "cohort"]).size()
    alloc = {s: base + (1 if s in set(sizes.sort_values(ascending=False).index[:extra]) else 0) for s in strata}
    picked, used, design = [], set(), []
    for s in strata:
        pool = disc[(disc.size_bucket == s[0]) & (disc.cohort == s[1])]
        k = alloc[s]
        sec = pool.gics_sector.fillna("Unknown").value_counts()
        quota = sec / sec.sum() * k
        q = np.floor(quota).astype(int)
        for name in (quota - q).sort_values(ascending=False).index[: k - q.sum()]:
            q[name] += 1
        got = []
        for name, kk in q.items():
            cand = pool[(pool.gics_sector.fillna("Unknown") == name) & ~pool.cik.isin(used)]
            take = cand.iloc[rng.permutation(len(cand))[:kk]]
            got.append(take)
            used |= set(take.cik)
        got = pd.concat(got)
        if len(got) < k:  # sector ran out of unused companies: fill from the rest of the stratum
            rest = pool[~pool.cik.isin(used)]
            fill = rest.iloc[rng.permutation(len(rest))[: k - len(got)]]
            used |= set(fill.cik)
            got = pd.concat([got, fill])
        got = got.assign(stratum=f"{s[0]} | {s[1]}", sample_weight=round(len(pool) / len(got), 3))
        picked.append(got)
        design.append({"size_bucket": s[0], "cohort": s[1], "N_usable": int(len(pool)), "n_sampled": int(len(got))})
    return pd.concat(picked).reset_index(drop=True), design


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=150)
    ap.add_argument("--seed", type=int, default=20261208)
    ap.add_argument("--quick", type=int, default=20)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    proc = config.PROCESSED / SCOPE
    disc = pd.read_csv(config.DATA / "curated" / SCOPE / "disclosures.csv", dtype={"cik": str, "accession": str},
                       low_memory=False)
    disc = disc[disc.text_usable.astype(bool)]
    feats = pd.read_csv(proc / "governance_features_v2.csv", dtype={"cik": str, "accession": str}, low_memory=False)
    item = pd.read_csv(proc / "tenk_item1c_v2.csv", dtype={"cik": str, "accession": str}, low_memory=False)
    comp = pd.read_csv(config.DATA / "curated" / SCOPE / "companies.csv", dtype={"cik": str}, low_memory=False)
    disc = disc[disc.accession.isin(feats.accession) & disc.accession.isin(item.accession)]

    s, design = sample(disc, a.n, a.seed)
    s = s[["cik", "ticker", "accession", "cohort", "report_date", "filing_date", "url", "size_bucket", "gics_sector",
           "stratum", "sample_weight"]].merge(comp[["cik", "company"]], on="cik", how="left")
    s = s.merge(item[["accession", "text_file", "words"]], on="accession", how="left")
    s = s.merge(feats.drop(columns=["cik", "ticker", "cohort", "form", "filing_date", "status", "words"]),
                on="accession", how="left")
    s = s.sort_values(["stratum", "ticker"]).reset_index(drop=True)
    s.insert(0, "filing_id", [f"F{i + 1:03d}" for i in range(len(s))])
    texts = {r.accession: (config.INTERIM / r.text_file).read_text(encoding="utf-8") for r in s.itertuples()}

    order = list(QUESTIONS)
    rows = []
    for r in s.itertuples():
        text = texts[r.accession]
        for f in order:
            v = getattr(r, f)
            kind, ps, nmatch = evidence(f, v, text)
            rows.append({"item_id": f"{r.filing_id}-{order.index(f) + 1:02d}", "filing_id": r.filing_id,
                         "ticker": r.ticker, "cohort": r.cohort, "size_bucket": r.size_bucket,
                         "gics_sector": r.gics_sector, "accession": r.accession, "priority": QUESTIONS[f][0],
                         "feature": f, "question": QUESTIONS[f][1],
                         "rule_value": v if f in ("lead_role", "reports_to") else bool(v),
                         "evidence_kind": kind, "evidence_1": ps[0] if ps else "", "evidence_2": ps[1] if len(ps) > 1 else "",
                         "n_matching_sentences": nmatch, "human_label": "", "human_value": "", "note": "",
                         "sample_weight": r.sample_weight})
    long = pd.DataFrame(rows)
    long.to_csv(OUT / "label_pack_150.csv", index=False, encoding="utf-8-sig")
    fil = s[["filing_id", "ticker", "company", "cohort", "report_date", "filing_date", "size_bucket", "gics_sector",
             "stratum", "sample_weight", "accession", "url", "words", "text_file"]].copy()
    fil["item1c_text"] = [texts[x] for x in s.accession]
    fil.to_csv(OUT / "label_pack_150_filings.csv", index=False, encoding="utf-8-sig")

    guide = [["说明 / Instructions"],
             ["1. 每行是一份 10-K 的一个规则特征。先看 filings 表里该 filing_id 的 Item 1C 全文（或打开 url），再逐行判断。"],
             ["2. 二元特征：human_label 填“原文是否真的这样说”（y / n / unclear），不是判断规则对不对；question 列给出判断标准。"],
             ["3. lead_role、reports_to：human_label 填“规则给出的类别是否正确”（y / n / unclear）；选 n 时在 human_value 填正确类别。"],
             [f"   lead_role 可选：{' / '.join(ROLE_VALUES)}"],
             [f"   reports_to 可选：{' / '.join(TARGET_VALUES)}"],
             ["4. evidence_kind=rule_match：证据是规则命中的句子，【】内为命中片段，▶◀ 之间为该句，前后各附一句。"],
             ["   evidence_kind=hint：规则没有命中，这里是宽松关键词找到的句子，用于快速检查漏判；hint 不代表应当判 y。"],
             ["   evidence_kind=none：没有任何相关关键词。"],
             ["5. priority A = 网页上展示的特征，建议先标；B 为其余特征。可只标 A，score_labels.py 会跳过未标注行。"],
             ["6. 不确定就填 unclear，并在 note 写原因；unclear 不计入 precision/recall。"],
             [f"抽样：v2 可用 10-K，按规模档×年份 {len(design)} 层等量分配，各层内按行业比例分配，每家公司最多 1 份；随机种子 {a.seed}。"],
             ["sample_weight = 该层可用总数 / 该层样本数，score_labels.py 同时输出不加权和加权结果。"]]
    lab_rows = [list(long.columns)] + long.astype(object).where(long.notna(), "").values.tolist()
    fil_rows = [list(fil.columns)] + fil.astype(object).where(fil.notna(), "").values.tolist()
    cols = list(long.columns)
    write_xlsx(OUT / "label_pack_150.xlsx", [
        {"name": "说明", "rows": guide, "widths": [160], "freeze": False},
        {"name": "labels", "rows": lab_rows,
         "widths": [10, 8, 8, 6, 14, 16, 20, 6, 22, 40, 14, 11, 70, 70, 8, 10, 18, 30, 8],
         "wrap": {cols.index(c) for c in ("question", "evidence_1", "evidence_2", "note")},
         "validations": [(cols.index("human_label"), LABELS),
                         (cols.index("human_value"), sorted(set(ROLE_VALUES + TARGET_VALUES)))]},
        {"name": "filings", "rows": fil_rows,
         "widths": [8, 8, 26, 6, 11, 11, 14, 16, 22, 8, 20, 40, 7, 30, 120],
         "wrap": {len(fil.columns) - 1}},
    ])

    # vendor_risk_program quick check: 20 other filings (one per company) where the rule fired
    pool = disc[~disc.cik.isin(s.cik)].merge(feats[["accession", "vendor_risk_program"]], on="accession",
                                              suffixes=("_cur", ""))
    pool = pool[pool.vendor_risk_program.astype(bool)].drop_duplicates("cik")
    rng = np.random.default_rng(a.seed + 1)
    q = pool.iloc[rng.permutation(len(pool))[: a.quick]].merge(item[["accession", "text_file"]], on="accession")
    rx = F.BINARY_RE["vendor_risk_program"]
    vrows = []
    for i, r in enumerate(q.itertuples(), 1):
        text = (config.INTERIM / r.text_file).read_text(encoding="utf-8")
        ps, n = passages(text, rx)
        m = rx.search(re.sub(r"\s+", " ", text))
        vrows.append({"quick_id": f"V{i:02d}", "ticker": r.ticker, "cohort": r.cohort, "gics_sector": r.gics_sector,
                      "size_bucket": r.size_bucket, "accession": r.accession, "url": r.url,
                      "matched_text": m.group(0) if m else "", "n_matching_sentences": n,
                      "evidence_1": ps[0] if ps else "", "evidence_2": ps[1] if len(ps) > 1 else "",
                      "human_label": "", "note": ""})
    vq = pd.DataFrame(vrows)
    vq.to_csv(OUT / "vendor_risk_quick20.csv", index=False, encoding="utf-8-sig")
    vc = list(vq.columns)
    write_xlsx(OUT / "vendor_risk_quick20.xlsx", [
        {"name": "说明", "freeze": False, "widths": [150], "rows": [
            ["vendor_risk_program 快速检查：以下 20 份 10-K 都被规则判为“有第三方/供应商风险管理流程”。"],
            ["human_label：原文确实描述了识别、评估或监督第三方/供应商网络安全风险的流程 → y；只是顺带提到供应商、第三方，或只是风险因素 → n；拿不准 → unclear。"],
            ["matched_text 是规则在全文中第一次命中的片段；n_matching_sentences 是命中的句子数。"],
            [f"抽样：不与 150 份标注包重复，每家公司 1 份，随机种子 {a.seed + 1}。"]]},
        {"name": "quick20", "rows": [vc] + vq.astype(object).values.tolist(),
         "widths": [7, 8, 6, 20, 14, 20, 40, 40, 8, 80, 80, 10, 30],
         "wrap": {vc.index(c) for c in ("matched_text", "evidence_1", "evidence_2", "note")},
         "validations": [(vc.index("human_label"), LABELS)]},
    ])

    meta = {"seed": a.seed, "quick_seed": a.seed + 1, "n": int(len(s)), "population_usable": int(len(disc)),
            "strata": design, "sectors": s.gics_sector.fillna("Unknown").value_counts().to_dict(),
            "items": int(len(long)), "items_priority_A": int((long.priority == "A").sum()),
            "evidence_kind": long.evidence_kind.value_counts().to_dict(),
            "rule_true_share_in_sample": {f: round(float(long[long.feature == f].rule_value.astype(str).eq("True").mean()), 3)
                                          for f in order if f not in ("lead_role", "reports_to")},
            "words_median": int(s.words.median()), "vendor_pool": int(len(pool))}
    (OUT / "sample_design.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
