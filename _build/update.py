"""Daily update: fetch new phone posts from the Telegram channel, refresh data, rebuild index.html.
Run from anywhere: python3 -I _build/update.py"""
import json, os, shutil, subprocess, sys, html
import re
SOLD_WORDS = ('sotildi', 'sotilgan', 'продан', 'sold')

def detect_sold(ids):
    """A phone counts as sold if its post was deleted from the channel, or its text now says sold.
    Returns an empty set if the channel could not be read, so a network error never hides phones."""
    want = min(int(i) for i in ids) if ids else 0
    seen, texts, before = set(), {}, None
    for _ in range(15):
        url = 'https://t.me/s/ayyubtechnosale' + (f'?before={before}' if before else '')
        s = subprocess.run(['curl', '-sS', '--max-time', '30', '-A', 'Mozilla/5.0', url],
                           capture_output=True, text=True).stdout
        page = {}
        for p in re.split(r'<div class="tgme_widget_message_wrap', s)[1:]:
            m = re.search(r'data-post="[^/]+/(\d+)"', p)
            if m:
                t = re.search(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>', p, re.S)
                page[int(m.group(1))] = html.unescape(re.sub(r'<[^>]+>', ' ', t.group(1))).lower() if t else ''
        if not page:
            return set()
        seen |= set(page); texts.update(page)
        if min(page) <= want:
            break
        before = min(page)
    else:
        return set()
    lo = min(seen)
    gone = {i for i in ids if int(i) >= lo and int(i) not in seen}
    marked = {i for i in ids if any(w in texts.get(int(i), '') for w in SOLD_WORDS)}
    return gone | marked

B = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(B)
os.makedirs(os.path.join(B, 'img'), exist_ok=True)
subprocess.run([sys.executable, '-I', 'tools/check_new.py'], cwd=B, check=True)
new = json.load(open(os.path.join(B, 'raw/new_posts.json')))
if new:
    posts = json.load(open(os.path.join(B, 'raw/posts.json'))); ids = {p['id'] for p in posts}
    posts += [p for p in new if p['id'] not in ids]
    json.dump(posts, open(os.path.join(B, 'raw/posts.json'), 'w'), ensure_ascii=False, indent=1)
    subprocess.run([sys.executable, '-I', 'tools/parse.py', 'raw/posts.json', 'data.json'], cwd=B, check=True, capture_output=True)
    last = max(int(p['id'].split('/')[-1]) for p in posts)
    open(os.path.join(B, 'state/last_id.txt'), 'w').write(str(last))
for f in os.listdir(os.path.join(B, 'img')):
    shutil.move(os.path.join(B, 'img', f), os.path.join(R, 'img', f))
data = json.load(open(os.path.join(B, 'data.json')))
sf = os.path.join(B, 'sotilgan.txt')
sold = set(open(sf).read().split()) if os.path.exists(sf) else set()
auto = detect_sold([d['id'] for d in data])
if auto - sold:
    print('sotilgan deb topildi:', sorted(auto - sold))
    sold |= auto
    open(sf, 'w').write('\n'.join(sorted(sold, key=int)) + '\n')
data = [d for d in data if d['id'] not in sold]
keys = ('id', 'name', 'mem', 'bat', 'cycles', 'sim', 'box', 'new', 'price', 'down', 'months')
items = [{k: d.get(k) for k in keys} for d in sorted(data, key=lambda d: -int(d['id']))
         if os.path.exists(os.path.join(R, 'img', f"{d['id']}.jpg"))]
phones = data[-1]['phones'] if data else []
tpl = open(os.path.join(B, 'template.html'), encoding='utf-8').read()
page = (tpl.replace('/*DATA*/[]', json.dumps(items, ensure_ascii=False))
           .replace('<!--PHONES-->', ''.join(f'<a class="ph" href="tel:{p.replace(" ", "")}">{html.escape(p)}</a>' for p in phones)))
open(os.path.join(R, 'index.html'), 'w', encoding='utf-8').write(page)
print('catalog:', len(items), 'phones; new posts:', [p['id'] for p in new])
