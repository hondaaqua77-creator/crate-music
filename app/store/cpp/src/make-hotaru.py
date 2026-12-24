# 卒業式ページ用の譜例「蛍の光」（スコットランド民謡・明治14年の唱歌。著作権保護期間満了）。伴奏は自作
# 使い方: python3 make-hotaru.py 出力.svg （pip install verovio）
import sys,verovio
# イ長調。ドレミ → 音名
S={'s,':'E4','l,':'F#4','d':'A4','r':'B4','m':'C#5','s':'E5','l':'F#5'}
T={3:('half',1),2:('half',0),1.5:('quarter',1),1:('quarter',0),.5:('eighth',0)}
mel=["s,:1:ほ","d:1.5:た d:.5:る d:1:の m:1:ひ","r:1.5:か d:.5:り r:1:ま m:1:ど","d:1.5:の d:.5 m:1:ゆ s:1","l:3:き l:1:ふ","s:1.5:み m:.5:よ m:1:む d:1:つ","r:1.5:き d:.5:ひ r:1:か m:1:さ","d:1.5:ね l,:.5 l,:1:つ s,:1","d:3:つ l:1:い",
"s:1.5:つ m:.5:し m:1:か d:1:と","r:1.5:し d:.5:も r:1:す l:1:ぎ","s:1.5:の m:.5 m:1:と s:1","l:3:を l:1:あ","s:1.5:け m:.5:て m:1:ぞ d:1:け","r:1.5:さ d:.5:は r:1:わ m:1:か","d:1.5:れ l,:.5 l,:1:ゆ s,:1","d:3:く"]
I=('A2',['E4','A4','C#5']);V=('E2',['E4','G#4','B4']);IV=('D3',['F#4','A4','D5']);I6=('C#3',['E4','A4','C#5'])
bars=[None,(I,I6),(V,V),(I,I6),(IV,IV),(I6,I),(V,V),(I,V),(I,I),(I6,I),(V,IV),(I6,I),(IV,IV),(I6,I),(V,V),(I,V),(I,)]
def note(p,d,v,ly='',ch=0,slur='',beam=''):
    a=1 if '#' in p else 0;ty,dot=T[d]
    return f"<note>{'<chord/>' if ch else ''}<pitch><step>{p[0]}</step><alter>{a}</alter><octave>{p[-1]}</octave></pitch><duration>{int(d*2)}</duration><voice>{v}</voice><type>{ty}</type>{'<dot/>'*dot}{f'<notations><slur type=\"{slur}\" number=\"1\"/></notations>' if slur else ''}{f'<lyric><syllabic>single</syllabic><text>{ly}</text></lyric>' if ly else ''}</note>"
def rest(d,v):ty,dot=T[d];return f"<note><rest/><duration>{int(d*2)}</duration><voice>{v}</voice><type>{ty}</type>{'<dot/>'*dot}</note>"
def attr(cl):return f"<attributes><divisions>2</divisions><key><fifths>3</fifths></key><time><beats>4</beats><beat-type>4</beat-type></time><clef><sign>{cl[0]}</sign><line>{cl[1]}</line></clef></attributes>"
P=['','','']
for i,b in enumerate(mel):
    imp=' implicit="yes"' if i==0 else '';br='<print new-system="yes"/>' if i in(5,9,13) else '';end='<barline location="right"><bar-style>light-heavy</bar-style></barline>' if i==len(mel)-1 else ''
    ns=[n.split(':') for n in b.split()];o=''
    for j,n in enumerate(ns):
        ly=n[2] if len(n)>2 else '';nx=j+1<len(ns) and len(ns[j+1])<3;o+=note(S[n[0]],float(n[1]),1,ly,0,'start' if ly and nx else 'stop' if not ly else '')
    h=['','']
    if i==0:h=[rest(1,1),rest(1,1)]
    else:
        for c in bars[i]:
            d=3 if len(bars[i])==1 else 2
            if d==3:h[0]+=''.join(note(p,3,1,'',k) for k,p in enumerate(c[1]));h[1]+=note(c[0],3,1)
            else:h[0]+=rest(1,1)+''.join(note(p,1,1,'',k) for k,p in enumerate(c[1]));h[1]+=note(c[0],2,1)
    for k,(x,cl) in enumerate(((o,'G2'),(h[0],'G2'),(h[1],'F4'))):P[k]+=f'<measure number="{i}"{imp}>{br}{attr(cl) if i==0 else ""}{x}{end}</measure>'
g=lambda n,s:f'<part-group type="start" number="{n}"><group-symbol>{s}</group-symbol><group-barline>yes</group-barline></part-group>'
x=f'<?xml version="1.0"?><score-partwise version="3.1"><part-list><score-part id="P1"><part-name></part-name></score-part>{g(1,"brace")}<score-part id="P2"><part-name></part-name></score-part><score-part id="P3"><part-name></part-name></score-part><part-group type="stop" number="1"/></part-list>'+''.join(f'<part id="P{k+1}">{p}</part>' for k,p in enumerate(P))+'</score-partwise>'
tk=verovio.toolkit();tk.setOptions({'pageWidth':1900,'pageHeight':2450,'pageMarginLeft':20,'pageMarginRight':0,'pageMarginTop':0,'scale':50,'inputFrom':'musicxml','svgViewBox':True,'footer':'none','header':'none','breaks':'encoded','spacingSystem':14,'spacingStaff':9,'minLastJustification':0,'lyricSize':4.2,'lyricTopMinMargin':4})
assert tk.loadData(x);open(sys.argv[1],'w').write(tk.renderToSVG(1));print('pages',tk.getPageCount())
