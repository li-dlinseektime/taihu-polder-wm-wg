from collections import defaultdict, Counter
from decimal import Decimal
from html import escape
from validate import require

def unique(rows,field):
    return sorted({v for r in rows for v in r[field]})

def stations(d):
    groups=defaultdict(dict)
    for o in d['observations'].values():
        if (o['measurement_basis']!='inventory_snapshot' or o['time']['kind']!='observation'
            or (o['time']['start'],o['time']['end'])!=('1999','1999')
            or o['status_at_observation']!='active' or o['review_status']=='rejected'
            or d['entities'][o['entity_id']]['entity_type']!='facility'):
            continue
        require(len(o['scope_entity_ids'])==1,'station scope')
        scope=o['scope_entity_ids'][0]
        for sample in ['all','drainage']:
            if sample=='drainage' and o['function_mode'] not in ['combined','drainage_only']:
                continue
            groups[scope,sample].setdefault(o['entity_id'],[]).append(o)
    out=[]
    for (scope,sample),members in sorted(groups.items()):
        power=[]
        counts=Counter()
        for rows in members.values():
            require(len({(r['ownership_category'],r['function_mode']) for r in rows})==1,'station conflict')
            counts[rows[0]['ownership_category']]+=1
            kw={r['value'] for r in rows if r['unit']=='kW' and r['value_qualifier']=='exact' and r['value'] is not None}
            require(len(kw)<=1,'power conflict')
            power.extend(kw)
        flat=sum(members.values(),[])
        out.append(dict(scope=scope,label=d['entities'][scope]['label'],sample=sample,year=1999,
            active=len(members),state_owned=counts['state_owned'],collective=counts['collective'],
            unknown=counts['unknown'],other=len(members)-counts['state_owned']-counts['collective']-counts['unknown'],
            known_kw_stations=len(power),kw_if_complete=sum(power) if len(power)==len(members) else None,
            station_ids=list(members),obs_ids=[r['obs_id'] for r in flat],evidence_ids=unique(flat,'evidence_ids'),
            issue_ids=unique(flat,'conflict_issue_ids'),review='pending'))
    return out

def quantitative(d):
    panel={}
    investments=defaultdict(list)
    for o in d['observations'].values():
        if o['review_status']=='rejected':
            continue
        t=o['time']
        if o['accounting_unit_id'] and o['metric']!='polder_drainage_area':
            key=(o['accounting_unit_id'],o['metric'])
            year=t['start']
            require(t['end']==year and len(year)==4 and o['value_qualifier']=='exact','panel year')
            row=panel.setdefault(key,dict(account=key[0],metric=key[1],unit=o['unit'],scope=o['entity_id'],
                basis=o['measurement_basis'],price=o['price_basis'],currency=o['currency'],review='pending'))
            require(year not in row and row['scope']==o['entity_id'],'duplicate or changed panel scope')
            row[year]=o['value_raw']
            row[year+'_ref']=[o['obs_id'],*o['evidence_ids'],o['cell_locator']]
        if o['metric'].startswith('funding_'):
            investments[o['entity_id']].append(o)
    funds=[]
    for entity,rows in investments.items():
        totals=[o for o in rows if o['metric']=='funding_total']
        require(len(totals)==1,'investment denominator')
        total=totals[0]
        parts=[o for o in rows if o!=total]
        require(all(o['scope_entity_ids']==[entity] and o['time']==total['time'] and
                    o['value_qualifier']=='exact' and o['value'] is not None for o in rows),'funding scope')
        require(len({o.get('contributor',o['metric']) for o in parts})==len(parts),'duplicate component')
        units={o['unit'] for o in parts}
        require(units in [{'percent'},{total['unit']}],'mixed funding units')
        denominator=Decimal('100' if units=={'percent'} else total['value_raw'])
        require(denominator>0 and sum(Decimal(o['value_raw']) for o in parts)==denominator,'balance')
        for o in parts:
            funds.append(dict(entity=entity,time=o['time'],part=o.get('contributor',o['metric']),
                value=o['value_raw'],unit=o['unit'],total=total['value'],total_unit=total['unit'],
                share_pct=round(Decimal(o['value_raw'])*100/denominator,2),price=total['price_basis'],
                obs_ids=[o['obs_id'],total['obs_id']],facts=o['associated_fact_ids'],evidence_ids=o['evidence_ids'],review='pending'))
    return list(panel.values()),funds

def matrices(d):
    timeline=[]
    coverage={}
    nodes={}
    edges=[]
    responsibilities=[]
    for table,side in [('wm_facts','WM'),('wg_facts','WG'),('lineage','lineage')]:
        for i,r in d[table].items():
            t=dict(sorted(r['time'].items()))
            scope=r.get('entity_id') or r.get('governed_entity_id')
            if side=='lineage':
                scope=[r['from_entity_ids'],r['to_entity_ids']]
            row=dict(side=side,id=i,case=r.get('case_id'),scope=scope,task=r.get('task',r.get('relation_type')),
                     **t,statement=r.get('statement',r['scope_note']),scope_note=r['scope_note'],
                     status=r.get('assertion_stage',r.get('claim_basis',r.get('assertion_status'))),
                     evidence_ids=r['evidence_ids'],review=r['review_status'])
            timeline.append(row)
            if side=='lineage':
                continue
            key=(r['case_id'],scope,r['task'],t['kind'],t['start'],t['end'],t['precision'])
            cell=coverage.setdefault(key,dict(case=key[0],scope=scope,task=r['task'],**t,WM=[],WG=[],pending=[],evidence_ids=[],families=[]))
            evidence=[d['evidence'][e] for e in r['evidence_ids']]
            sources=[d['sources'][e['source_id']] for e in evidence]
            known=scope and t['start'] and r['task']!='unknown' and r['review_status']!='rejected' and all(
                s['archive_status']=='original_archived' for s in sources)
            cell[side if known else 'pending'].append(i)
            cell['evidence_ids']=sorted(set(cell['evidence_ids']+r['evidence_ids']))
            cell['families']=sorted(set(cell['families']+[s['source_family_id'] for s in sources]))
    for i,r in d['relations'].items():
        if len(r['wm_ids'])>1 and len(r['wg_ids'])>1:
            require(r['link_status']=='candidate','ambiguous many-to-many')
            responsibilities.append(dict(relation_id=i,wm=r['wm_ids'],wg=r['wg_ids'],scope=r['scope_note'],
                link_status=r['link_status'],realization_status=r['realization_status'],basis=r['relation_basis'],
                type=r['relation_type'],time=r['time'],evidence_ids=r['evidence_ids'],review=r['review_status']))
            continue
        for mid in r['wm_ids']:
            for gid in r['wg_ids']:
                m,g=d['wm_facts'][mid],d['wg_facts'][gid]
                row=dict(relation_id=i,wm=mid,wg=gid,scope=m['entity_id'],target=r.get('target_entity_id'),
                    task=m['task'],wg_task=g['task'],actor_ids=g['actor_ids'],actor_label=g['actor_label_raw'],
                    role=g['role'],link_status=r['link_status'],realization_status=r['realization_status'],
                    basis=r['relation_basis'],type=r['relation_type'],time=r['time'],evidence_ids=r['evidence_ids'],
                    scope_note=r['scope_note'],review=r['review_status'])
                responsibilities.append(row)
                if r['link_status'] not in ('explicit','bounded_scope') or r['review_status']=='rejected':
                    continue
                for node,f,kind in [(mid,m,'WM'),(gid,g,'WG')]:
                    nodes[node]=dict(id=node,type=kind,label=f['statement'],evidence_ids=f['evidence_ids'],time=f['time'],review=f['review_status'])
                edges.append(dict(source=gid,destination=mid,**row))
    for cell in coverage.values():
        cell['review']='pending_human'
        cell['visibility']='both' if cell['WM'] and cell['WG'] else 'WM' if cell['WM'] else 'WG' if cell['WG'] else 'pending'
    return dict(timeline=sorted(timeline,key=lambda r:r['start'] or '9999'),coverage=list(coverage.values()),
        responsibility=responsibilities,nodes=list(nodes.values()),edges=edges,
        candidates=[r for r in responsibilities if r['link_status']=='candidate'])

def assessments(d):
    for i,dim,criterion,arrangement,judgement,limit in [
        (10,'coordination','跨村联并后有共同协调主体与分摊安排','受益村干部组建管委会并确定分摊原则','supported','设立事件，后续履行待查'),
        (2,'functional','整治投入能满足明确排涝目标','志载多次投入但效果甚微','indeterminate','缺目标阈值和实测，原因未知'),
        (16,'functional','设防范围内指定防汛指挥和预降触发条件','责任表与警报指令条款并存','supported','只评价预案职责'),
        (11,'multi_objective','整标明确包含水环境与防汛设施的运养责任','B标同时列两类工程和服务方','supported','合同范围，目标冲突处理与履行待查')]:
        r=d['relations'][f'REL_D_{i:03}']
        m=d['wm_facts'][r['wm_ids'][0]]
        require(r['link_status']=='explicit' and r['review_status']!='rejected','assessment evidence')
        yield dict(assessment_id=f'AS{i}',entity_id=m['entity_id'],task=m['task'],time=r['time'],dimension=dim,
            criterion_text=criterion,observed_arrangement=arrangement,judgement=judgement,relation_ids=[r['relation_id']],
            evidence_ids=r['evidence_ids'],realization_status=r['realization_status'],scope_note=limit,reviewer_status='unreviewed')

def figure(stations,funds):
    rows=[r for r in stations if r['sample']=='drainage']
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="610" font-family="Microsoft YaHei,sans-serif" fill="#143449">',
         '<rect width="100%" height="100%" fill="#f6f9fa"/>']
    def text(x,y,s,size=16):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}">{escape(str(s))}</text>')
    def bar(x,y,w,color,ids):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="20" fill="{color}"><title>{escape(str(ids))}</title></rect>')
    text(32,44,'1999 年含排在用站产权构成   ·   深蓝 国有/国营    青绿 集体',21)
    for j,r in enumerate(rows):
        y=85+j*46
        text(32,y,r['label'])
        x=300
        for k,c in [('state_owned','#225073'),('collective','#259789')]:
            width=r[k]*46
            bar(x,y-16,width,c,r['obs_ids'])
            x+=width
        text(710,y,f"{r['state_owned']} 国 / {r['collective']} 集")
    text(32,255,'1976 年胜西北部项目   ·   名义投资构成',21)
    labels=['县补助','社队投资','生产队集资','社员自筹']
    names=dict(zip(['county_subsidy','commune_brigade','production_team','member_self_raised'],labels))
    for j,r in enumerate(x for x in funds if x['unit']=='10k_cny'):
        y=300+j*50
        text(32,y,names[r['part'].removeprefix('funding_')])
        bar(300,y-16,float(r['share_pct'])*11,'#b76a37',r['obs_ids'])
        text(710,y,f"{r['value']} 万元   {r['share_pct']}%")
    text(32,532,'来源见 stations.csv 与 funding.csv 的观测编号。图中产权仅表示名录属性。',15)
    text(32,561,'SP-07D-B   /   研究者待核',14)
    return '\n'.join(svg+['</svg>'])
