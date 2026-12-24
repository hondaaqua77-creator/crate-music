import sys,re;sys.path.insert(0,'/tmp/vv')
import verovio
from fractions import Fraction as Fr
KEYS={'C':0,'G':1,'D':2,'A':3,'F':-1,'Bb':-2,'Eb':-3}
def notes(s,L):
    out=[]
    for m in s.strip().rstrip(']').rstrip('|').split('|'):
        bar=[]
        for t in re.finditer(r"\[([^\]]+)\](\d*/?\d*)|([\^_=]?[A-Ga-gz][,']*)(\d*/?\d*)",m):
            ps=re.findall(r"[\^_=]?[A-Ga-gz][,']*",t[1]) if t[1] else [t[3]]
            d=t[2] if t[1] else t[4]
            d=Fr(1) if not d else Fr(d if not d.startswith('/') else '1'+d) if d[-1]!='/' else Fr(1,2)
            bar.append((ps,d*L*4))
        out.append(bar)
    return out
TY={Fr(4):('whole',0),Fr(3):('half',1),Fr(2):('half',0),Fr(3,2):('quarter',1),Fr(1):('quarter',0),Fr(3,4):('eighth',1),Fr(1,2):('eighth',0),Fr(1,4):('16th',0)}
def nx(ps,d,v,stf,stem,key,beam):
    r=''
    for i,p in enumerate(ps):
        a=p[0] if p[0] in'^_=' else '';q=p[1:] if a else p;o=4+(q[0].islower())-q.count(',')+q.count("'");st=q[0].upper()
        al={'^':1,'_':-1,'=':0}.get(a);
        if al is None:al=1 if st in'FCGDAEB'[:max(key,0)] else -1 if st in'BEADGCF'[:max(-key,0)] else 0
        ty,dot=TY[d]
        r+=f"<note>{'<chord/>' if i else ''}<pitch><step>{st}</step><alter>{al}</alter><octave>{o}</octave></pitch><duration>{int(d*4)}</duration><voice>{v}</voice><type>{ty}</type>{'<dot/>'*dot}"+(f"<accidental>{dict([('^','sharp'),('_','flat'),('=','natural')])[a]}</accidental>" if a else '')+(f"<stem>{stem}</stem>" if stem else '')+f"<staff>{stf}</staff>{beam if not i else ''}</note>"
    return r
def bar(ns,v,stf,stem,key):
    # 1拍ごとに連桁
    out='';pos=Fr(0);S=[]
    for ps,d in ns:S.append([ps,d,pos,'']);pos+=d
    i=0
    while i<len(S):
        j=i
        while j<len(S) and S[j][1]<1 and int(S[j][2]//1)==int(S[i][2]//1):j+=1
        if j-i>1:
            for k in range(i,j):S[k][3]=f"<beam number=\"1\">{'begin' if k==i else 'end' if k==j-1 else 'continue'}</beam>"
            for k in range(i,j):
                if S[k][1]==Fr(1,4):S[k][3]+=f"<beam number=\"2\">{'begin' if k==i or S[k-1][1]!=Fr(1,4) else 'end' if k==j-1 or S[k+1][1]!=Fr(1,4) else 'continue'}</beam>"
        i=max(j,i+1)
    return ''.join(nx(ps,d,v,stf,stem,key,b) for ps,d,_,b in S),pos
def xml(K,M,L,staves):
    key=KEYS[K];b,bt=M.split('/');L=Fr(L);V=[(c,[notes(s,L) for s in vs]) for c,vs in staves];n=len(V[0][1][0]);r=''
    for m in range(n):
        r+=f'<measure number="{m+1}">'+(f'<print new-system="yes"/>' if m and m%4==0 else '')
        if m==0:r+=f"<attributes><divisions>4</divisions><key><fifths>{key}</fifths></key><time><beats>{b}</beats><beat-type>{bt}</beat-type></time><staves>{len(V)}</staves>"+''.join(f"<clef number=\"{i+1}\"><sign>{c}</sign><line>{2 if c=='G' else 4}</line></clef>" for i,(c,_) in enumerate(V))+"</attributes>"
        first=True;v=0
        for si,(c,vs) in enumerate(V):
            for vi,x in enumerate(vs):
                v+=1;s,t=bar(x[m],v,si+1,(('up','down')[vi] if len(vs)>1 else None),key)
                if not first:r+=f"<backup><duration>{int(prev*4)}</duration></backup>"
                r+=s;prev=t;first=False
        r+='</measure>'
    return f'<?xml version="1.0"?><score-partwise version="3.1"><part-list><score-part id="P1"><part-name></part-name></score-part></part-list><part id="P1">{r}</part></score-partwise>'
G,F='G','F'
P={
'01mel':('F','3/4','1/4',[(G,["F F F|G3/2A/2G|A A B|c3|B c d|A3|G G F|E3|c c c|A3/2B/2c|d d A|c3|B B B|A3/2G/2F|E3/2F/2G|F3|]"])]),
'02mel8':('G','4/4','1/8',[(G,["GABc d2B2|cBAG A4|Bcde d2B2|cBAA G4|e2dc B2AG|A2B^c d4|gfed c2BA|G8|DEFG A2F2|GABG A4|Bcd^c d2B2|A2F2 G4|]"])]),
'03melflat':('Eb','6/8','1/8',[(G,["EFG B2G|A2c B3|GAB e2d|cBA G3|FGA c2B|G2E F3|EGB e2c|BAG F2E|=ABc d2c|B2G A3|GFE F2D|E6|]"])]),
'04duet':('D','4/4','1/4',[(G,["[FA][FA][GB][Ac]|[Fd]2[DA]2|[GB][FA][EG][DF]|[CE]4|[DF][EG][FA][GB]|[Ac]2[Fd]2|[Ge][Fd][EB][Ec]|[Fd]4|]"])]),
'05female3':('F','4/4','1/8',[(G,["c2c2 B2A2|G4 A4|ABc2 d2c2|B8|A2B2 c2c2|d2c2 B4|A2G2 F2E2|F8|]","[FA]2[FA]2 [DG]2[CF]2|[CE]4 [CF]4|[CF]4 [DF]2[CF]2|[DG]8|[CF]2[DG]2 [CF]2[FA]2|[FB]2[FA]2 [DG]4|[CF]2[CE]2 D2C2|[A,C]8|]"])]),
'06satb':('G','4/4','1/4',[(G,["G A B c|d2 B2|c B A G|A4|B c d e|d2 B2|c B A A|G4|]","D F G A|G2 G2|E G F E|F4|G A B c|G2 G2|E G G F|D4|]"]),(F,["B, D D E|D2 D2|C D C B,|D4|D E F G|G2 D2|C D E C|B,4|]","G,, D, G, C,|B,,2 G,2|A,, G,, D, E,|D,4|G, E, B,, C,|G,,2 G,2|A, B, C, D,|G,4|]"])]),
'07pfeasy':('C','4/4','1/4',[(G,["c c g g|a a g2|f f e e|d d c2|g g f f|e e d2|g g f f|e e d2|]"]),(F,["[C,G,]2 [E,C]2|[F,C]2 [E,C]2|[D,B,]2 [C,C]2|[G,,G,]2 [C,G,]2|[E,C]2 [D,B,]2|[C,C]2 [G,,G,]2|[E,C]2 [D,B,]2|[C,C]2 [G,,G,]2|]"])]),
'08pfarp':('G','4/4','1/8',[(G,["d4 B4|c2B2 A4|B2c2 d2g2|f8|e4 d4|c2B2 A2G2|A2B2 c2A2|G8|]"]),(F,["G,DB,D G,DB,D|A,DCD F,DCD|G,DB,D B,DGD|D,A,DA, D,A,DA,|C,G,EG, B,,G,DG,|A,,E,CE, A,,E,CE,|D,A,CA, D,A,CA,|[G,,G,]8|]"])]),
'09pfchord':('D','4/4','1/8',[(G,["[FAd]2[FAd]2 [GBe]2[Ace]2|[Adf]4 [GBe]4|[FAd]2^GA B2c2|d8|[DFA]2[DFA]2[EGB]2[EGc]2|[FAd]2 fe d2 cB|[EGc]4 [EAc]4|[DFAd]8|]"]),(F,["D,A,F,A, G,B,A,C|D,A,F,A, E,B,G,B,|D,A,F,A, E,B,A,^G,|[D,A,]8|D,A,F,A, G,B,A,C|B,,F,D,F, G,,D,B,,D,|A,,E,C,E, A,,2G,,2|[D,,D,]8|]"])]),
'10pf16':('Bb','4/4','1/16',[(G,["[DFB]4 [DFB]2[EAc]2 [FBd]4 [FBd]4|[EGB]2A2G2F2 [DF]8|dcBA GABc d4 [Bf]4|[Ace]8 [Bdf]8|[GBe]4 [GBe]2[FBd]2 [EAc]4 [DFB]4|[EGc]2[EGc]2[DFB]2[DFB]2 [CEA]8|FGAB cdef d4 c4|[DFB]16|]"]),(F,["[B,,F,]8 [B,,B,]8|[E,G,]8 [B,,F,]8|G,,4D,4 G,4B,4|[F,,F,]8 [B,,F,]8|[E,G,]8 [F,A,]4 [B,,F,]4|[E,G,]8 [F,,F,]8|[F,A,]8 [F,,F,]8|[B,,F,]16|]"])]),
}
P['11accmel']=('G','4/4','1/8',[(G,["G2^G2 A2_B2|=B2c2 ^c2d2|^d2e2 =f2^f2|g8|_B2A2 ^G2A2|=f2e2 _e2d2|^cd^de =fe_ed|G8|^A2B2 =c2^c2|_e2d2 ^G2=G2|c^cd^d e2=f2|G8|]"])])
P['12accpf']=('Eb','4/4','1/8',[(G,["[G=Be]2[Gce]2 [^FAd]2[GBd]2|[=EGc]4 [FAc]4|=A2B2 =B2c2|[G=Bd]8|[_GBe]2[FBd]2 [=EBc]2[FAc]2|e=ed_d c2=B2|[^Fc]4 [G=B]4|[EGc]8|]"]),(F,["G,,2G,2 =A,2B,2|C,2C2 F,2F2|^F,2G,2 G,2_A,2|[G,,G,]8|_G,2F,2 C,2F,2|=B,,2C,2 _D,2=D,2|=A,,2D,2 G,,2G,2|[C,,C,]8|]"])])
tk=verovio.toolkit();tk.setResourcePath('/tmp/vv/verovio/data')
tk.setOptions({'pageWidth':2100,'pageHeight':2970,'scale':50,'adjustPageHeight':False,'inputFrom':'musicxml','svgViewBox':True,'footer':'none','header':'none','breaks':'encoded'})
for k,(K,M,L,s) in P.items():
    ok=tk.loadData(xml(K,M,L,s));open(k+'.svg','w').write(tk.renderToSVG(1));print(k,ok,tk.getPageCount())
