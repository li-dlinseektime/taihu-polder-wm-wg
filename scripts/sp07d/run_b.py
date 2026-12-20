"""Run migration, or independently validate saved v0.2 with --check."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
from migrate import ROOT,A,B,OUT,load,migrate
from validate import validate,require,check_row
from analysis_b import matrices,stations,quantitative,assessments,figure

def encode(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True)

def write_csv(path,rows):
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fields,lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:encode(v) if isinstance(v,(dict,list)) else v for k,v in row.items()})

def archive(d,root):
    with (ROOT/'data/registry/index.csv').open(encoding='utf-8-sig') as f:
        mapping={r['source_id']:r for r in csv.DictReader(f)}
    for key,r in d['sources'].items():
        state='not_rehashed'
        if key not in mapping:
            state='unmapped'
        elif root:
            info=mapping[key]
            path=Path(root)/info['folder']/info['archive_filename']
            if not path.is_file():
                state='missing'
            else:
                digest=hashlib.sha256(path.read_bytes()).hexdigest()
                state='match' if digest==r['sha256']==info['sha256'] else 'mismatch'
        yield dict(source=key,status=state,archive_status=r['archive_status'],image_review='not_performed')

def changes(old,new):
    mappings={'WG_002A':'WG_002','WG_002B':'WG_002','WG_004':'OBS_ST_001 ISS_003',
              'WG_018':'WG_018G WG_018S WG_018A','WM_C01':'WM_C01 WM_C01_BASE',
              'WG_C02':'WG_C02 WG_C02_RULE','WM_C06':'WM_C06 WM_LOT',
              'WG_C01':'WG_C01 OBS_SHARE_50 OBS_SHARE_30 OBS_SHARE_20'}
    for i in (20,21,22):
        mappings[f'REL_D_{i:03}']=f'NEG_{i:03}'
    index={i:r for rows in new.values() for i,r in rows.items()}
    for table,rows in old.items():
        for i,row in rows.items():
            if new[table].get(i)==row:
                continue
            targets=mappings.get(i,i if i in index else '')
            reason={'sources':'§2 CR001 文档性质','entities':'§2 CR003 类别不造主体',
                    'observations':'§2 CR002/004/005/006 口径、时间、产权与冲突'}.get(table,'§2 CR003/004 与 §3 主体、时态、关系裁决')
            yield dict(table=table,old_id=i,new_ids=targets.split(),old=row,
                       new=[index[j] for j in targets.split() if j in index],reason=reason)
        for i,row in new[table].items():
            if i not in rows:
                yield dict(table=table,old_id=None,new_ids=[i],old=None,new=[row],reason='§2–3 拆分或负例隔离，依据见记录证据')

def negative_checks(d):
    explicit=[r for r in d['relations'].values() if r['link_status']=='explicit']
    pairs={(w,g) for r in explicit for w in r['wm_ids'] for g in r['wg_ids']}
    tests={
        'NEG_001':('WM_004','WG_005') not in pairs and d['observations']['OBS_ST_001']['ownership_category']=='unknown',
        'NEG_002':not any(w=='WM_006' and g in ['WG_006','WG_007','WG_008','WG_009'] for w,g in pairs)
                  and d['wm_facts']['WM_008']['assertion_stage']=='designed',
        'NEG_003':not any(g=='WG_018A' for w,g in pairs) and d['relations']['REL_D_017']['link_status']=='candidate',
        'NEG_004':all(d['lineage'][i]['assertion_status'] in ('uncertain','inferred_candidate') for i in ['LIN_C02','LIN_C04','LIN_C05'])
                  and d['relations']['REL_D_011']['realization_status']=='contracted',
        'NEG_020':('WM_002','WG_001') not in pairs,
        'NEG_021':('WM_012','WG_019') not in pairs and d['lineage']['LIN_ZS_MISMATCH_02']['assertion_status']=='uncertain',
        'NEG_022':('WM_C02','WG_C05') not in pairs and d['relations']['REL_D_015']['link_status']=='candidate'}
    results=[]
    for key,r in d['negative_relation_tests'].items():
        require(tests.get(key),key)
        results.append(dict(id=key,result='blocked',reason=r['rejection_reason'],evidence_ids=r['evidence_ids']))
    return results

def fixtures(d):
    path=A/'fixtures/invalid_schema_fixtures.jsonl'
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        f=json.loads(line)
        try:
            check_row(f['target_table'],f['invalid_record'],d)
        except ValueError as e:
            yield dict(id=f['fixture_id'],result='rejected',reason=str(e))
        else:
            raise ValueError('fixture accepted '+f['fixture_id'])

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--raw',default=os.getenv('TAIHU_RAW'))
    args=parser.parse_args()
    old=load(A)
    d=load(B) if args.check else migrate(old)
    validate(d)
    results=matrices(d)
    results['panel'],results['funding']=quantitative(d)
    results['stations']=stations(d)
    results['assessments']=list(assessments(d))
    results['negative_audit']=negative_checks(d)
    results['fixture_audit']=list(fixtures(d))
    results['legacy_references']=[]
    for n,keys in enumerate([[],['REL_D_007','REL_D_008'],['REL_D_013'],[],['REL_D_017'],['NEG_021']],1):
        records=[(d['relations']|d['negative_relation_tests'])[k] for k in keys]
        results['legacy_references'].append(dict(legacy_id=f'ZS_REL_{n:03}',records=keys,
            status=records[0].get('link_status','negative') if records else 'excluded_ISS_009',
            evidence_ids=sorted({e for r in records for e in r['evidence_ids']})))
    results['conflicts']=[dict(sorted(r.items())) for r in d['observations'].values() if r['conflict_issue_ids']]
    results['warnings']=[r for r in results['timeline'] if not r['start'] or not r['end'] or r['review']=='unreviewed']
    svg=figure(results['stations'],results['funding'])
    OUT.mkdir(exist_ok=True,parents=True)
    audit=list(archive(d,args.raw))
    print('Source check (no image review):',[(r['source'],r['status']) for r in audit])
    if args.raw:
        write_csv(OUT/'source_audit.csv',audit)
        require(all(r['status']!='mismatch' for r in audit),'source hash mismatch')
    if not args.check:
        for table,rows in d.items():
            (B/(table+'.jsonl')).write_text(''.join(encode(r)+'\n' for r in rows.values()),encoding='utf8',newline='\n')
        (B/'migration.jsonl').write_text(''.join(encode(r)+'\n' for r in changes(old,d)),encoding='utf8',newline='\n')
    for name,rows in results.items():
        write_csv(OUT/(name+'.csv'),rows)
    (OUT/'profiles.svg').write_text(svg,encoding='utf8',newline='\n')
    print({k:len(v) for k,v in d.items()})
    print({k:len(v) for k,v in results.items()})

if __name__=='__main__':
    main()
