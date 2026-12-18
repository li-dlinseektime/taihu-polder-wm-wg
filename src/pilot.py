"""Run from repository root. Never write to TAIHU_RAW."""
import csv, os, re, hashlib
from pathlib import Path
from decimal import Decimal as D
from lxml import html

def read(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def save(path,header,rows):
    with open(path+'.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

def blocks(raw):
    doc=html.fromstring(raw.decode('utf8'))
    return {j:'|'.join(''.join(x.text_content().split()) for x in (el.xpath('./td|./th') or [el]))
            for j,el in enumerate(doc.xpath('//p[not(ancestor::tr)]|//tr'),1)}

def check(rows,objects,sources):
    ids=set()
    seen=set()
    dates={}
    for r in rows:
        eid,obj,phase,task,src,loc,time,quote=r[:8]
        key=(obj,phase,task)
        if not all([eid,obj,phase,task,loc,quote]) or obj not in objects or src not in sources:
            raise ValueError(eid+' reference')
        fact=(eid[0],obj,task,src,loc,quote,r[12])
        if eid in ids or fact in seen:
            raise ValueError(eid+' duplicate')
        ids.add(eid)
        seen.add(fact)
        years=list(map(int,re.findall('[0-9]{4}',time)))
        if years!=sorted(years) or dates.setdefault(phase,time)!=time or (years and max(years)>int(r[11][:4])):
            raise ValueError(eid+' date')
    return [[*k,*[' '.join(r[0] for r in rows if tuple(r[1:4])==k and r[0][0]==p) for p in 'MG']]
            for k in sorted({tuple(r[1:4]) for r in rows})]

def main():
    root=Path(os.environ['TAIHU_RAW'])
    docs={}
    audit=[]
    index=read('data/registry/index.csv')
    if len(set(r['source_id'] for r in index))!=len(index): raise ValueError('registry')
    for r in index:
        s=r['source_id']
        raw=(root/r['folder']/r['archive_filename']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=r['sha256']: raise ValueError(s)
        if s in ('X01','X02','V01','V02'):
            docs[s]=blocks(raw)
        audit.append([s,'SHA256_OK','parsed' if s in docs else 'hash_only'])
    objects={r['object_id'] for r in read('data/entities/objects.csv')}
    rows=[]
    for a in read('data/validation/seeds.csv'):
        eid,obj,phase,time,kind,task,s,j,sec,start,end,actor,claim,value,unit=a.values()
        q=docs[s][int(j)]
        if start:
            i=q.index(start)
            q=q[i:q.index(end,i)+len(end)]
        if value and value not in q and not (eid=="M09" and value=="4" and "四只" in q): raise ValueError(eid+' value')
        rows.append([eid,obj,phase,task,s,sec+'#B'+j,time,q,'AI_pending','unreviewed',kind,
                     '2021-02-03' if s[0]=='X' else '2021-02-04',actor,claim,value,unit,s[0]])
    v=docs['V01']
    stations=[]
    for j in range(71,79):
        st=v[j].split('|')
        if j==71:
            assert st.pop(0)=='胜西联圩'
        assert len(st)==10 and v[79].startswith('翻身联圩')
        stations.append(st)
        rows.append(['M'+str(j),'V1','V99','排灌','V01','表2-3-2#B'+str(j),'1999',v[j],
                     'AI_pending','unreviewed','统计','2021-02-04',st[0],st[7],st[3],'千瓦','V'])
    matches=check(rows,objects,docs)
    lines=[]
    for a,b,t,rel,s,j,note in [
        ('S0','S1','1963','合并','X01',10,'小圩无逐一名册'),
        ('S1','SA','1977','地域候选','X02',306,'另参X01 B20与46及X02 B301，非同界'),
        ('V0','V4','1975-1976','组级重构','V01',27,'参B20及V02 B258，逐圩对应未知'),
        ('V4','V1','1975年底','成员','V01',27,'形成时点待核'),
        ('V1','VN','1976','北部子项目','V01',42,'不继承全圩分母')]:
        assert {a,b}<=objects
        lines.append([a,b,t,rel,s,'B'+str(j),docs[s][j].split('按照')[0],note,'AI_pending','unreviewed'])
    finance=[r for r in rows if r[15]=='万元']
    total=sum(D(r[14]) for r in finance)
    assert total==D('35.66') and len(finance)==4
    save('outputs/funding','id actor amount_wan share_pct',[[r[0],r[12],r[14],round(D(r[14])*100/total,2)] for r in finance])
    save('outputs/stations','station place built kW m3_s mu investment_wan function nature remarks evidence_id',
         [st+['M'+str(i)] for i,st in enumerate(stations,71)])
    q=docs['X02'][306].split('圩堤')[0]
    def add(pattern):
        nums=re.findall(pattern,q)
        assert len(nums)==5
        return sum(map(D,nums))
    save('data/validation/reconcile','detail metric computed reference reported',[
        ['X02:B306','五河米',add(r'([\d.]+)米'),'X01:B46',6840],
        ['X02:B306','五河工日',add(r'工日(\d+)个'),'X01:B46',85072],
        ['X02:B306','五河方',add(r'土方([\d.]+)方'),'X01:B46',122500],
        ['V01:B71-78','kW',sum(int(st[3]) for st in stations),'V01:B38',511],
        ['V01:B71-78','m3/s',sum(D(st[4]) for st in stations),'V01:B38',10.04]])
    for p,name,role in [('M','wm','facility'),('G','wg','actor')]:
        save('data/evidence/'+name+'_evidence','evidence_id object_id phase_id task_id source_id source_locator observation_time original_text verification_status human_status kind web_date '+role+' claim value unit source_family',[r for r in rows if r[0][0]==p])
    save('data/entities/object_lineage','from_id to_id time relation source_id locator original_text limit verification_status human_status',lines)
    save('data/validation/files','source_id integrity use',audit)
    save('outputs/matches','object_id phase_id task_id wm wg',matches)
    print(len(rows),'rows',len(audit),'hashes',sum(bool(m[3] and m[4]) for m in matches),'paired groups')

if __name__=='__main__':
    main()

