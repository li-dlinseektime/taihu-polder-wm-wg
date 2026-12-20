"""Deterministic Lead decisions. IDs here refer to the frozen A edition."""
import json
import re
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT/'data/sp07d_pilot'
B = ROOT/'data/sp07d_v02'
OUT = ROOT/'outputs/sp07d'
KEY = dict(sources='source_id', evidence='evidence_id', entities='entity_id', lineage='lineage_id',
           wm_facts='wm_id', wg_facts='wg_id', observations='obs_id', relations='relation_id',
           negative_relation_tests='neg_id')

def load(folder):
    data = {}
    for table, key in KEY.items():
        rows = [json.loads(line) for line in (folder/(table+'.jsonl')).read_text(encoding='utf-8-sig').splitlines()]
        data[table] = {r[key]: r for r in rows}
        if len(data[table]) != len(rows):
            raise ValueError('duplicate '+table)
    return data

def period(kind, raw, start=None, end=None, precision='year'):
    return dict(kind=kind, raw=raw, start=start, end=end, precision=precision if start else 'unknown')

def migrate(old):
    d = deepcopy(old)
    sources, ev, entities, lines, wm, wg, obs, rel, neg = d.values()
    for k,s in sources.items():
        nature = {'X03':['contract','budget','record'],'M12':['plan','record'],'C1_2022':['plan','rule']}
        s.update(document_status='draft' if k=='M00-04' else 'unknown',
                 epistemic_nature=nature.get(k,[{'official_rule':'rule'}.get(s['source_type'],s['source_type'])]))
    for table in d.values():
        for r in table.values():
            t = r.get('time')
            if not t:
                continue
            if t['kind']=='unknown' or not t['start']:
                r['time']=period('unknown',t['raw'])
            elif t['kind']=='event' and not t['end']:
                t['end']=t['start']
            if '上半年' in t['raw']:
                t['precision']='half_year'
            if '春' in t['raw']:
                t['precision']='season'
    lines['LIN_ZS_MISMATCH_02'].update(assertion_status='uncertain',scope_note='行政与水力跨期，归属未知')
    wg['WG_016']['time']=period('observation','1999年名录，1988–96为建年','1999','1999')
    wg['WG_C04']['scope_note']='上海市级规划职责，单圩落实待查'
    wg['WG_C01']['scope_note']='仅列三级比例，拨付部门未详'
    lot, city, area = 'ENT_PROJECT_LOT_B','ENT_SH_REGION','ENT_JP_AREA_1999'
    for key,label,typ,sub,refs in [
        (lot,'园区运养B标','project','contract_lot',['EV_C06']),
        (city,'上海市圩区规划与导则范围','administrative_area','regional',['EV_C04','EV_C05']),
        (area,'江平工程前地区','other','baseline_area',['EV_C01'])]:
        entities[key]=dict(entity_id=key,label=label,entity_type=typ,subtype=sub,aliases=[],
                           evidence_ids=refs,review_status='unreviewed',scope_note=label+'，仅据所引片段')
    lines['LIN_LOT']=dict(lineage_id='LIN_LOT',from_entity_ids=[lot],to_entity_ids=[wm['WM_C06']['entity_id']],
        relation_type='geographic_overlap',time=wg['WG_C06']['time'],evidence_ids=['EV_C06'],assertion_status='explicit',
        review_status='unreviewed',scope_note='仅B标中8座位于胜浦，非整标位于圩内')
    obs['OBS_C_006'].update(entity_id=city,scope_entity_ids=[city])
    rel['REL_D_003']['time']=period('event','县拨款启动','1976','1976')
    for i in range(4,8):
        lines[f'LIN_{i:03}']['time']=period('unknown','只有建站年，服务时段未知')
    for k in list(entities):
        if '_OWNER_' in k or k in ['ENT_ACT_ST_VILLAGE_COLL','ENT_ACT_SP_COMMUNE_BRIGADE','ENT_ACT_SP_PROD_TEAMS','ENT_ACT_SP_MEMBERS']:
            del entities[k]
    wg.pop('WG_004')
    wg.pop('WG_002B')
    wg['WG_002']=dict(wg.pop('WG_002A'),wg_id='WG_002',statement='县、社两级多次投入人力物力财力，未分列',
                      mechanism='县社共同投入',scope_note='仅层级明确，未分账')
    categories={'002':'县、社两级','005':'村办','006':'县','007':'社队','008':'生产队','009':'社员',
                '010':'国有','011':'集体','013':'国营','014':'集体','015':'国营','016':'集体',
                '017':None,'C01':'市、县、镇','C04':'乡镇政府与水务站','C09':'锡北镇'}
    raw_labels={'001':'生产水利救灾委员会','003':'县政府','012':'镇水利农机站','C02':'圩区管理委员会',
                'C03':'太平村专职人员','C05':'上海市水务局','C06':'苏州工业园区生态环境局',
                'C07':'苏州城投基础设施发展有限公司','C08':'春风村党总支书记、灌区主任'}
    for k,g in wg.items():
        actor=g.pop('actor_id')
        label=categories.get(k[3:],raw_labels.get(k[3:]))
        ids=[actor] if k[3:] not in categories and actor else []
        g.update(actor_ids=ids,actor_label_raw=label,actor_category=None if ids else label,
                 actor_identification='identified' if ids else 'category_only' if label else 'unknown',
                 joint_action=True if k=='WG_002' else None)
        if k=='WG_012':
            g['claim_basis']='retrospective_account'
    roster=period('unknown','1960–1988名录，建年另列，运行断面不详')
    for r in [wm['WM_005'],wg['WG_005'],rel['REL_D_004']]:
        r.update(time=roster,scope_note='四行村办名录，废除年空白，运行断面未知')
    rel['REL_D_002'].update(wg_ids=['WG_002'],scope_note='共同投入与收效甚微并记，原因未知',rationale='EV_H03县社两级共同投入')
    gate=period('event','1975年','1975','1975')
    annual=period('validity','1980年后，起始界为开区间','1980',precision='approximate')
    base=wg.pop('WG_018')
    for suffix,t,label,action,task in [
        ('G',gate,'公社','17座套闸建立启闭制度并过闸收费','water_level_control'),
        ('S',period('unknown','站级规定起始未单列'),'公社机电站','规定站闸操作、收费、养护及到站考核','maintenance'),
        ('A',annual,'水利站','每年签约考核，五定奖赔','multi_objective')]:
        key='WG_018'+suffix
        wg[key]=dict(base,wg_id=key,time=t,actor_label_raw=label,actor_ids=[],actor_category=label,
            actor_identification='category_only',mechanism=action,statement=action,task=task,
            claim_basis='retrospective_account',scope_note='镇志转述，逐站适用性待核',uncertainty_note=None)
    wm['WM_016'].update(time=annual,statement='排灌站经营、维修与年度考核安排')
    rel['REL_D_013'].update(time=annual,wg_ids=['WG_018A'],wm_ids=['WM_016'])
    rel['REL_D_012']['wm_ids']=['WM_011']
    wm['WM_C01_BASE']=dict(wm['WM_C01'],wm_id='WM_C01_BASE',entity_id=area,
        time=obs['OBS_C_001']['time'],statement='1999年末地区总面积746.93公顷',fact_type='spatial_structure',
        assertion_stage='recorded_as_existing',scope_note='工程前地区统计')
    wm['WM_C01'].update(time=period('event','到2000年底','2000','2000'),statement='联并并完成单闸8座、排涝站5座、圩堤15.6公里等')
    obs['OBS_C_001'].update(entity_id=area,scope_entity_ids=[area],associated_fact_ids=['WM_C01_BASE'],population_or_denominator='1999年底地区总面积')
    wg['WG_C02'].update(statement='工程建成后受益村干部组成委员会，统一协调管理',mechanism='设立委员会')
    wg['WG_C02_RULE']=dict(wg['WG_C02'],wg_id='WG_C02_RULE',time=period('unknown','建成后，规则有效期未知'),
        role='regulates',statement='制定闸规、落实人员并确定费用报酬分摊原则',mechanism='运行与分摊规则')
    for label,pct in [('市',50),('县',30),('镇',20)]:
        key='OBS_SHARE_'+str(pct)
        obs[key]=dict(obs['OBS_C_002'],obs_id=key,metric='funding_share',value=pct,unit='percent',
            associated_fact_ids=['WG_C01'],currency=None,price_basis=None,population_or_denominator='OBS_C_002',
            contributor=label,notes='志载投资比例')
    for k in ['WM_C04','WM_C05']:
        wm[k]['entity_id']=city
        wg[k.replace('WM','WG')]['governed_entity_id']=city
    wm['WM_C04']['scope_note']='市级规划范围，具体圩适用待核'
    rel['REL_D_015'].update(link_status='candidate',target_entity_id='ENT_POLD_QP_JIANGPING_PLAN2023',
        scope_note='江平当代分级待查',rationale='2000年借用水闸不能确认2023年类别')
    rel['REL_D_016']['link_status']='explicit'
    wm['WM_C06'].update(time=period('observation','2026年采购现状','2026','2026'),assertion_stage='recorded_as_existing',
        statement='胜浦街道镇区圩8座闸泵站',scope_note='采购文件列示现状')
    wm['WM_LOT']=dict(wm['WM_C06'],wm_id='WM_LOT',entity_id=lot,time=wg['WG_C06']['time'],
        assertion_stage='contracted_pending_execution',statement='B标33处运行养护服务',scope_note='含胜浦8座',fact_type='management_need')
    for k in ('WG_C06','WG_C07'):
        wg[k].update(governed_entity_id=lot,claim_basis='contract_record',scope_note='整标约定，履行待核')
    obs['OBS_C_008'].update(entity_id=lot,scope_entity_ids=[lot],measurement_basis='contract_amount',
                            associated_fact_ids=['WM_LOT','WG_C06','WG_C07'])
    rel['REL_D_011']['wm_ids']=['WM_LOT']
    for i,note in [(20,'行政划入时间阻断下推，1950水力覆盖未知'),(21,'跨期行政与水力范围不可直接比较'),(22,'若人字确为三级则超出导则直接范围，M03待核')]:
        r=rel.pop(f'REL_D_{i:03}')
        key=f'NEG_{i:03}'
        neg[key]=dict(neg_id=key,case_id=wm[r['wm_ids'][0]]['case_id'],proposed_invalid_link=r['relation_id'],
            forbidden_relation_type=r['relation_type'],forbidden_link_status='explicit',evidence_ids=r['evidence_ids'],
            rejection_reason=note,expected_behavior='隔离并保留待查')
    for k,r in rel.items():
        i=int(k[-3:])
        basis,state='recorded_action','reported_action'
        if i in [4,6,7,8]: basis,state='ownership_record','not_applicable'
        if i in [2,3,5,9]: basis='resource_record'
        if i in [12,13]: basis,state='retrospective_account','prescribed'
        if i in [14,15,16,18]: basis,state='formal_rule','prescribed'
        if i in [17,19]: basis,state='analytical_hypothesis','unknown'
        if i==11: basis,state='contract','contracted'
        r.update(relation_basis=[basis],realization_status=state)
    # Reconstruct the original precision from the A transcription, including trailing zeros.
    series=re.findall(r': ([0-9.,]+)',ev['EV_H13']['excerpt'])
    columns={'annual_irrigated_area':0,'irrigation_electricity_per_mu':2,
             'unit_irrigation_water_fee_cost':4,'unit_drainage_operating_cost':5}
    for o in obs.values():
        category=o.pop('ownership_status_ref') or 'not_applicable'
        issue=o.pop('conflict_issue_id')
        raw={'village_collective':'村办','state_owned':'国有' if 'EV_H09' in o['evidence_ids'] else '国营','collective':'集体'}.get(category)
        o.update(ownership_category=category,ownership_raw=raw,conflict_issue_ids=[issue] if issue else [],
                 value_qualifier='exact',value_raw=str(o['value']),price_basis=o['price_basis'] or 'unknown')
        if o['obs_id']=='OBS_C_008': o['value_raw']='13818682.90'
        if 'WM_004' in o['associated_fact_ids']:
            o.update(status_at_observation='unknown',associated_fact_ids=['WM_004'],conflict_issue_ids=['ISS_003'])
        if 'WM_005' in o['associated_fact_ids']:
            o.update(construction_year=o['time']['start'],time=roster,status_at_observation='unknown')
        if o['accounting_unit_id']:
            o['cell_locator']=ev[o['evidence_ids'][0]]['locator']+' / '+o['time']['start']+' / '+entities[o['accounting_unit_id']]['label']+' / '+o['metric']
            if o['metric'] in columns:
                index=columns[o['metric']]
                if entities[o['accounting_unit_id']]['label'].startswith('庙泾'):
                    index+=1 if index<4 else 2
                o['value_raw']=series[index].split(',')[int(o['time']['start'])-1989]
    obs['OBS_XT_COUNT']=dict(obs['OBS_C_006'],obs_id='OBS_XT_COUNT',entity_id=wm['WM_001']['entity_id'],
        associated_fact_ids=['WM_001'],metric='small_polder_count',value=120,value_raw='120',
        value_qualifier='gt',time=wm['WM_001']['time'],measurement_basis='actual_reported',
        scope_entity_ids=[wm['WM_001']['entity_id']],population_or_denominator='全乡5个小乡',
        evidence_ids=['EV_H01'],conflict_issue_ids=[],notes='120多只，取严格下界')
    obs['OBS_XT_COUNT']['status_at_observation']='unknown'
    return d
