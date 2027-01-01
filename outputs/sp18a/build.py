"""Run from repo root. No raw files or network needed for regeneration."""
import csv, re, json, hashlib, sys
from pathlib import Path
from collections import Counter

here = Path(__file__).resolve().parent
def read(p):
    return Path(p).read_text(encoding='utf-8-sig')

def rows(p):
    with Path(p).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

s = read('docs/MANUSCRIPT_v5.1_EN.md')
body, refs = s.split('## References')
b = read('docs/MANUSCRIPT_v5.1_BILINGUAL.md')
en=dict(re.findall(r'EN \| B(\d+)\]\*\* (.*)',b))
zh=dict(re.findall(r'ZH \| B(\d+)\]\*\* (.*)',b))
def split(x):
 return re.split(r'(?<!et al\.)(?<!Fig\.)(?<!Figs\.)(?<!No\.)(?<!Art\.)(?<!p\.)(?<!pp\.)(?<!e\.g\.)(?<!i\.e\.)(?<!vs\.)(?<!\d\.\d\.)(?<![A-Z]\.)(?<=\.) (?=[A-Z*“"(\x60])',x)

def digest(x):
    return hashlib.sha256(x.encode()).hexdigest()

tables = {}
for i, n in [('017',6), ('068',5)]:
    for lang in ('English Table','中文对照表'):
        part = b.split(f'#### {lang} (B{i})')[1].strip()
        table = re.findall(r'^\|.*',part.split('\n\n')[0],re.M)[2:]
        assert len(table)==n
        tables[i,lang]=table
    en[i] = '\n'.join(tables[i,'English Table'])
    zh[i] = '\n'.join(tables[i,'中文对照表'])

bib = {str(k):x[2:] for k,x in enumerate([x for x in refs.splitlines() if x.startswith('- ')],1)}
lock = {i:digest(en[i]+'\n'+zh[i]) for i in sorted(en)}
lock.update(EN=digest(s), References=digest(refs))
path=here/'baseline.json'
if '--accept-reviewed' in sys.argv:
    path.write_text(json.dumps(lock,indent=2)+'\n',encoding='utf8')
old=json.loads(read(path))
if old!=lock:
    sys.exit('Review map and bibliographic keys before --accept-reviewed: '+str(sorted(i for i in old.keys()|lock.keys() if lock.get(i)!=old.get(i))))
assert len(bib)==73 and all(x in body for x in en.values())
supp={r['source_id']:r for r in rows(next(Path('outputs/sp17d/supplementary').glob('Table_S1*csv')))}
registry={r['source_id']:r for r in rows('data/registry/index.csv')}
prior={r['doi_or_isbn'].lower():r for r in rows('outputs/sp10c/core_literature_verification_catalog.csv')}
bib['H05']=supp['H05']['title']
sources=dict(t.split(':') for t in """1:M11_BAIHE_2026 5:EXT_CUI_SUN_2022 12:EXT_GAO_2004 24:EXT_LIU_2023
40:H00-01 41:H00-02 45:M05 46:M04 47:V01,V02 48:H00-04 49:LAW_2011_604 50:X04 51:X03 52:H00-03
62:M10 63:C1_2022 64:M12 66:X01,X02 67:M00-02 H05:H05""".split())
files={
'5':'吴江长三角生态绿色一体化发展示范区圩区工程管理思考_崔昊杰.pdf',
'24':'太湖流域圩区治理现状调查与思考_刘克强.pdf',
'32':'Nolf et al 2021_Delta Management in Evolution_YRD vs. RMS delta.pdf',
'59':'The water heritage of China  the polders of Tai Lake Basin as continuing landscape.pdf',
'71':'圩区建设与生态、社会效应——20世纪50-70年代太湖流域联圩并圩的考察_张根福.pdf',
'72':'苏浙边界的水利纠纷与政府运作——以20世纪50-60年代吴江县联圩引起的省际纠纷为例_张根福.pdf'}
def key(r):
    return 'R'+r.zfill(3) if r.isdigit() else 'SUP-H05'

master={}
for r,entry in bib.items():
    ids=sources.get(r,'').split(',') if r in sources else []
    texts=[entry]+[supp[a]['public_locator_or_archive_note']+' '+registry.get(a,{}).get('source','') for a in ids]
    codes={'19':'2016-156 2018-292','20':'2022-517 2022-518'}
    texts.extend('https://zoek.officielebekendmakingen.nl/stb-'+n+'.html' for n in codes.get(r,'').split())
    if r=='49':
        texts.append('https://www.mee.gov.cn/zcwj/gwywj/202001/t20200115_759483.shtml')
    urls=list(dict.fromkeys(x.rstrip('.,;)') for t in texts for x in re.findall(r'https?://[A-Za-z0-9./_?=&%:+~-]+',t) if 'drive.google' not in x))
    dois={x.split('doi.org/')[1].lower() for x in urls if 'doi.org/' in x}
    assert len(dois)<=1 and all(re.fullmatch(r'10\.\d{4,9}/.+',d) for d in dois), (r,dois)
    doi=next(iter(dois),'')
    cat=prior.get(doi,{}) if doi else {}
    year=re.search(r'\((\d{4})\)',entry)
    assert year or r=='H05',r
    master[r]=dict(reference_id=key(r),year=year[1] if year else '2025',bibliography=entry,
        doi=doi,links=' '.join(urls),source_id=','.join(ids),
        file_hint='reference/'+files[r] if r in files else ' | '.join(registry.get(a,{}).get('archive_filename','') for a in ids).strip(' |'),
        prior_check=' '.join(cat.get(k,'') for k in ('lit_id','bib_verification_status','content_access_status')).strip(),
        notes=' | '.join(supp[a]['verification_and_scope_notes'] for a in ids))
assert len(set(bib.values()))==len(bib)
assert all(n==1 for n in Counter(m['doi'] for m in master.values() if m['doi']).values())

checks={}
for line in read(here/'checks.txt').splitlines():
    pos,r,grade,loc,note=line.split(' ',4)
    checks[pos,r]=(grade,loc,note)
for pos in ('68.4','73.2'):
    for r,val in {
        '50':('P','X04·维修工程量段','原文60%为维修工程量进度，非设施完成比例。'),
        '51':('P','S1·X03合同公告','签约在2026年，服务期2027–28；金额及33处明细待对附件。'),
        '63':('P','C1_2022·4、预降圩内水位','各村按警报、指令和当地情况预降，未单指村干部。'),
        '67':('P','S1·预算绩效p.8','111.10百万元为六圩预算目标，非已支出。')
    }.items():
        checks[pos,r]=val
risk={
19:'档案平台与两志编委会不同，按志名消歧。',32:'跨页承接及历史因果解释须另核。',34:'受灾与淹没、灾情与转型解释分开。',
35:'暂时解决与永久解决有别；另核1985后污染、部门协调依据。',41:'青浦数字跨句，勿转借七县市来源。',
43:'82%照录；相邻未引水面句回查p.21；模型非实测。',44:'市域与流域单元不同，分项与总计差0.1。',49:'裸页码按B046青浦2006版回指。',
50:'跨段回指；全县与项目口径分开。',55:'镇级启排不能落到单一圩。',56:'未见记载不证明未发生。',63:'513/511亩异文；江平另见B050。',
68:'同一行含多种性质的证据，合同年与服务年须区分。',69:'法定权限范围逐条复核。',70:'2025报道只证座谈；改革与裸页码应回指崔、孙。运西拼写请核。',
72:'预案非实绩，注意8/9圩清单差异及不同触发水体。',73:'采购、进度、预案与目标分列。',77:'区域框架仅在Nolf核实；理论引文不证明泵站数字。',
79:'装机不等于运行；指南不证明权属。',84:'具体披露方案是作者推论。',87:'2014年资料与21家机构的统计时点需核，融资另查。',88:'Bkl第5.37条与母法需分开查。',89:'法规席位变化及生效年须查公报。',91:'仅题名提及，不计正式引文。',
99:'各地数字另回B041，面积份额用原报值。',102:'预案触发值不等于执行日志。'}
focus={'71':'并圩影响','72':'省界纠纷','32':'区域框架','59':'景观演变','5':'吴江管理','62':'运西座谈','45':'指南适用与建议','46':'规划口径','50':'维修进度','51':'采购合同','63':'预降要求','64':'工作报告','67':'预算目标','12':'省界七县市','24':'流域调查与模拟','40':'青浦1986版','41':'青浦2006版','47':'胜浦','48':'松江','52':'周市','66':'斜塘','49':'条例权限','1':'白鹤预案','20':'席位修法','7':'居民倡议'}
focus.update({'15':'城市洪灾风险','37':'治理背景','69':'制度适配','35':'多中心治理','29':'水文与行政边界','30':'尺度转换','10':'跨尺度制度','8':'适配问题','9':'适配识别','55':'行政协调','44':'综合管理原则','3':'实施争议','14':'实践边界','39':'土地利用','53':'三角洲计划','43':'跨部门项目','31':'空间规划','70':'适应性管理'})
out=[]
used=set()
for line in read(here/'map.txt').splitlines():
    pos,groups,func,claim=line.split(' ',3)
    num,j=map(int,pos.split('.'))
    i=str(num).zfill(3)
    tab=num in (17,68)
    eng=en[i].splitlines() if tab else split(en[i])
    ch=zh[i].splitlines() if tab else re.findall('.+?(?:。|$)',zh[i])
    z={'31.4':3,'31.5':4,'55.2':1,'55.3':2,'56.3':2,'77.5':3}.get(pos,j)
    title=99<=num<=102 and j==1
    a,c=(' '.join(eng[:2]),''.join(ch[:2])) if title else (eng[j],ch[z])
    start=body.index(en[i])
    section=re.findall('^#+ (.*)',body[:start],re.M)[-1]
    unit=f"B{i}-{'T' if tab else 'S'}{j+1:02}"
    for g,group in enumerate(groups.split('/'),1):
        for r in group.split(','):
            m=master[r]
            peers=[key(x) for x in group.split(',') if x!=r]
            grade,loc,note=checks.get((pos,r),('U','待定位','-'))
            used.add((pos,r))
            if num in (17,19) and m['source_id']:
                grade,loc,note='P','S1·'+m['source_id'],'S1目录对应资料身份；未连带核验该行全部分析。'
            if pos=='55.2' and g==2:
                loc='p.231'
            if pos=='72.1':
                loc=['§5.6.1','§5.6.2','§5.1.3','§7.2.2'][g-1]
                claim=['预警','解除','指挥','预算'][g-1]
            if pos=='87.0':
                claim=['水务机构数量及边界','市政规划协调'][g-1]
            if pos=='89.1':
                claim=['多方参与','风险意识','居民倡议','席位改革'][g-1]
            warning=risk.get(num,'')
            if pos in ('19.1','77.5','89.2','99.3'):
                warning=''
            if pos=='77.5':
                warning='理论引文不证明泵站数字。'
            if pos=='35.3' and r=='71':
                warning='以1950–70年代为中心，未确认1985后污染与部门协调判断。'
            if pos=='70.2':
                warning+=' 2020与1275次应查R005。'
            if r=='20':
                warning='R020法案题名与公报不符；2022年12月17日施行，区别于选举年。'
            if r=='19':
                warning='2016母法与2018年Bkl合列；具体义务在后者。'
            if pos=='37.1' and r=='42':
                warning='2015年出版，不能据此直接证成2016年全国推广。'
            if pos=='87.0' and g==2:
                warning='边界协同与机构数量分开核对。'
            if pos=='87.1':
                warning='税收、基金用途及共同出资比例应分项核对。'
            if pos=='68.4' and r=='51':
                warning+=' 2027–28为服务期，R051出版年为2026。'
            if pos=='68.1' and r=='62':
                warning='座谈只能证明协商，不能证明制度改革已实施。'
            if pos=='72.2' and r=='1':
                warning+=' §4.4.2承接前述白鹤预案。'
            if pos=='35.2' and r=='72':
                warning='resolved较原文“暂时解决”更强，39.96%为初算。'
            if num==69:
                warning='第45条为圩外水域，非泛指河湖；区分方案编制、审批与指令。'
            kind='表行' if tab else '图注' if num>=99 else '正文'
            if pos in ('32.2','48.0','49.1','49.2','49.3','49.4','50.1','50.2','61.0','70.3','72.1','72.3','100.2') or (pos=='55.2' and g==2):
                kind+='·承接'
            if r=='H05':
                kind='题名线索'
            if kind in ('正文','图注'):
                assert m['year'] in a, (pos,r)
                author=m['bibliography'].split(',')[0].split('.')[0].split(' [')[0]
                alias={'40':'Qingpu County','41':'Qingpu Water','47':'Shengpu','48':'Songjiang','49':'State Council','50':'SIP','51':'SIP','66':'Xietang','63':'Xibei','67':'Xiuzhou','45':'Shanghai','1':'Baihe'}
                if not (pos=='72.2' and r=='1'):
                    assert alias.get(r,author) in a, (pos,r)
            out.append(dict(occurrence_id=f"{unit}-G{g:02}-{key(r)}",reference_id=key(r),block='B'+i,
                section=section,kind=kind,line=body[:start].count('\n')+1+(j if tab else 0),
                function=func,intent=claim+(' · '+focus[r] if r in focus and (peers or '/' in groups) else ''),
                status={'D':'直接核验','P':'部分核验','U':'待核验'}[grade],priority='高' if warning else '常规',
                support=note if note!='-' else '尚未确认原文对该主张的支持。',locator=loc,
                issue=warning,co_cited=', '.join(peers),english=a,chinese=c,
                **{k:m[k] for k in ('source_id','file_hint','doi','links')},
                locator_basis=('原件' if grade=='D' else '稿内提示或待查' if grade=='U' else '继承记录/稿内提示' if 'S1' in loc or 'S2' in loc or 'S4' in loc or r in ('1','40','41','48','52','51','67','45','46','12') else '原件局部')))
assert checks.keys()<=used, checks.keys()-used
assert len({x['occurrence_id'] for x in out})==len(out)
for m in master.values():
    hits=[x for x in out if x['reference_id']==m['reference_id']]
    m.update(count=len(hits),blocks=' '.join(dict.fromkeys(x['block'] for x in hits)),
             occurrences=' '.join(x['occurrence_id'] for x in hits))
    assert hits,m
for i,t in en.items():
    if i not in ('017','068'):
        for j,x in enumerate(split(t)):
            if re.search(r'\([^()]*(?:, (?:19|20)\d\d|pp?\. |§)|\((?:19|20)\d\d\)',x) and (int(i),j) not in {(int(k.split('.')[0]),int(k.split('.')[1])) for k,_ in used}:
                assert (i,j)==('078',2), (i,j,x)  # place/year examples

data={'references':list(master.values()),'citations':out}
for name,table in zip(('reference_master','citation_occurrences'),data.values()):
    with (here/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)
template=read(here/'reader.html.in')
(here/'citation_reading_companion.html').write_text(template.replace('@@DATA@@',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')),encoding='utf8')
formal=[x for x in out if x['reference_id']!='SUP-H05']
print(len(formal),len(set(x['block'] for x in formal)),len(set(x['occurrence_id'].rsplit('-',1)[0] for x in formal)),
      Counter(x['status'] for x in formal),Counter(x['kind'] for x in formal),Counter(x['priority'] for x in formal))
