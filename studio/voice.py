"""The Slack Tide narrators. Four blended English voices (Kokoro, Apache 2.0), a whole passage at a time,
with the pauses made longer afterwards so that the speech itself is never dragged out."""
import sys,re,os,hashlib,json,urllib.request,numpy as np,openvino as ov
HERE=os.path.dirname(os.path.abspath(__file__));MODELS=os.path.expanduser('~/.cache/slack-tide');os.makedirs(MODELS,exist_ok=True)
for n in('kokoro-v1.0.onnx','voices-v1.0.bin'):
  f=f'{MODELS}/{n}'
  if not os.path.exists(f):urllib.request.urlretrieve('https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'+n,f+'.part');os.replace(f+'.part',f)
from kokoro_onnx.tokenizer import Tokenizer
V=dict(np.load(MODELS+'/voices-v1.0.bin'))
T=Tokenizer();VOC=T.vocab
_c=None
def comp(streams=1,prec='bf16',threads=0):
  global _c
  c=ov.Core();m=c.read_model(MODELS+'/kokoro-v1.0.onnx')
  if 'BF16' not in c.get_property('CPU','OPTIMIZATION_CAPABILITIES'):prec='f32' # older processors
  _c=c.compile_model(m,'CPU',{'INFERENCE_PRECISION_HINT':prec,'PERFORMANCE_HINT':'LATENCY','CPU_RUNTIME_CACHE_CAPACITY':'0',**({'INFERENCE_NUM_THREADS':threads} if threads else {})});return _c
MAP=[('ɡʲ','ɡ'),('dʒ','ʤ'),('tʃ','ʧ'),('eɪ','A'),('aɪ','I'),('aʊ','W'),('ɔɪ','Y'),('əʊ','Q'),('eə','ɛː'),('iə','ɪə'),('ɐ','ə'),('æ','a')]
def mis(p):
  for a,b in MAP:p=p.replace(a,b)
  return p
def syn(ph,style,speed=.9):
  if _c is None:comp()
  ids=[VOC[c] for c in ph if c in VOC];assert len(ids)<508,len(ids)
  s=style[len(ids)].astype(np.float32).reshape(1,-1)
  return np.asarray(_c([np.array([[0,*ids,0]],dtype=np.int64),s,np.array([speed],dtype=np.float32)])[0]).ravel().copy()
def blend(**k):
  t=sum(k.values());return sum(V[n]*(w/t) for n,w in k.items())
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
PR=json.load(open(HERE+'/words.json'))
SR=24000
VO={'bf_emma':(blend(bf_emma=.6,af_heart=.4),.82),'bf_isabella':(blend(bf_isabella=.45,af_heart=.3,bf_emma=.25),.80),
'bm_george':(blend(bm_george=.6,bm_fable=.4),.82),'bm_lewis':(blend(bm_fable=.8,bm_lewis=.2),.79),
'us_heart':(V['af_heart'],.92),'us_michael':(V['am_michael'],.92)}
# names the speech front end gets wrong (British IPA)
P2={}
for l in open(HERE+'/names.txt'):
  if '=' in l:k,v=l.rstrip('\n').split('=',1);P2[k]=v
PR2={**PR,**P2}
RX=re.compile(r"(?<!\w)("+"|".join(sorted(map(re.escape,PR2),key=len,reverse=True))+r")(?!\w)")
def phon(text,us=False):
  text=text.replace('’',"'").replace('–','-')
  if us:return mis2(T.phonemize(text,'en-us'))
  out=[];p=0
  for m in list(RX.finditer(text))+[None]:
    a=text[p:m.start()] if m else text[p:]
    if re.search(r'\w',a):out.append((' ' if a[0]==' ' else '')+T.phonemize(a.strip(),'en-gb-x-rp').strip()+(' ' if a[-1]==' ' else ''))
    elif a:out.append(a)
    if m:out.append(PR2[m.group(1)]);p=m.end()
  o=re.sub(r' +',' ',''.join(out)).strip();o=re.sub(r' ([.,;:!?])',r'\1',o)
  o=re.sub(r'(?<![ˈˌ\w])ænd(?!\w)','ənd',o);o=re.sub(r'ɪ(?=[\s.,;:!?]|$)','i',o);o=re.sub(r'bˌ?ʌɹə','bɹə',o);o=o.replace('ɪnðə','ɪn ðə').replace('ɒvðə','əv ðə');return mis(o)
def mis2(p):
  for a,b in [('dʒ','ʤ'),('tʃ','ʧ'),('eɪ','A'),('aɪ','I'),('aʊ','W'),('ɔɪ','Y'),('oʊ','O'),('ɝ','ɜɹ'),('ɚ','əɹ'),('ɐ','ə'),('ʔ','t')]:p=p.replace(a,b)
  return p
def runs(x,f=240,rel=.045):
  n=len(x)//f;e=np.sqrt((x[:n*f].reshape(n,f)**2).mean(1)+1e-12);e=np.convolve(e,np.ones(3)/3,'same');s=e<rel*np.percentile(e,92);r=[];i=0
  while i<n:
    if s[i]:
      j=i
      while j<n and s[j]:j+=1
      r.append((i*f,j*f));i=j
    else:i+=1
  return r
def breathe(x,rng,k=1.0): # longer, softer pauses; the speech itself is never slowed
  b=np.where(np.abs(x)>.012)[0];x=x[max(0,b[0]-700):b[-1]+2200];out=[];p=0
  for a,e in runs(x):
    d=(e-a)/SR
    if a==0 or e>=len(x)-240 or d<.09:continue
    t=d*1.3 if d<.2 else d*1.6+.05 if d<.38 else min(1.45,d*1.65+.2);t*=k*rng.uniform(.92,1.1);add=int(max(0,t-d)*SR);m=(a+e)//2
    out+=[x[p:m],np.zeros(add,np.float32)];p=m
  out.append(x[p:]);return np.concatenate(out)
_r=np.random.default_rng(1);_n=int(SR*.22);IR=_r.standard_normal(_n)*np.exp(-np.arange(_n)/(SR*.045));IR=sosfilt(butter(2,[180,3800],'band',fs=SR,output='sos'),IR);IR[:int(SR*.008)]=0;IR/=np.sqrt((IR**2).sum())
HP=butter(2,65,'high',fs=SR,output='sos');LO=butter(1,[110,300],'band',fs=SR,output='sos');HI=butter(1,5200,'high',fs=SR,output='sos');SS=butter(2,[5500,9500],'band',fs=SR,output='sos')
from scipy.ndimage import uniform_filter1d
def env(x,ms):
  n=int(SR*ms/1000);return np.sqrt(np.maximum(uniform_filter1d(x.astype(np.float64)**2,n,mode='constant'),0))+1e-6
def finish(x):
  x=sosfiltfilt(HP,x);x=x+.20*sosfiltfilt(LO,x)-.22*sosfiltfilt(HI,x)
  s=sosfiltfilt(SS,x);se=env(s,12);th=.016;x=x-s*(1-np.minimum(1,(th/se)**.6))
  act=np.abs(x)>.02;x=x*(.08/np.sqrt((x[act]**2).mean()))
  e=env(x,70);x=x*np.where(e>.075,(.075/e)**.35,1.0)
  x=np.concatenate([x,np.zeros(int(SR*.12))]);w=fftconvolve(x,IR)[:len(x)];x=x+.055*w
  act=np.abs(x)>.02;x=x*(.08/np.sqrt((x[act]**2).mean()));x[:300]*=np.linspace(0,1,300);x[-1800:]*=np.linspace(1,0,1800);return np.clip(x,-.97,.97).astype(np.float32)
def split(ph):
  if len([c for c in ph if c in VOC])<400:return [ph]
  c=[m.end() for m in re.finditer(r'[.!?] ',ph)];m=min(c,key=lambda i:abs(i-len(ph)/2));return split(ph[:m].strip())+split(ph[m:].strip())
def say(t,v,k=1.0,sp=None):
  st,s=VO[v];rng=np.random.default_rng(int(hashlib.md5(t.encode()).hexdigest()[:8],16));q=[]
  for i,p in enumerate(split(phon(t,v[:2]=='us'))):
    x=syn(p,st,(sp or s)*rng.uniform(.985,1.015));x=breathe(x,rng,k);q+=([np.zeros(int(SR*.95),np.float32)] if i else [])+[x]
  return finish(np.concatenate(q))
def loosen(x,k):
  out=[];p=0
  for a,e in runs(x,rel=.06):
    d=(e-a)/SR
    if a==0 or e>=len(x)-480 or d<.15:continue
    m=(a+e)//2;out+=[x[p:m],np.zeros(int(SR*(min(d,1.1)*(k-1)+(.22*(k-1)/.35 if d>.55 else 0))),np.float32)];p=m
  return np.concatenate(out+[x[p:]])
