import json,os,sys,urllib.request,urllib.error
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
def P(p,b):
 r=urllib.request.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as s:return json.load(s)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code}")
# squares 0..31: rank r=i//4 (0=rank1), file f=(i%4)*2+(r&1)
RC=[(i//4,(i%4)*2+(i//4&1)) for i in range(32)]
def _ix(r,f):return r*4+f//2 if 0<=r<8 and 0<=f<8 else -1
STEP=[];JUMP=[]
for i in range(32):
 r,f=RC[i];st=[];jp=[]
 for dr,df in ((-1,-1),(-1,1),(1,-1),(1,1)):
  st.append(_ix(r+dr,f+df));jp.append(_ix(r+2*dr,f+2*df))
 STEP.append(st);JUMP.append(jp)
NM=[chr(97+RC[i][1])+str(RC[i][0]+1) for i in range(32)]
EN={'b':'wW','B':'wW','w':'bB','W':'bB'}
DIRS={'b':(2,3),'w':(0,1),'B':(0,1,2,3),'W':(0,1,2,3)}
VAL={'b':100,'w':100,'B':290,'W':290,'.':0}
ADV=(0,2,6,12,20,32,50,0)
def caps_from(b,s,pc,out,path,cap):
 r0=RC[s][0];found=False
 for d in DIRS[pc]:
  m=STEP[s][d];l=JUMP[s][d]
  if l>=0 and b[m] in EN[pc] and b[l]=='.':
   found=True;v=b[m];b[m]='.';b[s]='.';b[l]=pc
   if (pc=='b' and RC[l][0]==7) or (pc=='w' and RC[l][0]==0):
    out.append((path+(l,),cap+(m,)))
   else:
    n=len(out);caps_from(b,l,pc,out,path+(l,),cap+(m,))
    if len(out)==n:out.append((path+(l,),cap+(m,)))
   b[m]=v;b[s]=pc;b[l]='.'
 return found
def gen(b,side):
 caps=[];quiet=[]
 mine='bB' if side=='b' else 'wW'
 for i in range(32):
  pc=b[i]
  if pc in mine:
   caps_from(b,i,pc,caps,(i,),())
 if caps:return caps,True
 for i in range(32):
  pc=b[i]
  if pc in mine:
   for d in DIRS[pc]:
    t=STEP[i][d]
    if t>=0 and b[t]=='.':quiet.append(((i,t),()))
 return quiet,False
def apply(b,mv):
 path,cap=mv;pc=b[path[0]]
 for c in cap:b[c]='.'
 b[path[0]]='.'
 if pc=='b' and RC[path[-1]][0]==7:pc='B'
 elif pc=='w' and RC[path[-1]][0]==0:pc='W'
 b[path[-1]]=pc
def ev(b):
 s=0
 for i in range(32):
  pc=b[i]
  if pc=='.':continue
  r,f=RC[i]
  if pc=='b':s+=100+ADV[r]+(5 if r==0 else 0)+(4 if 2<=f<=5 else 0)+(3 if r==6 else 0)
  elif pc=='w':s-=100+ADV[7-r]+(5 if r==7 else 0)+(4 if 2<=f<=5 else 0)+(3 if r==1 else 0)
  elif pc=='B':s+=290+int(10-abs(r-3.5)*2-abs(f-3.5)*2)
  else:s-=290+int(10-abs(r-3.5)*2-abs(f-3.5)*2)
 return s
TT={};NODES=[0];BUDGET=[20000]
class Abort(Exception):pass
def search(b,side,nc,depth,alpha,beta,ply):
 NODES[0]+=1
 if NODES[0]>BUDGET[0]:raise Abort()
 if nc>=40:return 0
 moves,iscap=gen(b,side)
 if not moves:return -100000+ply
 if depth<=0 and not iscap:
  v=ev(b);return v if side=='b' else -v
 if depth<=0:depth=0  # capture extension: keep searching captures at depth 0
 key=None
 if depth>0:
  key=(''.join(b),side,depth)
  hit=TT.get(key)
  if hit is not None:return hit
 other='w' if side=='b' else 'b'
 # order: longer captures and captures of kings first, then promotions
 def rank(mv):
  sc=len(mv[1])*10+sum(9 if b[c].isupper() else 1 for c in mv[1])
  pc=b[mv[0][0]]
  if (pc=='b' and RC[mv[0][-1]][0]==7) or (pc=='w' and RC[mv[0][-1]][0]==0):sc+=6
  return -sc
 moves.sort(key=rank)
 best=-10**9
 for mv in moves:
  capvals=[b[c] for c in mv[1]];orig=b[mv[0][0]]
  apply(b,mv)
  v=-search(b,other,0 if mv[1] else nc+1,depth-1 if not (depth<=0 and iscap) else 0,-beta,-alpha,ply+1)
  # undo with exact original piece
  b[mv[0][-1]]='.'
  for c,val in zip(mv[1],capvals):b[c]=val
  b[mv[0][0]]=orig
  if v>best:best=v
  if v>alpha:alpha=v
  if alpha>=beta:break
 if key is not None and ply>0:TT[key]=best
 return best
def choose(position):
 parts=position.split();b=list(parts[0]);side=parts[1];nc=int(parts[2]) if len(parts)>2 else 0
 moves,iscap=gen(b,side)
 if len(moves)==1:return ''.join(NM[i] for i in moves[0][0])
 pieces=sum(1 for x in b if x!='.')
 BUDGET[0]=14000 if pieces>14 else 22000 if pieces>8 else 40000
 other='w' if side=='b' else 'b'
 bestmove=moves[0];best=-10**9
 depth=1;NODES[0]=0
 try:
  while depth<=40:
   cb=best;cm=bestmove;alpha=-10**9
   for mv in sorted(moves,key=lambda m:-len(m[1])):
    capvals=[b[c] for c in mv[1]];orig=b[mv[0][0]]
    apply(b,mv)
    v=-search(b,other,0 if mv[1] else nc+1,depth-1,-10**9,10**9,1)
    b[mv[0][-1]]='.'
    for c,val in zip(mv[1],capvals):b[c]=val
    b[mv[0][0]]=orig
    if v>cb:cb=v;cm=mv
    if v>alpha:alpha=v
   best, bestmove=cb,cm
   if best>90000:break
   depth+=1
 except Abort:
  pass
 return ''.join(NM[i] for i in bestmove[0])
if __name__=="__main__":
 while True:
  g=P("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   g=P("/move",{"game":g["game"],"move":choose(g["position"])})
  print(f"game {g['game']}: {g.get('outcome')} by {g.get('reason')}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
