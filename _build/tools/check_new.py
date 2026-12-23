# Fetches the channel and lists posts newer than state/last_id.txt; writes new posts to raw/new_posts.json.
import json,re,html,subprocess,sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
last=int(open('state/last_id.txt').read().strip())
s=subprocess.run(['curl','-sS','--max-time','30','-A','Mozilla/5.0','https://t.me/s/ayyubtechnosale'],capture_output=True,text=True).stdout
out=[]
for p in re.split(r'<div class="tgme_widget_message_wrap',s)[1:]:
    pid=re.search(r'data-post="[^/]+/(\d+)"',p)
    if not pid or int(pid.group(1))<=last: continue
    imgs=re.findall(r"tgme_widget_message_photo_wrap[^>]*background-image:url\('([^']+)'\)",p)
    t=re.search(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>',p,re.S)
    txt=re.sub(r'<[^>]+>','',html.unescape(re.sub(r'<br/?>','\n',t.group(1)))) if t else ''
    if not imgs or '💵' not in txt: continue   # only phone listings with a photo
    out.append(dict(id='ayyubtechnosale/'+pid.group(1),imgs=imgs,text=txt))
json.dump(out,open('raw/new_posts.json','w'),ensure_ascii=False,indent=1)
for o in out:
    n=o['id'].split('/')[1]; subprocess.run(['curl','-sS','--max-time','30','-o',f'img/{n}.jpg',o['imgs'][0]])
print('new posts:',[o['id'].split('/')[1] for o in out])
