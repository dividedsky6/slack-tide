"""Keeps the repo small: folds the nightly recordings at the top of main into one commit, so that
nights which have come down are really gone. Every other commit, and every file now in the app, stays as it is.
  python3 studio/trim.py        run inside the clone, after the night's own commit has been pushed"""
import subprocess,sys
g=lambda *a:subprocess.run(['git',*a],check=True,capture_output=True,text=True).stdout.strip()
NIGHT=('Scores: ','Market: ','Nights: ');MIN=int(sys.argv[1]) if len(sys.argv)>1 else 10
if g('status','--porcelain'):sys.exit('There are uncommitted changes. Nothing was trimmed.')
g('fetch','origin','main');tip=g('rev-parse','origin/main')
if g('rev-parse','HEAD')!=tip:sys.exit('This clone is not level with main. Nothing was trimmed.')
def walk():
  n=0
  for l in g('log','--first-parent','--format=%H %s','-n','60').split('\n'):
    h,_,s=l.partition(' ')
    if not s.startswith(NIGHT):return h,n
    n+=1
  return None,n
base,n=walk()
for _ in range(12): # a shallow clone may stop before the last commit that is not a night
  if base:break
  g('fetch','--deepen=5','origin','main');base,n=walk()
if not base:sys.exit('No commit below the nights was found. Nothing was trimmed.')
if n<MIN:print(f'{n} nightly commits, nothing to trim yet.');sys.exit()
last=g('log','-1','--format=%cs')
new=g('commit-tree','HEAD^{tree}','-p',base,'-m','Nights: the week to '+last)
assert g('rev-parse',new+'^{tree}')==g('rev-parse','HEAD^{tree}')
g('push',f'--force-with-lease=refs/heads/main:{tip}','origin',new+':refs/heads/main');g('reset','--soft',new)
print(f'{n} nightly commits folded into one.')
