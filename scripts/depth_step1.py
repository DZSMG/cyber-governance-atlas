#!/usr/bin/env python
"""Step 1 of the analysis-depth plan (2026-12-12). Read-only on inputs; writes new *_v3 CSVs only.

A1 uncertainty        -> data/output/russell3000/uncertainty_v3.csv
A2 adjusted gaps      -> data/output/russell3000/adjusted_gaps_v3.csv
A3 change vs noise    -> data/output/russell3000/change_vs_noise_v3.csv
A4 mechanical checks  -> data/output/russell3000/mechanical_checks_v3.csv, peer_hubs_v3.csv

Descriptive only: no causal reading, no forecasts. Rules are the frozen v3 rules; no label, split or rule is touched.
numpy + pandas only. Run from the repository root:  python scripts/depth_step1.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from score_labels import CATEGORICAL, _default, _label, load  # noqa: E402

CUR = ROOT / "data" / "curated" / "russell3000_v3"
PROC = ROOT / "data" / "processed" / "russell3000"
LAB = ROOT / "data" / "labels"
OUT = ROOT / "data" / "output" / "russell3000"
SEED = 20261212
B_UNC, B_GAP, B_CHG = 2000, 1000, 1000

LABELLED = ["has_ciso", "board_audit_committee", "board_risk_committee", "board_tech_committee",
            "board_governance_committee", "freq_quarterly", "freq_annual", "fw_nist", "fw_iso27001", "fw_cis",
            "fw_soc2", "fw_pci", "third_party_assessor", "pen_testing", "tabletop", "cyber_insurance",
            "employee_training", "vendor_risk_program", "incident_response_plan", "cert_cissp_cism",
            "prior_incident_mentioned", "no_material_effect_statement"]
HEADLINE = ["has_ciso", "board_audit_committee", "board_risk_committee", "freq_quarterly", "fw_nist", "pen_testing",
            "tabletop", "cyber_insurance", "third_party_assessor", "vendor_risk_program", "employee_training",
            "incident_response_plan", "cert_cissp_cism", "prior_incident_mentioned"]
DERIVED = ["reports_to_disclosed", "lead_role_disclosed", "discloses_leader_experience", "any_board_committee"]
SIZE = ["Small (1001+)", "Mid (201-1000)", "Large (top 200)"]


def truthy(s):
    return s.astype(str).str.lower().isin(["true", "1"]).to_numpy().astype(float)


def pct_ci(a, axis=0):
    return np.nanpercentile(a, [2.5, 97.5], axis=axis)


def tiers():
    t = pd.read_csv(LAB / "feature_tiers_v3_rev1.csv", encoding="utf-8-sig")
    return dict(zip(t.feature, t.tier_final))


# ------------------------------------------------------------------ inputs
disc = pd.read_csv(CUR / "disclosures.csv", low_memory=False, dtype={"cik": str})
for c in ("is_latest", "text_usable", "in_balanced_panel", "cyber_regulated"):
    disc[c] = disc[c].astype(str).str.lower().eq("true")
latest = disc[disc.is_latest & disc.text_usable].reset_index(drop=True)
TIER = tiers()
rng = np.random.default_rng(SEED)


def label_arrays():
    """Per labelled filing: truth (1/0/nan), frozen-v3 rule value, weight, stratum, for the 22 binary features."""
    lab = load(_default("label_pack_150"), "labels")
    lab = lab[~lab.feature.isin(CATEGORICAL)].copy()
    lab["lab"] = _label(lab.human_label)
    fil = pd.read_csv(LAB / "label_pack_150_filings.csv", encoding="utf-8-sig",
                      usecols=["filing_id", "accession", "stratum", "sample_weight"])
    v3 = pd.read_csv(PROC / "governance_features_v3.csv", dtype=str).drop_duplicates("accession").set_index("accession")
    T = np.full((len(fil), len(LABELLED)), np.nan)
    R = np.zeros_like(T)
    fidx = {f: i for i, f in enumerate(fil.filing_id)}
    for j, feat in enumerate(LABELLED):
        g = lab[(lab.feature == feat) & lab.lab.isin(["y", "n"])]
        for r in g.itertuples():
            T[fidx[r.filing_id], j] = 1.0 if r.lab == "y" else 0.0
        R[:, j] = truthy(v3.reindex(fil.accession)[feat].fillna("False"))
    return T, R, fil.sample_weight.astype(float).to_numpy(), fil.stratum.to_numpy()


T, R, W, STR = label_arrays()
strata_idx = [np.where(STR == s)[0] for s in np.unique(STR)]


def se_sp(idx):
    """Weighted sensitivity and specificity per feature for filing indices idx (shape (n,))."""
    t, r, w = T[idx], R[idx], W[idx][:, None]
    ok = ~np.isnan(t)
    pos, neg = ok & (t == 1), ok & (t == 0)
    se = (w * (pos & (r == 1))).sum(0) / np.maximum((w * pos).sum(0), 1e-9)
    sp = (w * (neg & (r == 0))).sum(0) / np.maximum((w * neg).sum(0), 1e-9)
    return se, sp


def boot_label_draws(n):
    return [np.concatenate([rng.choice(ix, len(ix), replace=True) for ix in strata_idx]) for _ in range(n)]


SE0, SP0 = se_sp(np.arange(len(W)))
LAB_DRAWS_UNC = boot_label_draws(B_UNC)
SESP_BOOT = np.array([se_sp(d) for d in LAB_DRAWS_UNC])  # (B, 2, k)


def rogan_gladen(q, se, sp, min_j=0.5):
    j = se + sp - 1
    p = np.where(j > min_j, (q + sp - 1) / np.where(j > 0, j, np.nan), np.nan)
    return np.clip(p, 0, 1)


# ------------------------------------------------------------------ A1 uncertainty
def a1():
    rows = []
    groups = [("All latest-year filings", np.ones(len(latest), bool))] + \
             [(s, (latest.size_bucket == s).to_numpy()) for s in SIZE]
    for gname, mask in groups:
        sub = latest[mask]
        n = len(sub)
        draws = rng.integers(0, n, size=(B_UNC, n))
        for feat in HEADLINE + DERIVED:
            x = truthy(sub[feat])
            q0 = x.mean()
            qb = x[draws].mean(1)
            lo, hi = pct_ci(qb)
            row = {"group": gname, "feature": feat, "tier": TIER.get(feat, "derived (no label)"), "n": n,
                   "raw_pct": round(q0 * 100, 1), "raw_lo": round(lo * 100, 1), "raw_hi": round(hi * 100, 1),
                   "sens": "", "spec": "", "corrected_pct": "", "corr_lo": "", "corr_hi": ""}
            if feat in LABELLED:
                j = LABELLED.index(feat)
                p0 = rogan_gladen(q0, SE0[j], SP0[j])
                pb = rogan_gladen(qb, SESP_BOOT[:, 0, j], SESP_BOOT[:, 1, j])
                if not np.isnan(p0) and np.isfinite(pb).sum() > B_UNC * 0.9:
                    clo, chi = pct_ci(pb)
                    row.update({"sens": round(SE0[j], 3), "spec": round(SP0[j], 3),
                                "corrected_pct": round(p0 * 100, 1), "corr_lo": round(clo * 100, 1),
                                "corr_hi": round(chi * 100, 1)})
                else:
                    row.update({"sens": round(SE0[j], 3), "spec": round(SP0[j], 3),
                                "corrected_pct": "unstable (sens+spec-1 <= 0.5)"})
            rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "uncertainty_v3.csv", index=False, encoding="utf-8-sig")
    return df


# ------------------------------------------------------------------ A2 adjusted gaps
def design(df, size=True, sector=True, regulated=False):
    cols = [np.ones(len(df))]
    names = ["const"]
    if size:
        for s in ("Mid (201-1000)", "Large (top 200)"):
            cols.append((df.size_bucket == s).to_numpy().astype(float)); names.append(s)
    if regulated:
        cols.append(df.cyber_regulated.to_numpy().astype(float)); names.append("regulated")
    if sector:
        for s in sorted(df.gics_sector.dropna().unique())[1:]:
            cols.append((df.gics_sector == s).to_numpy().astype(float)); names.append("sec_" + s)
    return np.column_stack(cols), names


def ols(X, Y):
    return np.linalg.lstsq(X, Y, rcond=None)[0]


def a2():
    feats = HEADLINE + DERIVED
    Y = np.column_stack([truthy(latest[f]) for f in feats]) * 100
    n = len(latest)
    models = {
        "size_only (raw)": ("size", dict(size=True, sector=False)),
        "size + sector FE": ("size", dict(size=True, sector=True)),
        "regulated only (raw)": ("regulated", dict(size=False, sector=False, regulated=True)),
        "regulated + size": ("regulated", dict(size=True, sector=False, regulated=True)),
        "regulated + size + sector FE": ("regulated", dict(size=True, sector=True, regulated=True)),
    }
    out = []
    for mname, (kind, kw) in models.items():
        X, names = design(latest, **kw)
        b0 = ols(X, Y)
        draws = rng.integers(0, n, size=(B_GAP, n))
        bs = np.array([ols(X[d], Y[d]) for d in draws])  # (B, p, k)
        targets = ["Mid (201-1000)", "Large (top 200)"] if kind == "size" else ["regulated"]
        for t in targets:
            ti = names.index(t)
            lo, hi = pct_ci(bs[:, ti, :])
            for k, f in enumerate(feats):
                out.append({"feature": f, "tier": TIER.get(f, "derived (no label)"), "contrast": t + " vs " + (
                    "Small (1001+)" if kind == "size" else "not regulated"), "model": mname,
                    "diff_pp": round(b0[ti, k], 1), "lo": round(lo[k], 1), "hi": round(hi[k], 1),
                    "excludes_zero": bool(lo[k] > 0 or hi[k] < 0), "n": n})
    df = pd.DataFrame(out)
    df.to_csv(OUT / "adjusted_gaps_v3.csv", index=False, encoding="utf-8-sig")
    return df


# ------------------------------------------------------------------ A3 change vs noise
def a3(unc):
    feats = [f for f in HEADLINE]
    pnl = disc[disc.in_balanced_panel & disc.text_usable]
    have = pnl.groupby("cik").cohort.nunique()
    ciks = have[have == 3].index
    pnl = pnl[pnl.cik.isin(ciks)].sort_values(["cik", "cohort"])
    wide = {c: pnl[pnl.cohort == c].set_index("cik").loc[ciks] for c in ("Y1", "Y2", "Y3")}
    N = len(ciks)
    X = {c: np.column_stack([truthy(wide[c][f]) for f in feats]) for c in wide}
    draws = rng.integers(0, N, size=(B_CHG, N))
    rows = []
    corr = unc[(unc.group == "All latest-year filings")].set_index("feature").corrected_pct
    for k, f in enumerate(feats):
        a, b = X["Y1"][:, k], X["Y3"][:, k]
        net = (b.mean() - a.mean()) * 100
        nb = np.array([(b[d].mean() - a[d].mean()) * 100 for d in draws])
        lo, hi = pct_ci(nb)
        added, dropped = int(((a == 0) & (b == 1)).sum()), int(((a == 1) & (b == 0)).sum())
        j = LABELLED.index(f)
        try:
            pi = float(corr[f]) / 100
        except (ValueError, TypeError):
            pi = a.mean()
        c = pi * SE0[j] * (1 - SE0[j]) + (1 - pi) * (1 - SP0[j]) * SP0[j]  # P(obs 1->0) under independent errors, no true change
        sd_null = np.sqrt(2 * c * N) / N * 100
        # consecutive pairs: flips when the text is almost identical vs not
        flips_id = n_id = flips_ot = n_ot = 0
        for p, q in (("Y1", "Y2"), ("Y2", "Y3")):
            sim = wide[q].yoy_similarity.to_numpy().astype(float)
            fl = (X[p][:, k] != X[q][:, k])
            ident = sim >= 0.99
            ok = ~np.isnan(sim)
            n_id += int((ident & ok).sum()); flips_id += int((fl & ident & ok).sum())
            n_ot += int((~ident & ok).sum()); flips_ot += int((fl & ~ident & ok).sum())
        rows.append({"feature": f, "tier": TIER.get(f), "n_companies": N, "pct_Y1": round(a.mean() * 100, 1),
                     "pct_Y3": round(b.mean() * 100, 1), "net_pp": round(net, 1), "net_lo": round(lo, 1),
                     "net_hi": round(hi, 1), "ci_excludes_zero": bool(lo > 0 or hi < 0), "added": added,
                     "dropped": dropped, "gross_flips": added + dropped,
                     "noise_sd_pp_indep_error_upper_bound": round(sd_null, 2),
                     "net_beyond_1.96sd_noise": bool(abs(net) > 1.96 * sd_null),
                     "pair_flip_rate_near_identical_text(sim>=0.99)": round(flips_id / max(n_id, 1) * 100, 2),
                     "n_pairs_near_identical": n_id,
                     "pair_flip_rate_other_text": round(flips_ot / max(n_ot, 1) * 100, 2), "n_pairs_other": n_ot})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "change_vs_noise_v3.csv", index=False, encoding="utf-8-sig")
    return df, wide, ciks


# ------------------------------------------------------------------ A4 mechanical checks
def spearman(a, b):
    return pd.Series(a).rank().corr(pd.Series(b).rank())


def a4(wide):
    rows = []
    # (a) self-copy vs template
    L = latest
    y = L.yoy_similarity.dropna()
    rows += [("boilerplate", "share yoy_similarity > 0.95 (latest, with prior year)", round((y > 0.95).mean() * 100, 1), f"n={len(y)}"),
             ("boilerplate", "share yoy_similarity > 0.99", round((y > 0.99).mean() * 100, 1), ""),
             ("boilerplate", "share max_peer_similarity > 0.80 (nearest other company)", round((L.max_peer_similarity > 0.8).mean() * 100, 1), f"n={L.max_peer_similarity.notna().sum()}"),
             ("boilerplate", "share max_peer_similarity > 0.90", round((L.max_peer_similarity > 0.9).mean() * 100, 1), "")]
    both = L.dropna(subset=["yoy_similarity", "max_peer_similarity"])
    rows.append(("boilerplate", "share of yoy>0.95 filings whose nearest peer is also >0.80", round((both[both.yoy_similarity > 0.95].max_peer_similarity > 0.8).mean() * 100, 1), "overlap of self-copy and template"))
    # hubs
    hub = L.groupby("max_peer_ticker").size().sort_values(ascending=False).head(15).rename("n_companies_pointing_here").reset_index()
    meta = L.set_index("ticker")
    hr = []
    for t, cnt in zip(hub.max_peer_ticker, hub.n_companies_pointing_here):
        row = {"hub_ticker": t, "n_companies_pointing_here": int(cnt)}
        if t in meta.index:
            m = meta.loc[t]
            row.update({"hub_words": m.words, "hub_sector": m.gics_sector, "hub_specificity_per_1k": m.specificity_per_1k,
                        "hub_disclosure_type": m.disclosure_type})
        pts = L[L.max_peer_ticker == t]
        row["mean_sim_of_pointers"] = round(pts.max_peer_similarity.mean(), 3)
        row["share_pointers_same_sector"] = round((pts.gics_sector == row.get("hub_sector")).mean() * 100, 1)
        hr.append(row)
    pd.DataFrame(hr).to_csv(OUT / "peer_hubs_v3.csv", index=False, encoding="utf-8-sig")
    rows.append(("boilerplate", "population median words of latest usable filings", float(L.words.median()),
                 "compare with hub_words in peer_hubs_v3.csv"))
    # (b) length confound
    conc = [f for f in HEADLINE if TIER.get(f) == "结论"]
    nfeat = np.column_stack([truthy(L[f]) for f in conc]).sum(1)
    rows.append(("length", "Spearman(words, number of conclusion-tier practices named), latest", round(spearman(L.words, nfeat), 3), f"{len(conc)} features"))
    a_, b_ = wide["Y1"], wide["Y3"]
    na = np.column_stack([truthy(a_[f]) for f in conc]).sum(1)
    nb = np.column_stack([truthy(b_[f]) for f in conc]).sum(1)
    dw = (b_.words.to_numpy().astype(float) - a_.words.to_numpy().astype(float))
    rel = dw / a_.words.to_numpy().astype(float)
    rows.append(("length", "corr(delta words, delta practices) Y1->Y3, balanced panel", round(float(np.corrcoef(dw, nb - na)[0, 1]), 3), f"n={len(dw)}"))
    stable = np.abs(rel) < 0.05
    rows.append(("length", "mean delta practices when |delta words| < 5%", round(float((nb - na)[stable].mean()), 3), f"n={int(stable.sum())}"))
    rows.append(("length", "mean delta practices when words grew > 20%", round(float((nb - na)[rel > 0.2].mean()), 3), f"n={int((rel > 0.2).sum())}"))
    rows.append(("length", "mean delta practices when words shrank > 20%", round(float((nb - na)[rel < -0.2].mean()), 3), f"n={int((rel < -0.2).sum())}"))
    # (c) maturity robustness
    S0 = L.maturity_score.astype(float)
    S1 = pd.Series(np.column_stack([truthy(L[f]) for f in conc]).mean(1) * 100, index=L.index)
    S2 = (L.score_organization.astype(float) + L.score_process.astype(float)) / 2
    Z = np.column_stack([truthy(L[f]) for f in conc]); Z = (Z - Z.mean(0)) / np.where(Z.std(0) > 0, Z.std(0), 1)
    u, s, vt = np.linalg.svd(Z, full_matrices=False)
    S3 = pd.Series(Z @ vt[0], index=L.index)
    if spearman(S3, S0) < 0:
        S3 = -S3
    terc = lambda s: pd.qcut(s.rank(method="first"), 3, labels=False)
    alts = {"S1 checklist of conclusion-tier practices": S1, "S2 organisation+process only (no transparency)": S2, "S3 first principal component": S3}
    for nm, s_ in alts.items():
        gap0 = S0.groupby(L.size_bucket).mean()
        rp = s_.rank(pct=True)
        gap = rp.groupby(L.size_bucket).mean()
        rows.append(("maturity", f"Spearman({nm}, maturity_score)", round(spearman(s_, S0), 3), ""))
        rows.append(("maturity", f"{nm}: same size-tercile as maturity_score", round(float((terc(s_) == terc(S0)).mean() * 100), 1), "% of companies in the same score tercile"))
        rows.append(("maturity", f"{nm}: mean percentile rank Large minus Small", round(float(gap["Large (top 200)"] - gap["Small (1001+)"]), 3), "0 = no size gap"))
    rp0 = S0.rank(pct=True).groupby(L.size_bucket).mean()
    rows.append(("maturity", "maturity_score: mean percentile rank Large minus Small", round(float(rp0["Large (top 200)"] - rp0["Small (1001+)"]), 3), "baseline for the lines above"))
    df = pd.DataFrame(rows, columns=["check", "metric", "value", "note"])
    df.to_csv(OUT / "mechanical_checks_v3.csv", index=False, encoding="utf-8-sig")
    return df


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"latest usable: {len(latest)} companies; labelled filings: {len(W)}")
    unc = a1(); print("A1 done", len(unc))
    gap = a2(); print("A2 done", len(gap))
    chg, wide, ciks = a3(unc); print("A3 done", len(chg), "panel companies", len(ciks))
    mech = a4(wide); print("A4 done", len(mech))
