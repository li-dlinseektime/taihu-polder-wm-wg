import csv
import json
import math
import re
from datetime import date
from migrate import A, B, KEY

SCHEMA = json.loads((B/'schema.json').read_text())
TASKS = 'flood_defense drainage irrigation water_level_control water_exchange water_quality_ecology maintenance navigation_conflict multi_objective other unknown'
ENUM = dict(task=TASKS, secondary_tasks=TASKS, review_status='unreviewed agent_checked rejected',
    document_status='current historical draft superseded unknown',
    epistemic_nature='plan rule contract record budget gazetteer other',
    source_type='gazetteer official_rule plan operation_log table map research other',
    archive_status='original_archived readable_not_archived index_only unavailable',
    medium='text table_cell map image', extraction_method='text visual_transcription OCR',
    quote_check='exact_segments visually_checked partial unchecked mismatch',
    entity_type='polder polder_group facility hydraulic_network project administrative_area actor accounting_unit other',
    assertion_status='explicit inferred_candidate uncertain contradicted',
    fact_type='spatial_structure facility_status engineering_action operational_action management_need event_effect standard_target',
    assertion_stage='recorded_as_existing designed planned as_built operating_reported outcome_reported contracted_pending_execution unknown',
    role='decides regulates funds contributes_labor constructs owns operates maintains coordinates supervises accounts bears_cost other',
    claim_basis='formal_rule recorded_action ownership_record financial_record retrospective_account inferred_candidate contract_record',
    actor_identification='identified category_only unknown', link_status='explicit bounded_scope candidate contradicted',
    relation_basis='formal_rule contract recorded_action resource_record ownership_record retrospective_account analytical_hypothesis other',
    realization_status='prescribed contracted planned reported_action reported_outcome unknown not_applicable',
    measurement_basis='design actual_reported inventory_snapshot expenditure cost charge target unknown contract_amount',
    function_mode='drainage_only irrigation_only combined not_applicable unknown',
    ownership_category='state_owned collective village_collective private_or_market mixed unknown not_applicable',
    status_at_observation='active inactive unknown not_applicable',price_basis='nominal real unknown',
    value_qualifier='exact approximate gt lt')
NULLABLE = set('publication_or_issue_date sha256 uncertainty_note actor_label_raw actor_category joint_action governed_entity_id accounting_unit_id currency converted_value converted_unit conversion_formula ownership_raw value value_raw'.split())
REF = dict(evidence_ids='evidence',source_id='sources',entity_id='entities',governed_entity_id='entities',
           from_entity_ids='entities',to_entity_ids='entities',actor_ids='entities',accounting_unit_id='entities',
           scope_entity_ids='entities',target_entity_id='entities',wm_ids='wm_facts',wg_ids='wg_facts')

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def iso(s):
    require(isinstance(s,str) and re.fullmatch(r'\d{4}(-\d{2}){0,2}',s),'ISO date')
    date.fromisoformat(s+{4:'-01-01',7:'-01',10:''}[len(s)])

def time_check(t):
    require(isinstance(t,dict) and set(t)==set('kind raw start end precision'.split()),'time fields')
    k,p,a,b=t['kind'],t['precision'],t['start'],t['end']
    require(k in ('event','validity','observation','unknown') and isinstance(t['raw'],str),'time kind')
    if k=='unknown':
        require(a is None and b is None and p=='unknown','unknown bounds')
        return
    widths={'year':4,'month':7,'day':10,'season':4,'half_year':4,'approximate':None}
    require(p in widths and a and (b or k=='validity'),'time precision or missing bound')
    for v in [a,b]:
        if v is not None:
            iso(v)
            require(not widths[p] or len(v)==widths[p] or (p=='half_year' and len(v)==7),'time granularity')
    require(b is None or a<=b,'reversed interval')

def check_row(t,r,d):
    if t=='sources':
        h=r.get('sha256')
        if r['archive_status']=='original_archived':
            require(isinstance(h,str) and re.fullmatch('[a-f0-9]{64}',h) and len(set(h))>1,'archive hash')
        else:
            require(h is None,'unarchived hash')
        if r['publication_or_issue_date'] is not None:
            iso(r['publication_or_issue_date'])
    if t=='observations':
        require(not(r.get('value')==0 and r.get('measurement_basis')=='unknown'),'unknown zero')
    for k in REF:
        if k in r and r[k] is not None:
            ids=r[k] if k.endswith('_ids') else [r[k]]
            require(isinstance(ids,list) and all(i in d[REF[k]] for i in ids),'reference '+k)
    require(set(SCHEMA[t])<=r.keys(),'required field')
    for k,v in r.items():
        if v is None and k in NULLABLE:
            continue
        if k=='time':
            time_check(v)
        elif k=='joint_action':
            require(type(v)==bool,k)
        elif k in ['value','converted_value']:
            require(type(v) in (float,int) and math.isfinite(v),k)
        elif k=='aliases':
            require(isinstance(v,list) and all(a.get('name') and a.get('evidence_ids') and
                set(a['evidence_ids'])<=d['evidence'].keys() for a in v),k)
        elif k.endswith('_ids') or k in ['epistemic_nature','secondary_tasks','relation_basis']:
            require(isinstance(v,list) and all(isinstance(i,str) for i in v) and len(v)==len(set(v))
                    and (v or k in ['actor_ids','secondary_tasks','conflict_issue_ids']),k)
        else:
            require(isinstance(v,str) and v.strip(),k)
        if k in ENUM:
            require(all(i in ENUM[k].split() for i in (v if isinstance(v,list) else [v])),'enum '+k)
    if t=='lineage':
        require(r['relation_type'] in 'merges_into splits_into renames_to administrative_transfer hydraulic_membership geographic_overlap project_within facility_serves uncertain_continuity'.split(),'lineage type')
        require(r['relation_type']!='uncertain_continuity' or r['assertion_status']!='explicit','continuity')
    if t=='wg_facts':
        ids=r['actor_ids']
        expected='identified' if ids else 'category_only' if r['actor_category'] else 'unknown'
        require(r['actor_identification']==expected and all(d['entities'][a]['entity_type']=='actor' for a in ids),'actor')
        require(len(ids)<2 or r['joint_action'] is True,'joint action')
        require(r['role']!='owns' or expected!='unknown','unknown ownership')

def check_relation(r,d):
    require(r['relation_type'] in 'task_responsibility resource_support facility_ownership construction_delivery operational_rule coordination response_to_problem other'.split(),'relation type')
    status=r['link_status']
    basis=r['relation_basis']
    state=r['realization_status']
    if 'analytical_hypothesis' in basis:
        require(status=='candidate' and state=='unknown','hypothesis')
    if status=='candidate':
        return
    if status=='explicit':
        require(r['time']['kind']!='unknown' or r['relation_type']=='facility_ownership','unknown time')
    for i in r['evidence_ids']:
        e=d['evidence'][i]
        require(d['sources'][e['source_id']]['archive_status']=='original_archived' and
                e['quote_check'] not in ['mismatch','unchecked'] and e['review_status']!='rejected','weak source')
    if status=='contradicted':
        require(r.get('counterevidence_id') in r['evidence_ids'] and r.get('proposition'),'counterevidence')
    if status=='bounded_scope':
        require(state in ['prescribed','planned'],'bounded execution')
    for m in (d['wm_facts'][i] for i in r['wm_ids']):
        for g in (d['wg_facts'][j] for j in r['wg_ids']):
            for f in [m,g]:
                require(set(f['evidence_ids']).intersection(r['evidence_ids']) and f['review_status']!='rejected','evidence chain')
                a,b=f['time'],r['time']
                if a['start'] and b['start']:
                    require((not a['end'] or b['start']<=a['end']) and (not b['end'] or a['start']<=b['end']),'time overlap')
            if status=='explicit':
                require(g['claim_basis']!='inferred_candidate','candidate fact')
                require(m['entity_id']==g['governed_entity_id'],'scope')
                require('unknown' not in (m['task'],g['task']) and
                        (g['task'] in [m['task'],*m['secondary_tasks']] or 'multi_objective' in (g['task'],m['task'])),'task')
            if g['claim_basis']=='formal_rule' or 'formal_rule' in basis:
                require(state=='prescribed','rule execution')
            if 'contract' in basis or g['claim_basis']=='contract_record':
                require(state=='contracted' and m['assertion_stage']=='contracted_pending_execution'
                        and g['claim_basis']=='contract_record' and 'contract' in basis,'contract execution')
            if g['role']=='owns':
                require(r['relation_type']=='facility_ownership' and state=='not_applicable','ownership')
            if r['relation_type']=='operational_rule':
                require(g['role'] in ['regulates','operates','decides'],'operation role')

def check_obs(o,d,owners,issues):
    unit=o['unit']
    require(unit in SCHEMA['metric_units'].get(o['metric'],[]),'metric unit')
    require(set(o['conflict_issue_ids'])<=issues,'issue')
    require((o['value'] is None)==(o['value_raw'] is None),'raw missing')
    if o['value'] is not None:
        require(float(o['value_raw'])==o['value'],'raw mismatch')
    facts=d['wm_facts']|d['wg_facts']
    for i in o['associated_fact_ids']:
        require(i in facts and set(facts[i]['evidence_ids']).intersection(o['evidence_ids']),'associated fact')
    if o['measurement_basis']=='contract_amount':
        require(all(facts[i]['time']['start']==o['time']['start'] and
                    facts[i]['time']['end']==o['time']['end'] for i in o['associated_fact_ids']),'contract period')
    if o['unit']=='mm_per_day':
        require(o['measurement_basis']=='design','design standard')
    if o['ownership_category'] in ('unknown','not_applicable'):
        require(o['ownership_raw'] is None,'unknown owner label')
    else:
        require(o['ownership_raw'],'missing ownership label')
    if unit in ['10k_cny','cny','cny_per_mu']:
        require(o['currency']=='CNY' and o['price_basis']=='nominal','currency/price')
    if unit=='10k_cny':
        require(o['measurement_basis']=='expenditure','investment basis')
    if unit=='percent':
        total=d['observations'].get(o['population_or_denominator'])
        require(total and total['metric']=='funding_total' and total['entity_id']==o['entity_id'] and 0<=o['value']<=100,'denominator')
    if unit=='cny' or o['measurement_basis']=='contract_amount':
        require(d['entities'][o['entity_id']]['subtype']=='contract_lot' and o['scope_entity_ids']==[o['entity_id']]
                and o['measurement_basis']=='contract_amount' and o['time']['kind']=='validity'
                and all(facts[i].get('governed_entity_id',facts[i].get('entity_id'))==o['entity_id'] for i in o['associated_fact_ids']),'lot scope')
    if o['accounting_unit_id'] or unit=='cny_per_mu':
        acc=d['entities'].get(o['accounting_unit_id'])
        drain=o['metric'] in ('unit_drainage_operating_cost','polder_drainage_area')
        require(acc and acc['entity_type']=='accounting_unit' and acc['subtype']==('polder_drainage_cost_pool' if drain else 'station_irrigation_cost_unit')
            and o['function_mode']==('drainage_only' if drain else 'irrigation_only') and o['time']['kind']=='observation'
            and o.get('cell_locator') and o['scope_entity_ids']==[o['entity_id']],'accounting scope')
        if unit=='cny_per_mu':
            require(o['measurement_basis']=='cost','cost basis')
    if o['ownership_category']!='not_applicable':
        for eid in o['evidence_ids']:
            key=(o['entity_id'],o['time']['start'],o['time']['end'],d['evidence'][eid]['source_id'])
            val=(o['ownership_category'],o['ownership_raw'],o['function_mode'],o['status_at_observation'])
            require(owners.setdefault(key,val)==val,'ownership conflict')

def validate(d):
    seen=set()
    owners={}
    with (A/'issues.csv').open(encoding='utf-8-sig') as f:
        issues={r['issue_id'] for r in csv.DictReader(f)}
    for t,key in KEY.items():
        for i,r in d[t].items():
            try:
                require(r.get(key)==i and i not in seen,'primary key')
                seen.add(i)
                check_row(t,r,d)
                if t=='observations':
                    check_obs(r,d,owners,issues)
                if t=='relations':
                    check_relation(r,d)
            except (KeyError,TypeError,ValueError) as err:
                raise ValueError(f'{t}/{i}: {err}') from err
