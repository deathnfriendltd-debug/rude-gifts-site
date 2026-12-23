import json,sys,os,re; sys.path.insert(0,'.')
from multiprocessing import Pool
from mkpin import pinA,pinB,R
from style import pinC,pinD
exec(open('/home/claude/rude-gifts-site/build.py').read().split('CAT_NAMES')[0].split('def slug')[1].join(['def slug','']) if False else '')
def slug(s):
    s=s.lower().replace("&","and").replace("*","u").replace("'","")
    return re.sub(r"[^a-z0-9]+","-",s).strip("-")[:70]
D=[d for d in json.load(open(R+'designs.json')) if d.get('c')!='adult']
seen={}
for d in D:
    s=slug(d['t']); 
    if s in seen: seen[s]+=1; s=f"{s}-{seen[s]}"
    else: seen[s]=1
    d['s']=s
XM=re.compile(r'christmas|santa|festive|twinkly|merry',re.I)
def job(a):
    i,d=a
    if XM.search(d['t']+' '+d['a']): return None
    o=f'out/{d["s"]}'; os.makedirs(o,exist_ok=True)
    m=i%2==0
    (pinA if m else pinB)(d,f'{o}/{d["s"]}-1.jpg')
    pinC(d,f'{o}/{d["s"]}-2.jpg','art' if m else 'mock',i)
    pinD(d,f'{o}/{d["s"]}-3.jpg','mock' if m else 'art')
    return d['s']
if __name__=='__main__':
    with Pool(4) as p: r=p.map(job,list(enumerate(D)))
    json.dump([x for x in r if x],open('done.json','w'))
    print(len([x for x in r if x]),'shirts')
