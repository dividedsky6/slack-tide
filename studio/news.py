import random,json,datetime
ONES='nought one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split();TENS='x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def W(n):
  n=int(n)
  if n<20:return ONES[n]
  if n<100:return TENS[n//10]+('-'+ONES[n%10] if n%10 else '')
  if n<1000:return W(n//100)+' hundred'+(' and '+W(n%100) if n%100 else '')
  r=n%1000;return W(n//1000)+' thousand'+((' and ' if r<100 else ', ')+W(r) if r else '')
ORDW='first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth'.split()
def ordi(n):return ORDW[n-1] if n<=20 else 'thirtieth' if n==30 else TENS[n//10]+'-'+ORDW[n%10-1]
def dlong(d):return d.strftime('%A')+', the '+ordi(d.day)+' of '+d.strftime('%B')
NICK2=('Trail Blazers','Maple Leafs','Blue Jackets','Red Wings','Golden Knights','Red Sox','White Sox','Blue Jays')
def parts(t):
  for n in NICK2:
    if t.endswith(n):return t[:-len(n)-1],n
  if t=='Philadelphia 76ers':return 'Philadelphia','Seventy-Sixers'
  a=t.rsplit(' ',1);return (a[0],a[1]) if len(a)==2 else (t,t)
SAY={'LSU':'L S U','SMU':'S M U','UCLA':'U C L A','USC':'U S C','TCU':'T C U','BYU':'B Y U','UCF':'U C F','UConn':'You Conn','AFC Bournemouth':'Bournemouth','Brighton & Hove Albion':'Brighton','Tottenham Hotspur':'Tottenham','Wolverhampton Wanderers':'Wolves','Philadelphia 76ers':'Philadelphia Seventy-Sixers',"St. John's":"Saint John's",'St. Louis Blues':'Saint Louis Blues','Ole Miss':'Ole Miss','NC State':'N C State','UNLV':'U N L V','VCU':'V C U','UTSA':'U T S A'}
pro=('nfl','nba','nhl','mlb','wnba')
def nm(t,lg):
  s=SAY.get(t,t).replace('St. ','Saint ')
  return 'the '+s if lg in pro else s
def place(t):
  c=parts(t)[0].replace('St. ','Saint ')
  return {'Golden State':'In San Francisco','Utah':'In Salt Lake City','Minnesota':'In Minneapolis' ,'Florida':'In South Florida','Carolina':'In North Carolina','Colorado':'In Denver','New England':'In New England','Tennessee':'In Nashville','Indiana':'In Indianapolis','Arizona':'In Arizona','Vegas':'In Las Vegas','New York':'In New York','New Jersey':'In New Jersey','Brooklyn':'In Brooklyn','Las Vegas':'In Las Vegas'}.get(c,'In '+c) if 'Islanders' not in t and 'Wild' not in t else ('On Long Island' if 'Islanders' in t else 'In Saint Paul')
def cap(s):return s[0].upper()+s[1:]
def game(g,R,st):
  lg=g['lg']
  if 'line' in g:return g['line']
  A,H,a,h=g['away'],g['home'],g['as'],g['hs'];soc=lg in('epl','ucl','liga','seriea','bund','mls','world');ot=g.get('detail','');note=g.get('note','')
  n=lambda x:('nil' if soc else 'nothing') if x==0 else W(x)
  if a==h and g.get('win') in('home','away'):
    w=H if g['win']=='home' else A;return cap(f"{nm(H,lg)} and {nm(A,lg)} finished level, {n(h)} {'all' if h else 'each'}. {cap(nm(w,lg))} won it on penalties.")
  if a==h:return cap(R.choice([f"{nm(H,lg)} and {nm(A,lg)} finished level, {n(h)} all.",f"{nm(H,lg)} and {nm(A,lg)} could not be separated. It ended {n(h)} each." if h else f"{nm(H,lg)} and {nm(A,lg)} played out a goalless draw."])) if h else cap(f"{nm(H,lg)} and {nm(A,lg)} played for ninety minutes, and nobody scored at all.")
  hw=h>a;w,l=(H,A) if hw else (A,H);x,y=max(a,h),min(a,h);sc=f"{n(x)} to {n(y)}" if not soc else f"{n(x)} {'goals' if x>1 else 'goal'} to {n(y)}"
  N,L=nm(w,lg),nm(l,lg);Hn,Wn=parts(H)[1],parts(w)[1]
  q=ot.split('/')[-1].upper();took='';end=''
  if q=='OT':took,end='overtime',', in overtime'
  elif q.endswith('OT') and q[:-2].isdigit():took=f"{W(q[:-2])} periods of overtime";end=', after '+took
  elif q=='SO':took,end='a shootout',', in a shootout'
  elif q=='AET':took,end='extra time',', after extra time'
  elif q.isdigit():took=f"{W(q)} innings";end=', in '+took
  m=x-y;opts=[]
  def pick(o):
    o=[q for q in o if q[0] not in st[-4:]] or o;k=R.choice(o);st.append(k[0]);return cap(k[1])
  if lg in pro:
    wn=f"the {Wn}" ;loc=place(H)
    if hw:opts=[(1,f"{loc}, {wn} beat {L}, {sc}{end}."),(2,f"{N} were at home to {L}, and won, {sc}{end}."),(3,f"{N}, {n(x)}. {L}, {n(y)}.{' That one took '+took+'.' if took else ''}"),(4,f"{loc}, it was {wn} over {L}, {sc}{end}.")]
    else:opts=[(5,f"{N} were away, {loc[0].lower()+loc[1:]}, and won there, {sc}{end}."),(6,f"{loc}, the visitors had it. {N}, {n(x)}. {L}, {n(y)}{'. That one took '+took if took else ''}."),(7,f"{N} travelled to play {L}, and won, {sc}{end}.")]
    if m>=(17 if lg=='nba' else 21 if lg=='nfl' else 4):opts.append((8,f"{N} won comfortably against {L}, {sc}."))
    if lg=='nba' and m<=3 or lg=='nfl' and m<=3:opts+=[(9,f"There was very little in it{', '+loc[0].lower()+loc[1:]}. {N} finished just ahead of {L}, {sc}{end}.")]*2
  elif lg=='cfb' and note:
    b=note if note.startswith('the') else 'the '+note.replace('ReliaQuest','Relia Quest');opts=[(10,f"In {b}, {N} beat {L}, {sc}{end}."),(11,f"{b} went to {N}. They beat {L}, {sc}{end}."),(12,f"{N} won {b}, {sc}, over {L}{end}.")]
  elif soc:
    opts=[(13,f"{N} beat {L}, {sc}{end}."),(14,f"{N}, {n(x)}. {L}, {n(y)}{'. That took '+took if took else ''}."),(15,(f"{N} were at home to {L}, and won by {sc}{end}." if hw else f"{N} went to {L}, and won by {sc}{end}."))]
  else:opts=[(16,f"{N} beat {L}, {sc}{end}."),(17,f"{N}, {n(x)}. {L}, {n(y)}{'. That took '+took if took else ''}."),(18,f"It was {N} over {L}, {sc}{end}.")]
  return pick(opts)
SEC=[('nfl',['We start with the football.','There was professional football, too.']),('cfb',['Now the college bowl games.','On to the college bowl games.']),('nba',['Professional basketball, now.','Next, the basketball.']),('cbb',['A little college basketball.','And college basketball.']),('wcbb',['And from the women\'s college game.','Now the women\'s college basketball.']),('nhl',['And now the ice hockey.','Ice hockey, next.']),('epl',['And from England, the Premier League.']),('other',['One last thing.'])]
HEAD={'wnba':'The women\'s professional basketball.','mlb':'And the baseball.','ucl':'The Champions League, now.','liga':'And from Spain.','seriea':'From Italy.','bund':'From Germany.','mls':'Major League Soccer, next.','world':'And the World Cup.','golf':'A little golf.','atp':'Tennis, now.','wta':'And the women\'s tennis.','f1':'Motor racing.','ufc':'And the fighting, which is over.'}
MID=["The lights in the arenas are off by now, and the floors have been swept.","Somebody is walking along the rows of seats, tipping them up, one at a time.","The buses have left. The car parks are empty, apart from one car, and it belongs to the caretaker.","None of it needs doing again. It has all been added up.","The ice has been smoothed over, and it is settling.","The scoreboards have been switched off at the wall."]
def fx(s):return s.replace('. the ','. The ')
def scores(rec,intro=None,outro=None):
  d=datetime.date.fromisoformat(rec['date']);R=random.Random(d.toordinal());st=[];it=[]
  intro=intro or [f"Good evening. These are the sports scores, for {dlong(d)}.","Everything has finished. There is nobody left to cheer for, and nothing that can change now. I'll just read them through."]
  it+=[('N',t,1.9) for t in intro];G={}
  for g in rec['games']:
    if g.get('state','post')=='post':G.setdefault(g['lg'],[]).append(g)
  for k in G:
    if k not in[s[0] for s in SEC]:SEC.insert(-1,(k,[HEAD.get(k,'And a few more.')]))
  mid=MID[:];R.shuffle(mid);first=True;k=0
  for lg,hd in SEC:
    if lg not in G:continue
    h=hd[0] if first or len(hd)<2 else hd[1];first=False
    if lg=='cfb' and not any(g.get('note') for g in G[lg]):h='College football, now.'
    if lg=='nba' and 'nfl' not in G and 'cfb' not in G:h='We start with the basketball.'
    it.append(('N',h,1.5));buf=[]
    for g in G[lg]:
      it.append(('N',fx(game(g,R,st)),1.5))
    it[-1]=it[-1][:2]+(2.3,);k+=1
    if k in(2,4) and mid:it.append(('N',mid.pop(),2.3))
  it+=[('N',t,2.2) for t in (outro or ["And that is all of them.","The papers will have it in the morning, if you want it. But there's no hurry. Good night."])]
  it[-1]=it[-1][:2]+(6,);return (f"Scores from {d.strftime('%A')}, {d.day} {d.strftime('%B')}",it,rec['date'])
IX=[('spx','The S and P five hundred'),('dow','The Dow Jones Industrial Average'),('ndq','The Nasdaq Composite'),('rut','The Russell two thousand')]
def pc(v):
  v=round(abs(v),1);a=int(v);b=round((v-a)*10);return ('nought' if a==0 else W(a))+(' point '+W(b) if b else '')+' percent'
CALM=["The trading floor has been swept, and the screens are dark.","Somewhere, a ledger has been closed, and put back on its shelf.","The bell was rung, and then it stopped ringing.","Nobody is buying anything now, and nobody is selling anything, either.","The numbers will keep perfectly well until the morning.","The lifts are waiting, empty, on the ground floor.","The cleaners have been through, and emptied the baskets, and turned out the lights.","The flags outside have been taken in, and folded.","Down by the river, there is a little mist, and no traffic.","A clock ticks, in an office, on the eleventh floor."]
BACK=["Going back one more day.","Before that.","And the trading day before that one.","And back again, one page further."]
def day(d,R,calm,full=True):
  D=datetime.date.fromisoformat(d['date']);it=[('N',cap(dlong(D))+'.',1.3)];st=[]
  for k,n in IX:
    x=d.get(k)
    if not x or 'c' not in x:continue
    p=x['p'];c=round(x['c']);c=c if c<10000 else round(c,-1);cl=W(c)
    up=p>0
    if round(abs(p),1)==0:v=R.choice([f"{n} hardly moved at all, and closed at about {cl}.",f"{n} finished very nearly where it had begun, at about {cl}."])
    else:
      vb=R.choice(['rose','gained','was up'] if up else ['fell','slipped','eased by','was down']);
      v=R.choice([f"{n} {vb} {pc(p)}, and closed at about {cl}.",f"{n} {vb} {pc(p)}, to finish at about {cl}.",f"{n} closed at about {cl}. That is {'up' if up else 'down'} by {pc(p)} on the day."])
    if full and isinstance(x.get('y'),(int,float)):
      y=x['y'];v+=' '+(R.choice([f"For the year so far, it is {'up' if y>0 else 'down'} by {pc(y)}.",f"That leaves it {'up' if y>0 else 'down'} by {pc(y)} for the year."]) if round(abs(y),1) else 'For the year, it is just where it began.')
    it.append(('N',v,1.5))
  it[-1]=it[-1][:2]+(1.9,);it.append(('N',calm,2.4));return it
def market(days):
  """chapters: a welcome, one for each trading day (newest first), and a close"""
  out=[('~hello',[('N',"Good evening. This is the market report. The markets are closed, and nothing more can happen to them until the morning.",1.9),('N',"We'll read the closing prices, slowly. Then the day before, and then the day before that. There's nothing to work out, and nothing to decide.",2.6)])]
  for d in days:out.append(mday(d))
  out.append(('The end of the ledger',[('N',"And that is as far back as we'll go.",2),('N',"All of it is over, and all of it has been written down. Good night.",6)]));return out
def mday(d):
  D=datetime.date.fromisoformat(d['date']);n=D.toordinal();R=random.Random(n+99);it=day(d,R,CALM[n%len(CALM)],full=D.weekday() in(1,3,4))
  return (f"{D.strftime('%A')}, {D.day} {D.strftime('%B')}",it+[('N',BACK[n%len(BACK)],1.6)],d['date'])
def load(f):
  o=[]
  for l in open(f):
    l=l.strip()
    if l:o.append(json.loads(l)['data'])
  return sorted(o,key=lambda x:x['date'],reverse=True)
if __name__=='__main__':
  for c in market(load('markets.txt'))[:3]:print(c[0],*[x[1] for x in c[1]],sep='\n')
