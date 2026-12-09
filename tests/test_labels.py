"""Offline tests for the labelling pack tools: the minimal xlsx writer/reader and score_labels.py."""
import importlib.util
import math
import zipfile
from pathlib import Path

import pandas as pd

from src.xlsx_lite import read_xlsx, write_xlsx

ROOT = Path(__file__).resolve().parents[1]


def _script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_xlsx_roundtrip_with_validation_and_freeze(tmp_path):
    p = tmp_path / "t.xlsx"
    rows = [["id", "text", "n", "label"], ["a", "x < y & “quotes” 中文", 3, ""], ["b", "", 1.5, "y"]]
    write_xlsx(p, [{"name": "labels", "rows": rows, "validations": [(3, ["y", "n", "unclear"])], "wrap": {1}}])
    assert read_xlsx(p, "labels") == [["id", "text", "n", "label"], ["a", "x < y & “quotes” 中文", "3", ""],
                                      ["b", "", "1.5", "y"]]
    xml = zipfile.ZipFile(p).read("xl/worksheets/sheet1.xml").decode()
    assert 'state="frozen"' in xml and 'sqref="D2:D3"' in xml and '"y,n,unclear"' in xml
    q = tmp_path / "h.xlsx"
    write_xlsx(q, [{"name": "labels", "rows": rows, "widths": [5, 5, 5, 5], "hidden": {2}}])
    xml = zipfile.ZipFile(q).read("xl/worksheets/sheet1.xml").decode()
    assert '<col min="3" max="3" width="5" customWidth="1" hidden="1"/>' in xml and xml.count("hidden") == 1
    assert read_xlsx(q, "labels") == read_xlsx(p, "labels")      # hiding a column keeps its data


def test_read_xlsx_shared_strings(tmp_path):
    # Excel rewrites inline strings as shared strings when it saves; the reader must handle both
    p = tmp_path / "s.xlsx"
    write_xlsx(p, [{"name": "labels", "rows": [["a", "b"], ["x", "y"]]}])
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    src = zipfile.ZipFile(p)
    q = tmp_path / "s2.xlsx"
    with zipfile.ZipFile(q, "w") as z:
        for n in src.namelist():
            data = src.read(n)
            if n == "xl/worksheets/sheet1.xml":
                data = (f'<worksheet {ns}><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="C1" t="s"><v>1</v></c>'
                        f'</row></sheetData></worksheet>').encode()
            z.writestr(n, data)
        z.writestr("xl/sharedStrings.xml", f'<sst {ns}><si><t>first</t></si><si><r><t>rich</t></r><r><t> text</t></r></si></sst>')
    assert read_xlsx(q, "labels") == [["first", "", "rich text"]]


def _pack():
    # feature f: rule T/T/F/F/T, truth y/n/y/n/(blank)  -> tp1 fp1 fn1 tn1, one unlabeled
    return pd.DataFrame({
        "feature": ["f"] * 5 + ["lead_role"] * 3,
        "priority": ["A"] * 8,
        "rule_value": ["True", "True", "False", "False", "True", "CISO", "CIO", "CISO"],
        "human_label": ["y", "n", "Y ", "n", "", "y", "n", "unclear"],
        "sample_weight": [1, 3, 1, 1, 1, 2, 1, 1],
    })


def test_score_binary_and_categorical():
    sl = _script("score_labels")
    r = sl.score(_pack()).set_index("feature")
    f = r.loc["f"]
    assert (f.tp, f.fp, f.fn, f.tn, f.n_labeled, f.n_unlabeled) == (1, 1, 1, 1, 4, 1)
    assert f.precision == 0.5 and f.recall == 0.5 and f.f1 == 0.5
    assert f.precision_w == 0.25                      # the false positive carries weight 3
    lr = r.loc["lead_role"]
    assert (lr.n_labeled, lr.n_unclear, lr.accuracy) == (2, 1, 0.5)
    assert math.isclose(lr.accuracy_w, 2 / 3)


def test_score_unlabeled_pack_and_quick(tmp_path):
    sl = _script("score_labels")
    empty = _pack().assign(human_label="")
    r = sl.score(empty)
    assert r.n_labeled.sum() == 0 and r.precision.isna().all()
    q = sl.score_quick(pd.DataFrame({"human_label": ["y", "y", "n", "unclear", ""]}))
    assert (q.tp[0], q.fp[0], q.n_unclear[0], q.n_unlabeled[0]) == (2, 1, 1, 1) and math.isclose(q.precision[0], 2 / 3)


def test_score_reads_xlsx_written_by_pack_writer(tmp_path):
    sl = _script("score_labels")
    df = _pack()
    p = tmp_path / "pack.xlsx"
    write_xlsx(p, [{"name": "labels", "rows": [list(df.columns)] + df.astype(str).values.tolist()}])
    assert sl.score(sl.load(p, "labels")).set_index("feature").loc["f", "tp"] == 1


def test_split_is_stratified_exact_and_deterministic():
    m = _script("split_labels")
    rows = []
    for s, n in [("A", 16), ("B", 16), ("C", 16), ("D", 17), ("E", 17), ("F", 17), ("G", 17), ("H", 17), ("I", 17)]:
        rows += [{"filing_id": f"{s}{i:02d}", "stratum": s, "gics_sector": ["X", "Y", "Z"][i % 3]} for i in range(n)]
    f = pd.DataFrame(rows)
    a, b = m.split(f, 50, 1), m.split(f, 50, 1)
    assert a.equals(b)
    assert (a.split == "test").sum() == 50 and len(a) == 150
    per = a[a.split == "test"].groupby("stratum").size()
    assert per.min() >= 5 and per.max() <= 6
    sec = a.merge(f, on=["filing_id", "stratum"])
    t = sec[sec.split == "test"].groupby("gics_sector").size()
    assert t.max() - t.min() <= 3  # sectors split close to 2:1
    assert not m.split(f, 50, 2).equals(a)


def test_score_filter_split(tmp_path):
    m = _script("score_labels")
    sf = tmp_path / "s.csv"
    pd.DataFrame({"filing_id": ["F1", "F2"], "split": ["dev", "test"]}).to_csv(sf, index=False)
    df = pd.DataFrame({"filing_id": ["F1", "F1", "F2"], "feature": ["a", "b", "a"]})
    assert m.filter_split(df, sf, "test").filing_id.tolist() == ["F2"]
    assert len(m.filter_split(df, sf, "dev")) == 2
