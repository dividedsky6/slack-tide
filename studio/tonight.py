"""Records one night and puts it on the shelf.
  pip install kokoro-onnx openvino scipy      (ffmpeg is needed too)
  python3 studio/tonight.py scores record.json     record.json = {"date":"2026-12-31","games":[...],"src":[...]}
  python3 studio/tonight.py market record.json     record.json = {"date":"2026-12-31","spx":{"c":..,"p":..,"y":..},"dow":..,"ndq":..,"rut":..}
It adds the night to p/<talk>/ in all four voices, takes down whatever is a week old or more,
updates the sizes in index.html, and writes one voice's copy for the Slack Tide page in Claude as slack-tide-db/*.json in the current folder
(each file is one database document: save it at tape/<file name without .json>, the numbered pieces first and the head last)."""
import sys,os,json,re,hashlib,subprocess,base64,datetime,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE)
talk,rec=sys.argv[1],json.load(open(sys.argv[2]));rec=rec.get('data',rec)
import news
title,items,date=news.scores(rec) if talk=='scores' else news.mday(rec)
from voice import say,loosen,VO,SR
K=1.25 if talk=='scores' else 1.3
def cap(t):
  t=re.sub(r'\b([A-Z])((?: [A-Z]\b)+)',lambda m:m.group(0).replace(' ',''),t);return t.replace('The S and P five hundred','The S&P 500').replace('Russell two thousand','Russell 2000').replace('You Conn','UConn').replace('Relia Quest','ReliaQuest')
names=[v for v in('bf_emma','bf_isabella','bm_george','bm_lewis') if os.path.exists(f'{ROOT}/p/{talk}/{v}.json')];tonight=names[datetime.date.fromisoformat(date).toordinal()%len(names)]
for v in names:
  m=f'{ROOT}/p/{talk}/{v}.json'
  bits=[np.zeros(SR//2,np.float32)];n=SR//2;c=[]
  for x in items:
    a=loosen(say(x[1],v),K);z=np.zeros(int(x[2]*1.3*SR),np.float32);c.append([round(n/SR,2),cap(x[1])]);bits+=[a,z];n+=len(a)+len(z)
  mp3=subprocess.run(['ffmpeg','-loglevel','error','-f','s16le','-ar','24000','-ac','1','-i','-','-c:a','libmp3lame','-b:a','32k','-compression_level','0','-write_xing','0','-id3v2_version','0','-f','mp3','-'],input=(np.clip(np.concatenate(bits),-1,1)*32767).astype('<i2').tobytes(),capture_output=True,check=True).stdout
  f=f"{date}-{hashlib.md5(mp3).hexdigest()[:6]}.mp3";open(f'{ROOT}/p/{talk}/{v}/{f}','wb').write(mp3)
  L=json.load(open(m));first=[x for x in L if x['t'][0]=='~'];tail=[x for x in L if x['t'][0]!='~' and 'k' not in x]
  N=sorted([{'t':title,'d':round(n/SR),'b':len(mp3),'f':f,'k':date,'c':c}]+[x for x in L if x.get('k') and x['k']!=date],key=lambda x:x['k'],reverse=True)
  cut=(datetime.date.fromisoformat(N[0]['k'])-datetime.timedelta(days=7)).isoformat() # a night stays up for one week
  for x in [x for x in N if x['k']<=cut]+[x for x in L if x.get('k')==date]:
    p=f"{ROOT}/p/{talk}/{v}/{x['f']}"
    if x['f']!=f and os.path.exists(p):os.remove(p)
  json.dump(first+[x for x in N if x['k']>cut]+tail,open(m,'w'),ensure_ascii=False,separators=(',',':'))
  if v==tonight:
    d=os.path.join(os.getcwd(),'slack-tide-db');os.makedirs(d,exist_ok=True)
    i=f"{talk}-{datetime.date.fromisoformat(date).strftime('%a').lower()}"
    for q in os.listdir(d): # an earlier try at the same night; other nights stay
      if q.startswith(i):os.remove(f'{d}/{q}')
    P=[mp3[k:k+165000] for k in range(0,len(mp3),165000)]
    for k,b in enumerate(P):json.dump({'date':date,'b':base64.b64encode(b).decode()},open(f'{d}/{i}-{k}.json','w'))
    json.dump({'k':talk,'date':date,'t':title,'d':round(n/SR),'n':len(P),'c':c,'src':rec.get('src') if isinstance(rec.get('src'),list) else []},open(f'{d}/{i}.json','w'),ensure_ascii=False)
  print(v,title,round(n/SR/60,1),'min',flush=True)
# the sizes shown in the app
h=open(f'{ROOT}/index.html').read();m=re.search(r'const SIZE=(\{.*?\});\n',h);S=json.loads(m.group(1));A=[json.load(open(f'{ROOT}/p/{talk}/{v}.json')) for v in S[talk][2]]
S[talk][:2]=[round(sum(x['d'] for L in A for x in L)/len(A)),round(sum(x['b'] for L in A for x in L)/len(A))+20000]
open(f'{ROOT}/index.html','w').write(h.replace(m.group(0),'const SIZE='+json.dumps(S)+';\n'))
