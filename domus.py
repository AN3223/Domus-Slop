# Domus: python3 domus.py prog.dm [args...] | python3 domus.py -e "code" [args...]
import ast,atexit,operator as O,os,random,re,select,sys,termios,time,tty
class C(list):0
class F(list):0
class V(str):0
Br=EOFError
R=re.compile(r'\s+|#[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\n])|:[a-z]+|[a-z]+|[A-Z]|\d+|_\d+|<=|>=|!=|==|<<|>>|\S')
E={'n':'\n','t':'\t','r':'\r','0':'\0','\\':'\\'}
def L(s):
 o=[]
 for t in [m.group(0)for m in R.finditer(s)]:
  c=t[0]
  if c<'!'or c=='#':continue
  o.append(ast.literal_eval(t)if c=='"'else(E.get(t[2],t[1])if t[1]=='\\'else t[1])if c=="'"else-int(t[1:])if c=='_'and len(t)>1 else int(t)if c.isdigit()else V(t))
 return o
def P(t,p=0):
 o=[]
 while p<len(t):
  x=t[p];p+=1
  if type(x)is V and x=='}':return C(o),p
  if type(x)is V and x=='{':b,p=P(t,p);o.append(b)
  else:o.append(x)
 return C(o),p
S,D=[],[{}];p=S.pop;u=S.append;MK=object()
def evb(b):ev(b[0]if type(b)is F else b)
def ex(v):u(v)if type(v)not in(C,F)else evb(v)
def callcl(v):
 s=D[:];D[:]=v[1:]+[{}]
 try:ev(v[0])
 finally:D[:]=s
def ev(g):
 for t in g:
  y=type(t)
  if y in(C,F,int)or y is str:u(t)
  elif t=='[':u(MK)
  elif t==']':
   a=[]
   while S[-1]is not MK:a.append(p())
   p();u(a[::-1])
  elif t==':':u(S[-1])
  elif str(t)[0]==':':
   k=t[1:];v=p()
   for d in reversed(D):
    if k in d:d[k]=v;break
   else:D[-1][k]=v
  else:
   for i in range(len(D)-1,-1,-1):
    if t in D[i]:
     v=D[i][t]
     if type(v)is F:callcl(v)
     elif type(v)is C:callcl(F([v]+D[:i+1]))
     else:u(v)
     break
   else:B[t]()
def ar(f):
 def g():b=p();a=p();u(f(a,b))
 return g
def enc(s):
 try:return s.encode('latin-1')
 except UnicodeEncodeError:return s.encode('utf-8')
def ws(d):sys.stdout.buffer.write(enc(d));sys.stdout.buffer.flush()
def rd(q):return(sys.stdin.buffer.read()if q in('','-')else open(q,'rb').read()).decode('latin-1')
def wr(q,d):
 if q in('','-'):ws(d)
 else:open(q,'wb').write(enc(d))
def key():
 if not select.select([0],[],[],0)[0]:return''
 c=os.read(0,1).decode('latin-1')
 if c=='\x1b':
  q=''
  while select.select([0],[],[],0.005)[0]and len(q)<6:
   q+=os.read(0,1).decode('latin-1')
   if q in('[A','[B','[C','[D'):break
  return{'[A':'w','[B':'s','[C':'d','[D':'a'}.get(q,'')
 return c.lower()
def Q():
 e=p();t=p();c=p();ex(t if c else e)
def W():
 b=p();a=p()
 try:
  while 1:
   evb(a)
   if not p():break
   evb(b)
 except Br:pass
def FT(m):
 b=p();a=p();r=[]
 for x in range(a)if type(a)is int else a:
  u(x)
  try:evb(b)
  except Br:break
  if m:r.append(p())
 if m:u(r)
un=lambda f:lambda:u(f(p()))
cp=lambda f:ar(lambda a,b:int(f(a,b)))
B={'+':ar(O.add),'-':ar(O.sub),'*':ar(lambda a,b:b.join(a)if type(a)is list and type(b)is str else a*b),'/':ar(lambda a,b:a.split(b)if type(a)is str and type(b)is str else a//b),'%':ar(O.mod),'&':ar(O.and_),'|':ar(O.or_),'^':ar(O.xor),'=':cp(O.eq),'<':cp(O.lt),'>':cp(O.gt),'<=':cp(O.le),'>=':cp(O.ge),'!=':cp(O.ne),'<<':ar(O.lshift),'>>':ar(O.rshift),
'!':un(lambda x:int(not x)),'~':lambda:(lambda v:evb(v)if type(v)in(C,F)else u(~v))(p()),'?':Q,'W':W,'T':lambda:FT(0),'M':lambda:FT(1),'.':lambda:(lambda b,a:u(a.get(b,0)if type(a)is dict else a[b]))(p(),p()),
',':lambda:(lambda z,y,x:u(x[y:y+z]if z>=0 else x[y:]))(p(),p(),p()),';':lambda:p(),'\\':lambda:S.insert(len(S)-2,p()),'$':lambda:u(S[-2]),'(':lambda:u(p()-1),')':lambda:u(p()+1),'`':lambda:(_ for _ in()).throw(Br()),
'@':lambda:(lambda d:wr(p(),d))(p()),'A':lambda:(lambda v:u((lambda l:l.append(v)or l)(p())))(p()),
'B':lambda:(lambda o:u([ord(c)for c in o]if type(o)is str else''.join(map(lambda v:v if type(v)is str else chr(v),o))))(p()),
'C':un(chr),'D':un(random.randrange),'E':ar(min),'F':lambda:(lambda b,a:u(a.find(b)if type(a)is str else a.index(b)if b in a else-1))(p(),p()),
'==':lambda:(lambda z,b,a:u(a.find(b,z)))(p(),p(),p()),'G':lambda:ws('\x1b[H\x1b[2J'),'H':lambda:u(rd(p())),'I':un(int),'J':ar(max),'K':lambda:u(key()),'L':un(len),'N':lambda:u({}),'O':un(ord),'P':lambda:(lambda v,i,l:u(l.__setitem__(i,v)or l))(p(),p(),p()),'Q':lambda:sys.exit(0),'R':un(lambda n:list(range(n))),'S':un(str),'U':lambda:print(p(),flush=True),'V':lambda:ws(p()),'X':lambda:random.seed(p()),'Y':un(sum),'Z':lambda:time.sleep(p()/1000)}
if sys.stdin.isatty():
 o=termios.tcgetattr(0);tty.setcbreak(0);atexit.register(termios.tcsetattr,0,termios.TCSADRAIN,o)
if len(sys.argv)>1:
 a=sys.argv[1:]
 s,r=(a[1],a[2:])if a[0]=='-e'else(open(a[0]).read(),a[1:])
 D[0]['args']=r;sys.setrecursionlimit(20000)
 try:ev(P(L(s))[0])
 except Br:pass
