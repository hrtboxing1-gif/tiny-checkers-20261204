import json as J,os,urllib.request as U
E=os.environ["MAKEFUN_ENV_URL"]
S=[[-1]*4 for _ in range(32)];P=[[-1]*4 for _ in range(32)]
for q in range(32):
 r=q//4;f=(q%4)*2+r%2
 for d,(a,b) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  x,y=r+a,f+b
  if 0<=x<8 and 0<=y<8:S[q][d]=x*4+(y-x%2)//2
  x,y=r+2*a,f+2*b
  if 0<=x<8 and 0<=y<8:P[q][d]=x*4+(y-x%2)//2
M=[0]*32
for q in range(32):
 r=q//4;f=(q%4)*2+r%2;v=7-r;M[q]=v*4+(f-v%2)//2
def bits(n):
 while n:
  b=n&-n;yield b.bit_length()-1;n^=b
def board_of(p):
 b=[0,0,0,0]
 for i,c in enumerate(p.split()[0]):
  if c!='.':b['bBwW'.index(c)]|=1<<i
 return tuple(b)
def sq_name(q):
 r=q//4;return "abcdefgh"[(q%4)*2+r%2]+str(r+1)
def sq_of(n):f=ord(n[0])-97;r=int(n[1])-1;return r*4+(f-r%2)//2
def mv(b,s,q,l,m,k):
 c=list(b);o=s*2+k
 if m>=0:
  if s==0:c[2]&=~(1<<m);c[3]&=~(1<<m)
  else:c[0]&=~(1<<m);c[1]&=~(1<<m)
 c[o]&=~(1<<q)
 if not k and((s==0 and l>=28)or(s==1 and l<4)):o+=1
 c[o]|=1<<l
 return tuple(c)
def cap(b,s,q,k,n,o):
 v=b[0]|b[1]|b[2]|b[3];w=b[2]|b[3] if s==0 else b[0]|b[1];a=0
 for d in((0,1,2,3) if k else((0,1) if s==0 else(2,3))):
  m=S[q][d];l=P[q][d]
  if m<0 or l<0 or not(w>>m)&1 or(v>>l)&1:continue
  a=1;c=mv(b,s,q,l,m,k)
  if not k and((s==0 and l>=28)or(s==1 and l<4)):o.append((c,n+1))
  else:cap(c,s,l,k,n+1,o)
 if not a and n:o.append((b,n))
def gen_caps(b,s):
 o=[];w=b[0]|b[1] if s==0 else b[2]|b[3];k=b[1] if s==0 else b[3]
 for q in bits(w):cap(b,s,q,(k>>q)&1,0,o)
 return o
def gen_quiet(b,s):
 o=[];w=b[0]|b[1] if s==0 else b[2]|b[3];k=b[1] if s==0 else b[3];v=b[0]|b[1]|b[2]|b[3]
 for q in bits(w):
  for d in((0,1,2,3) if(k>>q)&1 else((0,1) if s==0 else(2,3))):
   t=S[q][d]
   if t>=0 and not(v>>t)&1:o.append((mv(b,s,q,t,-1,(k>>q)&1),0))
 return o
def gen_moves(b,s):
 c=gen_caps(b,s)
 return c if c else gen_quiet(b,s)
def apply_path(b,s,p):
 k=(b[1] if s==0 else b[3])>>p[0]&1
 for a,c in zip(p,p[1:]):
  ra=a//4;fa=(a%4)*2+ra%2;rc=c//4;fc=(c%4)*2+rc%2;m=-1
  if abs(rc-ra)==2:
   rm=(ra+rc)//2;fm=(fa+fc)//2;m=rm*4+(fm-rm%2)//2
  b=mv(b,s,a,c,m,k)
 return b
H=[q//4*7+(3-abs((q%4)*2+q//4%2-3.5))*2 for q in range(32)]
G=[(3.5-abs((q%4)*2+q//4%2-3.5))*4+(3.5-abs(q//4-3.5))*4 for q in range(32)]
def ev(b):
 t=0
 for q in bits(b[0]):t+=100+H[q]
 for q in bits(b[1]):t+=275+G[q]
 for q in bits(b[2]):t-=100+H[M[q]]
 for q in bits(b[3]):t-=275+G[q]
 return t
T={};N=[0];C=40000
class A(Exception):pass
def sr(b,s,d,a,be):
 N[0]+=1
 if N[0]>C:raise A
 if d<=0:return qs(b,s,a,be,0)
 k=(b,s);t=T.get(k)
 if t and t[0]>=d:
  _,f,v,_=t
  if f==0:return v
  if f==1 and v>=be:return v
  if f==2 and v<=a:return v
 m=gen_moves(b,s)
 if not m:return-100000-d
 u=t[3] if t else None
 m.sort(key=lambda x:(x[0]!=u,-x[1]))
 z=-10**9;f=2;y=None
 for nb,nc in m:
  v=-sr(nb,1-s,d-1,-be,-a)
  if v>z:z=v;y=nb
  if z>a:a=z;f=0
  if a>=be:f=1;break
 T[k]=(d,f,z,y);return z
def qs(b,s,a,be,q):
 N[0]+=1
 if N[0]>C:raise A
 v=ev(b)*(1 if s==0 else-1)
 if v>=be:return be
 if v>a:a=v
 if q>12:return a
 m=gen_caps(b,s)
 if not m:return a
 m.sort(key=lambda x:-x[1])
 for nb,nc in m:
  v=-qs(nb,1-s,-be,-a,q+1)
  if v>a:a=v
  if a>=be:break
 return a
def best_move(b,s,r,d):
 if len(T)>100000:T.clear()
 N[0]=0;p=r[0][1]
 try:
  for x in range(2,d+1,2):
   z=-10**9;w=None
   for nb,pa in r:
    v=-sr(nb,1-s,x-1,-10**9,-z if z>-10**8 else 10**9)
    if v>z:z=v;w=pa
   if w:p=w
 except A:pass
 return p
def post(p,y):
 q=U.Request(E+p,data=J.dumps(y).encode(),headers={"content-type":"application/json"})
 try:
  with U.urlopen(q) as r:return J.load(r)
 except U.HTTPError as e:raise SystemExit(e.code)
if __name__=="__main__":
 while 1:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   b=board_of(g["position"]);s=0 if g["position"].split()[1]=="b" else 1
   r=[]
   for z in g["legal_moves"]:
    pa=[sq_of(z[i:i+2]) for i in range(0,len(z),2)];r.append((apply_path(b,s,pa),pa))
   n=(b[0]|b[1]|b[2]|b[3]).bit_count()
   p=best_move(b,s,r,10 if n<=8 else 8)
   g=post("/move",{"game":g["game"],"move":"".join(sq_name(x) for x in p)})
