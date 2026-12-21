import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
from pathlib import Path
import csv,json,collections
g=collections.defaultdict(lambda:[0]*11)
for r in csv.DictReader(open('../sql/local/fact_orders.csv',encoding='utf8')):
    key=(r['month'],r['destination'],((r['origin']+' to '+r['destination']) if r['sellers']=='1' and r['origin'] else '')+'|'+{'On time':'0','1-6 days late':'1','7+ days late':'2'}.get(r['delivery_group'],'3'))
    a=g[key];a[0]+=1
    if r['status']=='delivered':a[1]+=int(r['goods_cents'] or 0)
    if r['delay_days']:
        a[2]+=1;a[3]+=int(r['delay_days'])>0;a[4]+=int(r['delay_days'])>=7;a[5]+=int(r['delivery_days'])
        if r['review_score']:
            score=int(r['review_score']);a[6]+=1;a[7]+=score;a[8]+=score<=2
            if r['review_answer_timestamp']>=r['receipt_timestamp']:a[9]+=1;a[10]+=score<=2
data=[list(k)+a for k,a in sorted(g.items())]
totals=[sum(r[i] for r in data) for i in range(3,14)]
assert totals[:5]==[99441,1322149811,96470,6534,3345]
assert sum(r[7] for r in data if r[2].startswith('SP to RJ|'))==761
assert sum(r[5] for r in data if not r[2].startswith('|'))==95195
assert sum(r[12] for r in data if r[2].endswith('|2'))==125
print(len(data),totals)
html=Path('preview_template.html').read_text(encoding='utf8').replace("DATAJSON",json.dumps(data,separators=(',',':')))
Path('Dashboard.html').write_text(html,encoding='utf8')
