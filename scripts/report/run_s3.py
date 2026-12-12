"""Recreate the isolated S3 analysis from the sealed S2 workspaces. No network or live writes."""
import hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path
from collections import Counter

D = Path(__file__).resolve().parent
P = D.parents[1]
ROOT = P.parent
S2 = ROOT / 'interim_v24/s2_r01'
ST = Path("data/output/russell3000")
CUR = Path("data/curated/russell3000_v3")
MODES = ('main','strict')
GROUP = dict(main='All latest usable per CIK', strict='All latest records if usable')
ASOF = '2026-12-12'
YEARS = ('Y1','Y2','Y3')  # three consecutive cohorts. Supply a new validated input before advancing.
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def require(cond, reason):
    if not cond:
        raise ValueError(reason)

def edit(folder, path, edits):
    f = folder/path
    s = f.read_text(encoding='utf-8-sig')
    for before, after in edits:
        require(before in s, path+' changed: '+before)
        s = s.replace(before,after)
    compile(s,str(f),'exec')
    f.write_text(s,encoding='utf-8')

def run(folder, script, args=()):
    p = subprocess.run([sys.executable,'-B','-X','utf8',script,*args],cwd=folder,
                       capture_output=True,encoding='utf-8',env={**os.environ,'OPENBLAS_NUM_THREADS':'1',
                       'OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONHASHSEED':'0'})
    require(p.returncode==0, script+'\n'+p.stderr[-1700:])
    print(folder.name,script,'OK',flush=True)

def prepare(out,mode):
    dest=out/mode
    shutil.copytree(S2/mode,dest,ignore=shutil.ignore_patterns('web','__pycache__'))
    require(not any((dest/ST).iterdir()),'stale output')
    group=GROUP[mode]
    label=[('All latest-year filings',group)]
    # Window positions are explicit so Y4 cannot silently be included with the current inputs.
    edit(dest,'scripts/depth_step1.py',label+[
        ('SEED = 20261212',f'YEARS = {YEARS!r}\nSEED = 20261212'),
        ('latest = cross_section(disc)', '''if set(disc.cohort)!=set(YEARS):
    raise ValueError("review the window, holdings and tags before remeasurement")
if not np.array_equal(truthy(disc.loc[disc.text_usable,"freq_quarterly"]),
                      disc.loc[disc.text_usable,"board_reporting_freq"].eq("quarterly_or_more").astype(float)):
    raise ValueError("quarterly disagreement")
disc["ciso_lead"] = disc.lead_role.eq("CISO")
disc["any_known_superior"] = disc.reports_to_disclosed | disc.review.eq("joint_no_single_superior")
disc["f_annual"] = disc.board_reporting_freq.eq("annual")
disc["f_periodic"] = disc.board_reporting_freq.eq("periodic_unspecified")
disc["f_none"] = disc.board_reporting_freq.eq("not_mentioned")
DERIVED.extend(["board_tech_committee","fw_iso27001","ciso_lead","any_known_superior","f_annual","f_periodic","f_none"])
latest = cross_section(disc)'''),
        ('"raw_pct": round(q0', '"k": int(x.sum()), "raw_pct": round(q0'),
        ('if not np.isnan(p0)', 'row["valid_boot"] = int(np.isfinite(pb).sum())\n                if not np.isnan(p0)'),
        ('row.update({"sens": round(SE0[j], 3), "spec": round(SP0[j], 3),\n                                "corrected_pct": "unstable (sens+spec-1 <= 0.5)"})',
         'row.update({"sens": round(SE0[j], 3), "spec": round(SP0[j], 3), "correction_note": "J <= .5 or valid draws <= 90%"})'),
        ('b0 = ols(X, Y)','if np.linalg.matrix_rank(X) != len(names): raise ValueError(mname)\n        b0 = ols(X, Y)'),
        ('"excludes_zero": bool(lo[k]', '"variables": "|".join(names), "excludes_zero": bool(lo[k]'),
        ('pnl = disc[disc.in_balanced_panel & disc.text_usable]','pnl = disc[disc.cohort.isin(YEARS) & disc.text_usable]'),
        ('have == 3','have == len(YEARS)'),('for c in ("Y1", "Y2", "Y3")','for c in YEARS'),
        ('draws = rng.integers(0, N, size=(B_CHG, N))','draws = np.random.default_rng(SEED+1).integers(0, N, size=(B_CHG, N))'),
        ('X["Y1"]','X[YEARS[0]]'),('X["Y3"]','X[YEARS[-1]]'),
        ('wide["Y1"]','wide[YEARS[0]]'),('wide["Y3"]','wide[YEARS[-1]]'),
        ('(("Y1", "Y2"), ("Y2", "Y3"))','zip(YEARS, YEARS[1:])'),
        ('pi = float(corr[f]) / 100','pi = float(corr[f]) / 100\n            if not np.isfinite(pi): pi = a.mean()'),
        ('"pct_Y1": round','"start": YEARS[0], "end": YEARS[-1], "k_start": int(a.sum()), "k_end": int(b.sum()), "pct_start": round'),
        ('"pct_Y3": round','"pct_end": round'),
        ('"corr(delta words, delta practices) Y1->Y3, balanced panel"', 'f"corr(delta words, delta practices) {YEARS[0]}->{YEARS[-1]}, balanced panel"'),
        ('population median words of latest usable filings','median words of selected filings'),
        ('"share yoy_similarity > 0.99", round((y > 0.99)', '"share yoy_similarity >= 0.99", round((y >= 0.99)'),
    ])
    edit(dest,'scripts/depth_step2.py',[
        ('companies with >=1 Item 1.05 incident, latest usable sample','companies with an Item 1.05 record, selected sample'),
        ('{len(ev)} incidents','{len(ev)} records'),
        ('first Item 1.05 filing of each of the 35 incidents','first Item 1.05 within each record, incl. one linked amendment'),
        ('incidents with an amendment','records flagged as including an amendment'),
        ('    d["post"] =', '    d = d[d.filing_date != d.first_inc].copy()\n    d["post"] ='),
        ('    comp = d.groupby', '''        # Company-cluster percentile intervals for filing proportions with repeated issuers.
        z = g.groupby("cik").pim.agg(["sum","size"]).to_numpy()
        boot = z[np.random.default_rng(20261214 + int(g.post.iloc[0])).integers(len(z),size=(2000,len(z)))].sum(1)
        l,h = np.percentile(100*boot[:,0]/boot[:,1],[2.5,97.5])
        rows[-1].update(lo=round(l,1),hi=round(h,1),note=f"{len(z)} issuers, cluster bootstrap")
    comp = d.groupby'''),
        ('    for f in feats:', '    arrays = {}\n    for f in feats:'),
        ('diffs.append((s, len(a)', 'arrays[s] = a,b\n                diffs.append((s, len(a)'),
        ('                g = latest[latest.size_bucket == s]\n                a, b = g[g.is_event_co][f + "_x"].to_numpy(), g[~g.is_event_co][f + "_x"].to_numpy()', '                a,b = arrays[s]'),
        ('int((~latest.is_event_co).sum())','sum(len(arrays[s][1]) for s, *_ in diffs)'),
    ])
    edit(dest,'scripts/depth_step3_baseline.py',label+[
        ('datetime.date.today().isoformat()',repr(ASOF)),
        ('gap counts as closed if the 95% interval of the next-year adjusted gap includes 0',
         'An interval including zero leaves the sign uncertain. Do not infer equality without an equivalence margin and test.'),
        ('"latest usable"',repr(group)),
        ('lo, hi = wilson(kk, n)','''feat = "freq_quarterly" if k=="quarterly_or_more" else "f_periodic"
            same=unc[(unc.feature==feat)&(unc.group==lab)].iloc[0]
            assert (same.k,same.n)==(kk,n)
            lo,hi = same.raw_lo,same.raw_hi'''),
        ('0.429, "", "", "uncertainty_v3.csv"', 'float(unc.loc[unc.feature.eq("third_party_assessor"),"spec"].iloc[0]), "", "", "uncertainty_v3.csv"'),
        ('"35 incidents (1.05 only)"','f"{int(r.n)} Item 1.05 records"'),
        ('report counts with exact intervals','report counts with descriptive Wilson intervals'),
        ('"event companies", r.pct','"event company filings", r.pct'),
        ('    pd.DataFrame(rows).to_csv', '''    for i,row in enumerate(rows):
        rid = row["rec_id"]
        met = row["metric"]
        g = row["group"]
        k,n,ci = "",len(latest),"none"
        if rid=="R2":
            key = "f_periodic" if "periodic_unspecified" in met else "freq_quarterly"
            rec = unc[(unc.group==g)&(unc.feature==key)].iloc[0]
            k,n,ci = int(rec.k),int(rec.n),"company bootstrap"
        elif rid=="R8":
            rec = x[x.xbrl_flag.eq(met.split(": ")[-1])].iloc[0]
            k,n,ci = int(rec.k),int(rec.n),"Wilson, filing unit"
            row["sample"]=rec.window
        elif rid=="R9":
            n = int(unc.loc[unc.feature.eq("third_party_assessor"),"negative_labels"].iloc[0])
            row["sample"]="weighted specificity, reference negatives within 150 labelled filings"
        elif rid in ("R10","R11"):
            rec = (ev[(ev.section=="materiality_first (manual)") & (ev.key=="undetermined")] if rid=="R10"
                   else ev[ev.key==met.split(", ",1)[1]]).iloc[0]
            k,n=int(rec.k),int(rec.n)
            ci="Wilson, record unit" if rid=="R10" else "issuer cluster bootstrap"
            row["sample"]=g
        elif "share (%)" in met:
            rec = unc[(unc.group==g)&(unc.feature==met.split()[0])].iloc[0]
            k,n,ci=int(rec.k),int(rec.n),"company bootstrap"
        elif "minus" in met:
            ci="company bootstrap, adjusted pp"
        row.update(row_id=f"{rid}-{i+1:02d}",k=k,n=n,interval=ci,status="candidate")
    pd.DataFrame(rows).to_csv''')
    ])
    edit(dest,'scripts/depth_step1.py',[
        ('p0 = rogan_gladen(q0,','row["negative_labels"] = int((T[:,j]==0).sum())\n                p0 = rogan_gladen(q0,')])
    # Repeated filings belong to the same issuer. Keep the filing/record ratio,
    # bootstrap whole CIKs rather than treating their rows as independent.
    edit(dest,'scripts/depth_step3_baseline.py',[
        ('row.update(row_id=', '''if "0-1.2%" in row["decision_rule"]:
            row["decision_rule"]="Only assess change with a paired interval and a matched feature-specific stability reference. Otherwise descriptive only."
        row.update(row_id='''),
        ('"latest usable 10-K per company, Russell 3000 holdings of 2026-12-04, FY cohort Y3"',
         repr(group+", holdings 2026-12-04, window "+"/".join(YEARS))),
        ('    today =', '''    def cluster(frame, column, seed):
        pairs=frame.groupby("cik",sort=True)[column].agg(["sum","size"]).to_numpy(dtype=float)
        rng=np.random.default_rng(seed)
        draws=rng.integers(len(pairs),size=(2000,len(pairs)))
        rates=pairs[:,0][draws].sum(1)/pairs[:,1][draws].sum(1)
        return [round(float(v),1) for v in np.percentile(100*rates,[2.5,97.5])]
    today ='''),
        ('lo, hi = wilson(int(r.k), int(r.n))','''key="xbrl_"+r.xbrl_flag
        cohort=disc[disc.cohort.isin(r.window.split("|")) & disc.text_usable & disc[key].notna()]
        assert len(cohort)==r.n and int(cohort[key].sum())==r.k
        lo,hi=cluster(cohort,key,20261216+int(r.name))'''),
        ('"Wilson, filing unit"', '"issuer cluster bootstrap, filing unit"'),
        ('"Wilson, record unit"', '"issuer cluster bootstrap, record unit"'),
        ('report counts with descriptive Wilson intervals','report counts with issuer-cluster intervals')
    ])
    edit(dest,'scripts/depth_step2.py',[
        ('    add("8-K/A follow-up"', '''    codes=ev.assign(unresolved=ev.materiality_first.eq("undetermined"))
    clusters=codes.groupby("cik").unresolved.agg(["sum","size"]).to_numpy(dtype=float)
    draws=np.random.default_rng(20261222).integers(len(clusters),size=(2000,len(clusters)))
    rates=clusters[:,0][draws].sum(1)/clusters[:,1][draws].sum(1)
    for entry in rows:
        if entry["section"]=="materiality_first (manual)" and entry["key"]=="undetermined":
            entry["lo"],entry["hi"]=np.round(np.percentile(rates*100,[2.5,97.5]),1)
            entry["note"]+="; issuer cluster bootstrap"
    add("8-K/A follow-up"''')
    ])
    edit(dest,'src/depth_web.py',label+[
        ('Not stated in first filing','Undetermined at first Item 1.05 in record'),
        ('首份申报未说明','记录首份 Item 1.05 尚未确定'),
        ('事件前 10-K 提及','首次 Item 1.05 申报前的 10-K 提及'),
        ('事件后 10-K 提及','首次 Item 1.05 申报后的 10-K 提及'),
        ('"pct_Y1"','"pct_start"'),('"pct_Y3"','"pct_end"'),
        ('"raw": _n(b.diff_pp)', '"n": int(a.n), "model": a.model, "raw_lo": _n(b.lo), "raw_hi": _n(b.hi), "raw": _n(b.diff_pp)'),
        ('"y1": _n(r["pct_start"])','"n": int(r["n_companies"]), "start": r["start"], "end": r["end"], "pct_start": _n(r["pct_start"])'),
        ('"y3": _n(r["pct_end"])','"pct_end": _n(r["pct_end"])'),
        ('    return {"unc": unc,', '''    alias = {"freq_quarterly":"quarterly"}
    for row in gaps+change:
        row["source_key"]=row["f"]
        row["f"]=alias.get(row["f"],row["f"])
    unc = {alias.get(f,f):v for f,v in unc.items()}
    counts = [{"f":alias.get(r.feature,r.feature),"source_key":r.feature,"g":GROUP[r.group],
               "k":int(r.k),"n":int(r.n),"sens":_n(r.sens,3),"spec":_n(r.spec,3),
               "valid_boot":_n(r.valid_boot,0)} for r in u.itertuples() if r.feature not in skip]
    return {"counts":counts, "unc": unc,'''),
        ('Only “periodically”','Briefings mentioned, frequency unresolved'),('只说“定期”','提及汇报但频率未识别'),
        ('Share saying only “periodically”','Share with unresolved briefing frequency'),
        ('    return {"readers": READERS', '''    full = b[["row_id","rec_id","metric","group","baseline","lo","hi","k","n","interval","sample","source","decision_rule"]]
    return {"baselines":full.astype(object).where(full.notna(),None).to_dict("records"),"readers": READERS'''),
        ('base.append({"k": key','base.append({"row_id":x.row_id,"n":int(x.n),"k": key')
    ])
    edit(dest,'build_web_data.py',[
        ('"States the reporting line"','"Single supervisor identified for security lead"'),
        ('"candidate": "S2"', '"candidate": "S3"'),
        ('FEATURES = [',f'YEARS = {YEARS!r}\nFEATURES = ['),
        ('d["in_balanced_panel"] & d["text_usable"]','d.cohort.isin(YEARS) & d["text_usable"]'),
        ('full == 3','full == len(YEARS)'),('for y in ("Y1", "Y2", "Y3")','for y in YEARS'),
        ('for y in ("Y2", "Y3")','for y in YEARS[1:]'),
        ('panel = {"n":', 'panel = {"years":list(YEARS),"n":'),
        ('site.update(depth_web.depth(skip))','''site.update(depth_web.depth(skip))
            bpkeys = {r["f"]: r["source_key"] for r in site["change"]}
            site["panel"]["tested_shares"] = {k: [num(100 * bp.loc[bp.cohort.eq(y),src].mean()) for y in YEARS]
                                              for k,src in bpkeys.items()}
            site["method"]={"group":list(depth_web.GROUP)[0],"years":list(YEARS),"exploratory":True,
                            "unc_order":["raw","raw_lo","raw_hi","corrected","corrected_lo","corrected_hi"],
                            "correction":"Rogan-Gladen, labelled features only, J>.5 and >90% valid draws",
                            "status":"provisional","year_of_filing":"filing_date","period_end":"report_date"}''')
    ])

def stage(name):
    require(re.fullmatch(r"s3_[a-z0-9_]+",name),"new S3 folder only")
    out=ROOT/'interim_v24'/name
    require(out.resolve()==out and not out.exists(),"use a fresh S3 name")
    import csv
    with (S2/'manifest.csv').open(encoding='utf-8-sig', newline='') as handle:
        inputs = list(csv.DictReader(handle))
    require(bool(inputs), 'empty input manifest')
    for item in inputs:
        path = (S2/item['path']).resolve()
        require(path.is_relative_to(S2) and sha(path)==item['sha256'], 'S2 input mismatch')
    out.mkdir()
    for mode in MODES:
        prepare(out,mode)
    for mode in MODES:
        for script in ('scripts/depth_step1.py','scripts/depth_step2.py','scripts/depth_step3_baseline.py','build_web_data.py'):
            run(out/mode,script)
    return out

if __name__ == "__main__":
    require(len(sys.argv)==2,"pass a new s3_ workspace name")
    output=stage(sys.argv[1])
    run(D,'deliver_s3.py',[output.name])
