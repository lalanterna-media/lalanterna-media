# Pubblica il carosello Lustig su @lalanterna.storie (token iniettato dal proxy su graph.facebook.com)
import json, time, urllib.request, urllib.parse
IG='17841410166724529'; API='https://graph.facebook.com/v21.0'
BASE='https://raw.githubusercontent.com/lalanterna-media/lalanterna-media/claude/project-thread-1q9cqc/post-06-lustig/'
cap=open('/mnt/project-files/post-06-lustig/didascalia-da-copiare.txt').read().strip()
def call(path,data=None,method='POST'):
    url=f'{API}/{path}'
    if method=='GET': url+='?'+urllib.parse.urlencode(data or {}); body=None
    else: body=urllib.parse.urlencode(data).encode()
    r=urllib.request.Request(url,data=body,method=method)
    try: return json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e: raise SystemExit(e.read().decode())
def wait(cid):
    for _ in range(30):
        s=call(cid,{'fields':'status_code'},'GET')['status_code']
        if s=='FINISHED': return
        if s=='ERROR': raise SystemExit('errore '+cid)
        time.sleep(5)
kids=[]
for i in range(1,11):
    c=call(f'{IG}/media',{'image_url':f'{BASE}lustig-{i:02d}.jpg','is_carousel_item':'true'})['id']; wait(c); kids.append(c)
car=call(f'{IG}/media',{'media_type':'CAROUSEL','children':','.join(kids),'caption':cap})['id']; wait(car)
pub=call(f'{IG}/media_publish',{'creation_id':car})['id']
print('PUBBLICATO',pub, call(pub,{'fields':'permalink'},'GET'))
import sys; sys.path.insert(0,'/mnt/project-files/storie')
from pubblica_storia import storia
storia('https://raw.githubusercontent.com/lalanterna-media/lalanterna-media/claude/project-thread-1q9cqc/storie-lustig/storia-lustig-carosello.jpg')
