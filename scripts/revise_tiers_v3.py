"""Apply user-confirmed tier revisions to feature_tiers_v3.csv and save as feature_tiers_v3_rev1.csv.

The original test-based tiers (feature_tiers_v3.csv) are never overwritten; this adds tier_final and revision.

    python scripts/revise_tiers_v3.py
"""
import sys
from pathlib import Path

import pandas as pd

LABELS = Path(__file__).resolve().parents[1] / "data" / "labels"

REVISIONS = {
    "prior_incident_mentioned": (
        "谨慎",
        "2026-12-08 用户决定：移除→谨慎保留。精确率高（定向补样 0.933），漏判多（测试 F1 0.692），"
        "所以规则比例是下限；网页写成“至少 X%”，加谨慎解读和模板化表述说明，XBRL 对照同样标注（第 5b 步执行）。",
    ),
    "third_party_assessor": (
        "移除",
        "2026-12-12 用户批准：不报告。150 份人工标注上灵敏度 0.875、特异度 0.429（scripts/depth_step1.py），"
        "人工样本约九成为正例，F1 0.944 掩盖了规则几乎对什么都判有；校正比例不稳定。看到全量数据后对定档的修改，方法页需写明。",
    ),
}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    t = pd.read_csv(LABELS / "feature_tiers_v3.csv")
    t["tier_final"] = t["tier"]
    t["revision"] = ""
    for feat, (tier, note) in REVISIONS.items():
        m = t.feature == feat
        t.loc[m, "tier_final"] = tier
        t.loc[m, "revision"] = note
    t.to_csv(LABELS / "feature_tiers_v3_rev1.csv", index=False, encoding="utf-8-sig")
    print(t.tier_final.value_counts().to_dict())


if __name__ == "__main__":
    main()
