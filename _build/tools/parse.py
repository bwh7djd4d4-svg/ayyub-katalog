# Parses channel posts into structured data and an Uzbek voiceover script.
import json,re,sys
ONES=['','bir','ikki','uch','to\'rt','besh','olti','yetti','sakkiz','to\'qqiz']
TENS=['','o\'n','yigirma','o\'ttiz','qirq','ellik','oltmish','yetmish','sakson','to\'qson']
def w(n):
    if n==0: return 'nol'
    p=[]
    if n>=1000: p.append((w(n//1000)+' ming') if n//1000>1 else 'ming'); n%=1000
    if n>=100: p.append((ONES[n//100]+' yuz') if n//100>1 else 'yuz'); n%=100
    if n>=10: p.append(TENS[n//10]); n%=10
    if n: p.append(ONES[n])
    return ' '.join(p)
def model_name(m):
    m=re.sub(r'^IPHONE\s*','',m.strip().upper())
    if m=='AIR': return 'iPhone Air','Ayfon Eyr'
    g=re.match(r'(\d+)\s*(PRO\s*MAX|PROMAX|PRO|PLUS|MINI)?',m)
    num=int(g.group(1)); suf=(g.group(2) or '').replace(' ','')
    s={'PROMAX':'Pro Max','PRO':'Pro','PLUS':'Plus','MINI':'mini','':''}[suf]
    sv={'PROMAX':'Pro Maks','PRO':'Pro','PLUS':'Plus','MINI':'mini','':''}[suf]
    return f'iPhone {num} {s}'.strip(), f'Ayfon {w(num)} {sv}'.strip()
def parse(p):
    t=p['text']; g=lambda e:(re.search(re.escape(e)+r'\s*(.+)',t) or [None,''])[1].strip()
    name,spoken=model_name(g('📲'))
    mem=g('🧠'); bat=g('🔋'); sim=g('🌍'); box=g('📦'); cond=g('🛠')
    price=int(re.sub(r'\D','',g('💵')))
    down=int(re.search(r'\(40%\):\s*(\d+)',t).group(1))
    months={int(a):int(b) for a,b in re.findall(r'(\d)\s*ой\s*-\s*(\d+)\$',t)}
    phones=re.findall(r'📞\s*([+\d ]+)',t)
    batp=int(re.match(r'(\d+)',bat).group(1))
    cyc=re.search(r'(\d+)\s*цикл',bat)
    new=cond.lower().startswith('нов')
    d=dict(id=p['id'].split('/')[1],name=name,mem=mem,bat=batp,cycles=int(cyc.group(1)) if cyc else None,
           sim=sim.replace('без имейка','').strip(),box=box.lower().startswith('ест'),new=new,
           price=price,down=down,months=months,phones=[x.strip() for x in phones])
    gb=int(re.sub(r'\D','',mem))
    memw=('bir terabayt' if gb==1024 else w(gb)+' gigabayt')
    cs='yangi' if new else 'ishlatilgan'
    d['vo']=(f"{spoken}, {memw}, {cs}. Batareya {w(batp)} foiz. "
             f"Narxi {w(price)} dollar! Muddatli to'lov ham bor — boshlang'ich to'lov qirq foiz bilan! "
             f"AYYUB TECHNO SALE — hoziroq yozing!")
    return d
if __name__=='__main__':
    posts=json.load(open(sys.argv[1]))
    out=[parse(p) for p in posts]
    try: old={d['id']:d for d in json.load(open(sys.argv[2]))}
    except Exception: old={}
    for d in out: old[d['id']]=d
    json.dump(sorted(old.values(),key=lambda d:int(d['id'])),open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
    for o in out: print(o['id'],o['name'],o['mem'],o['bat'],o['price'],o['months'].get(8),'|',o['vo'])
