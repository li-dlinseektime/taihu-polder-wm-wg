"""Regression checks for frozen v5.1 exports. Run after workbook.mjs."""
import csv
import json
import re
import zipfile
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as ET

p = Path(__file__).resolve().parent
html = (p/'citation_reading_companion.html').read_text(encoding='utf8')
data = json.loads(html.split('id="data">')[1].split('</script>')[0])
assert not re.search(r'<(?:script|img|link)\b[^>]*(?:src|href)=', html)
for key, filename in [('references','reference_master'),('citations','citation_occurrences')]:
    with (p/(filename+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.DictReader(f)) == [{k:str(v) for k,v in r.items()} for r in data[key]]

refs = {r['reference_id']:r for r in data['references']}
rows = data['citations']
assert len(refs)==74 and len(rows)==242
for k,m in refs.items():
    hits=[x['occurrence_id'] for x in rows if x['reference_id']==k]
    assert hits==m['occurrences'].split() and len(hits)==m['count']
for x in rows:
    assert x['english'] and x['chinese'] and x['reference_id'] in refs
    group=x['occurrence_id'].rsplit('-',1)[0]
    assert x['co_cited']==', '.join(y['reference_id'] for y in rows
        if y['occurrence_id'].rsplit('-',1)[0]==group and x!=y)
    if x['status']=='直接核验':
        assert x['locator_basis']=='原件' and x['locator']!='待定位'
    if x['status']=='待核验':
        assert x['support'].startswith('尚未确认')
formal=[x for x in rows if x['reference_id']!='SUP-H05']
assert Counter(x['status'] for x in formal)=={'直接核验':15,'部分核验':95,'待核验':131}
assert len({x['occurrence_id'].rsplit('-',1)[0] for x in formal})==160
assert len({x['occurrence_id'].split('-G')[0] for x in formal})==112
assert not re.search(r'(?i)drive\.google\.com|\b[A-Z]:[\\/]|github_pat_|ghp_|file://',json.dumps(data,ensure_ascii=False))
with zipfile.ZipFile(p/'citation_audit.xlsx') as z:
    assert z.testzip() is None
    for i,n in enumerate((6,242,242,74),1):
        tree=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
        assert len(tree.findall('.//{*}row'))==n+1
        assert not tree.findall('.//{*}f')
        assert not tree.findall('.//{*}c[@t="e"]')
print('CSV / HTML identical; workbook and reverse links OK')
