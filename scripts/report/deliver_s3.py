"""S3 publication inputs and explicit bridges to v2.3. Never overwrite a completed delivery."""
import json, re, sys, shutil, hashlib
import numpy as np
import pandas as pd
from run_s3 import ROOT, P, ST, CUR, S2, MODES, YEARS, GROUP, sha, require, D

def df(p):
    return pd.read_csv(p, dtype={'cik':str,'issuer_cik':str}, low_memory=False)

def js(p):
    return json.loads(p.read_bytes())

def save_json(p,data):
    with p.open('x',encoding='utf8') as f:
        json.dump(data,f,ensure_ascii=False,allow_nan=False,separators=(',',':'))

def write(d, name, data):
    pd.DataFrame(data).to_csv(d/name,index=False,encoding="utf-8-sig",mode="x",lineterminator="\n")

def event_summary(d):
    raw=df(S2/'events.csv').set_index('record_id')
    man=df(P/'data/cases/materiality_manual_v2.csv').set_index('incident_id').loc[raw.index]
    require(len(raw)==35 and raw.index.is_unique and man.index.is_unique,'35 IDs')
    for m,r in [('first_105_code','materiality_first'),('financial_first','financial_first'),
                ('first_105_url','filing_url'),('first_105_date','first_filing_date'),('case_id','case_id')]:
        require((man[m]==raw[r]).all(),m)
    require(man.loc['INC0022','last_url']==man.loc['INC0023','first_105_url'],'amendment link')
    evidence=[]
    for rid in ('INC0022','INC0023'):
        url=raw.loc[rid,'filing_url']
        f=P/'data/raw/edgar_text_cache'/(hashlib.sha1(url.encode()).hexdigest()+'.txt')
        text=' '.join(f.read_text(encoding='utf-8-sig').split())
        if rid=='INC0023':
            require('amends the Current Report on Form 8-K' in text and 'February 27, 2024' in text and
                    'February 21, 2024' in text, 'COR amendment')
        evidence.append({'record':rid,'url':url,'sha256':sha(f),'form':man.loc[rid,'first_105_form']})
    write(d,'COR_sources.csv',evidence)
    link=raw[['case_id','issuer_cik','first_filing_date','materiality_first','financial_first','case_link','filing_url']].copy()
    link['form']=man.first_105_form
    link['first_record']=link.index
    link.loc['INC0023','first_record']='INC0022'
    link['relation']=np.where(link.index=='INC0023','amends_INC0022','retain')
    write(d,'event_links.csv',link.reset_index())
    result={}
    tab=[]
    for label,sub in [('records',raw),('linked_first',raw.drop(index='INC0023'))]:
        parts={}
        for group,ss in [('all',sub),('sp500',sub[sub.in_sp500])]:
            x=pd.crosstab(ss.materiality_first,ss.financial_first)
            counts=ss.materiality_first.value_counts().to_dict()
            for a in ('material','not_material','undetermined'):
                for b in ('material','not_material','undetermined'):
                    tab.append(dict(scope=label,group=group,event=a,financial=b,k=int(x.get(b,{}).get(a,0)),n=len(ss)))
            parts[group]={'n':len(ss),'issuers':ss.cik.nunique(),'event':counts,
                          'financial':ss.financial_first.value_counts().to_dict()}
        result[label]=parts
    write(d,'event_crosswalk.csv',tab)
    result['cells']=tab
    return result

def reg_key(r):
    return (r.rec_id,r.metric, r.group if r.group.startswith("Small") else "*")

def compare_registry(d,records):
    old=df(P/ST/'retest_baseline_v3.csv')
    src={reg_key(r):r for r in old.itertuples()}
    require(len(src)==len(old)==30,'old register')
    rows=[]
    for i,r in enumerate(records['main'].itertuples()):
        prev=src.pop(reg_key(r))
        alt=records['strict'].iloc[i]
        require(reg_key(r)==reg_key(alt),r.row_id)
        why={'R1':'上级修订与回退','R2':'分母与公司重抽样','R6':'三等分按 CIK 顺序打破同分，另有回退和分数修订','R8':'Y2–Y3 逐行分母，按发行人重抽样',
             'R9':'冻结规则的加权特异度，仅方法说明','R10':'记录口径，按发行人重抽样','R11':'首次 1.05 前后，按发行人重抽样'}
        row=dict(id=r.row_id,item=r.metric,old_group=prev.group,group=r.group,unit='pp' if 'minus' in r.metric else
            'ratio' if r.rec_id=='R9' else '%',reason=why.get(r.rec_id,'更换横截面并重估'),page='登记表 '+r.rec_id,
            method=r.interval,source=r.source,match='matched')
        for name,x in [('old',prev),('main',r),('strict',alt)]:
            for field in ('baseline','lo','hi','k','n'):
                row[name+'_'+field]=getattr(x,field,None)
        row['main_minus_old']=round(r.baseline-prev.baseline,4)
        row['main_minus_strict']=round(r.baseline-alt.baseline,4)
        rows.append(row)
    require(not src,'unmatched registry')
    write(d,'register_delta.csv',rows)

def tabulate(d,folder,mode,events):
    f=folder/ST
    sample=df(S2/(mode+'.csv'))
    site=js(folder/'web/data/site.json')
    reg=js(folder/'web/data/register.json')
    ul=df(f/'uncertainty_v3.csv')
    stats=[]; joint=[]
    for key,g in [('all',sample),*sample.groupby('size_bucket')]:
        scores={k:float(g[k].median()) for k in ['score_organization','score_process','score_transparency','maturity_score']}
        freq={k:int(g.board_reporting_freq.eq(k).sum()) for k in site['freq']}
        stats.append(dict(sample=mode,group=key,n=len(g),**scores,**freq))
        for a in (True,False):
            for b in (True,False):
                num=int(((g.reports_to_disclosed==a)&(g.freq_quarterly==b)).sum())
                joint.append(dict(sample=mode,group=key,supervisor=a,quarterly=b,k=num,n=len(g)))
    overview={r['key'] for r in site['features']}
    tested={r['f'] for r in site['change']}
    require(len(overview)==15 and len(tested)==13 and len(overview&tested)==11,'panel keys')
    keys=[]
    tiers=df(folder/'data/labels/feature_tiers_v3_rev1.csv').set_index('feature').tier_final
    for key in sorted(overview|tested|{'third_party_assessor'}):
        src='freq_quarterly' if key=='quarterly' else key
        note={'employee_training':'仅检验，沿用原检验预设','prior_incident_mentioned':'仅检验，召回有限',
              'fw_iso27001':'仅概览，未列入原检验','board_tech_committee':'仅概览，未列入原检验',
              'reports_to_disclosed':'仅概览，派生分类','discloses_leader_experience':'仅概览，派生字段',
              'third_party_assessor':'不公开，规则特异度低'}
        keys.append(dict(web_key=key,source_key=src,overview=key in overview,tested=key in tested,
                         tier=tiers.get(src,'派生'),scope=note.get(key,'共同项')))
    if mode=='main':write(d,'feature_map.csv',keys)
    # S4 uses the release subset and its matching estimates only.
    site['method'].update({'seed':20261212,'panel_seed':20261213,'draws':{'share':2000,'gaps':1000,'panel':1000},
        'ciso_lead_tier':'caution','correction_scope':'sensitivity only, not for derived categories',
        'multiple_testing':'pointwise 95%, unadjusted','panel_default':'tested_shares','fallback_count':int((~sample.is_latest).sum())})
    site['groups']=stats
    site['supervisor_quarterly']=joint
    site['event_summary']=events
    site['thresholds']={'valid':int(sample.yoy_similarity.count()),'gt095':int(sample.yoy_gt095.sum()),
                        'ge099':int(sample.yoy_ge099.sum()),'missing':int(sample.yoy_similarity.isna().sum())}
    site['panel']['feature_map']=[r for r in keys if r['overview'] or r['tested']]
    for row in site['events']:
        row['first_record']='INC0022' if row['record_id']=='INC0023' else row['record_id']
        if row['case_id'] in ('COR','COR-2'):
            row.update(link_status='confirmed_amendment_link',event_key='first-INC0022')
    for r in site['change']:
        r['shares']=site['panel']['tested_shares'][r['f']]
    # The old default threshold assumed every series had the same flip-rate proxy.
    for b in reg['baselines']:
        if 'gap counts as closed' in b['decision_rule']:
            b['decision_rule']='An interval including zero leaves the sign uncertain. Do not infer equality without an equivalence margin and test.'
        if '0-1.2%' in b['decision_rule']:
            b['decision_rule']='Only assess change with a paired interval and a matched feature-specific stability reference. Otherwise descriptive only.'
    for item in reg['items']:
        if item["id"]=="R10":
            item["chk"]={"zh":"分列记录与首报组，按发行人重抽样描述记录比例。","en":"Separate records from linked first reports. Resample issuers for record shares."}
        if item["id"]=="R11":
            item['act']={'zh':'对照首次 Item 1.05 申报前后的治理叙述，限描述性观察。','en':'Compare governance text before and after the first Item 1.05 filing descriptively.'}
    reg['sample']=mode
    reg['status']='candidate'
    reg['year_window']=list(YEARS)
    reg['retest_done']=False
    site['method']['cluster_seeds']={'R8':'20261216..20261221','R10':20261222,'R11':[20261214,20261215]}
    for tag,r in zip(site['xbrl'],[x for x in reg['baselines'] if x['rec_id']=='R8'],strict=True):
        require((tag['k'],tag['n'])==(r['k'],r['n']),r['row_id'])
        tag.update(lo=r['lo'],hi=r['hi'],interval=r['interval'])
    target=d/mode
    target.mkdir()
    save_json(target/'site.json',site)
    save_json(target/'register.json',reg)
    shutil.copyfile(folder/'web/data/companies.json',target/'companies.json')
    return stats,joint,site

def comparison(d,out):
    tables={'uncertainty':(['group','feature'],['k','n','raw_pct','raw_lo','raw_hi','corrected_pct','corr_lo','corr_hi','valid_boot']),
            'adjusted_gaps':(['feature','contrast','model'],['n','diff_pp','lo','hi']),
            'change_vs_noise':(['feature'],['n_companies','k_start','k_end','net_pp','net_lo','net_hi','added','dropped'])}
    for name,(keys,fields) in tables.items():
        views=[]
        for mode,base in [('old',P),('main',out/'main'),('strict',out/'strict')]:
            t=df(base/ST/(name+'_v3.csv'))
            t=t[t.feature!='third_party_assessor'].copy()
            if 'group' in keys:t.loc[t.group.str.startswith('All'),'group']='All'
            require(not t.duplicated(keys).any(),name)
            views.append(t.set_index(keys).reindex(columns=fields).add_prefix(mode+'_'))
        joined=pd.concat(views,axis=1).reset_index()
        write(d,name+'_delta.csv',joined)

def bridge(d):
    # Hold the sample constant while varying the supervisor rule. No old intervals reused.
    rows=[]
    for mode in MODES:
        t=df(S2/(mode+'.csv'))
        X=pd.get_dummies(t.gics_sector,drop_first=True,dtype=float)
        X.insert(0,'mid',t.size_bucket.str.startswith('Mid').astype(float))
        X.insert(0,'large',t.size_bucket.str.startswith('Large').astype(float))
        X.insert(0,'const',1.)
        for field,values in [('frozen_bool',t.reports_to_disclosed_v3),('single',t.reports_to_disclosed),
                             ('any_known',t.reports_to_disclosed|t.review.eq('joint_no_single_superior'))]:
            est=np.linalg.lstsq(X.to_numpy(),values.astype(float)*100,rcond=None)[0]
            record=dict(sample=mode,definition=field,k=int(values.sum()),n=len(t),
                        large_small_adj_pp=round(est[1],4),mid_small_adj_pp=round(est[2],4))
            for label in ['Large','Mid','Small']:
                part=values[t.size_bucket.str.startswith(label)]
                record[label+'_k']=int(part.sum())
                record[label+'_n']=len(part)
            rows.append(record)
    write(d,'supervisor_bridge.csv',rows)

def differences(d,site,other):
    # Compare with the original v2.3 tag denominators even after publishing v2.4.
    old={'xbrl':[{'xbrl': 99.6, 'n': 4292}, {'xbrl': 99.5, 'n': 4430}, {'xbrl': 99.4, 'n': 4413}, {'xbrl': 99.8, 'n': 4447}, {'xbrl': 99.7, 'n': 4387}, {'xbrl': 4.4, 'n': 4454}]}
    issues=[]
    def add(q,metric,previous,value,k,n,reason,page,unit):
        issues.append(dict(id=q,metric=metric,old=previous,main=value,k=k,n=n,unit=unit,reason=reason,page=page,result='checked'))
    for tag,prev in zip(site['xbrl'],old['xbrl'],strict=True):
        add('Q01',tag['flag'],str(prev['xbrl'])+'% n='+str(prev['n']),tag['xbrl'],tag['k'],tag['n'],'仅 Y2–Y3 有效标签','首页、图6','% 申报')
    add('Q02','CISO 牵头',47.8,site['unc']['ciso_lead']['a'][0],1046,2433,'提及和牵头分开，提及仍为 1162 家','图2','% 公司')
    add('Q03','识别单一上级',791,792,792,2433,'VRSN 映射和 AIR、PLD 归类，另报任一上级 793','图1、2、8、R1','公司')
    add('Q04','分析横截面',2431,site['summary']['latest'],2433,2542,'NECB、PVLA 回退，严格样本 '+str(other['summary']['latest']),'图4B、登记表','公司')
    add('Q05','同比 > 0.95',50.7,site['mech']['self95'],1208,2369,'舍入前判定，旧分子 1202','图1、5','% 文本对')
    add('Q06','逐项区间下界为正','概览15项、检验13项',sum(x['lo']>0 for x in site['change']),10,13,'同一面板 2146 家，默认显示检验清单','图5','指标')
    for f in site['freq']:
        add('Q07',f,'四类未分清',site['groups'][0][f],site['groups'][0][f],2433,'独立分类，未识别频率不等于仅说定期','图2、结论02、R2','公司')
    for i,row in enumerate(site['groups'][1:]):
        add('Q08',row['group'],[61,62.6,53.7][i],row['maturity_score'],None,row['n'],'等权中位数，流程分另列','图4、对标','分')
    add('Q09','归并对照','35条记录',34,34,35,'仅关联 COR 修订，保留 35 路由、34 发行人','第6章、R10','首报组')
    for t in ['VRSN','ALLO']:
        x=next(r for r in js(d/'main/companies.json') if r['t']==t)
        add('Q10',t,'2026 财年',x['report_date'],None,None,'申报日 '+x['filing_date'],'对标','期末日')
    add('Q10','VFC 来源','申报及补充背景','首份 1.05 单列',None,None,'新闻和行情独立标注，文字界面待 S4','案例','来源')
    write(d,'Q01-Q10.csv',issues)

def deliver(out):
    d=out/'delivery'
    d.mkdir(exist_ok=True)
    require(not any(d.iterdir()),'use a fresh directory')
    events=event_summary(d)
    compare_registry(d,{mode:df(out/mode/ST/'retest_baseline_v3.csv') for mode in MODES})
    comparison(d,out)
    bridge(d)
    stats=[];joint=[];sites={}
    for mode in MODES:
        t,j,sites[mode]=tabulate(d,out/mode,mode,events)
        stats.extend(t);joint.extend(j)
    write(d,'groups.csv',stats)
    write(d,'joint.csv',joint)
    differences(d,sites['main'],sites['strict'])
    print('S3 delivery',d)

if __name__=='__main__':
    require(len(sys.argv)==2 and re.fullmatch(r's3_[a-z0-9_]+',sys.argv[1]),'workspace name')
    deliver(ROOT/'interim_v24'/sys.argv[1])
