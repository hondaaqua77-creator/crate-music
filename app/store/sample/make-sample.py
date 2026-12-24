# 付属サンプル「歓喜の歌」（ベートーヴェン 交響曲第9番より・詩 シラー。いずれも著作権保護期間満了。変ホ長調への移調と伴奏は自作）を浄書する
# 使い方: pip install verovio → python3 make-sample.py → node make-sample.js
import re,verovio
KS=-3;FL='BEA'
T={3:('half',1),2:('half',0),1.5:('quarter',1),1:('quarter',0),.5:('eighth',0)}
def L(notes,words):
    out=[];w=words.split()
    for b in notes.split('|'):
        bar=[]
        for n in b.split():
            p,d=n.split(':');tie=p.startswith('~');p=p.lstrip('~');bar.append(f"{p} {d}"+('' if tie else ' '+w.pop(0)))
        out.append('|'.join(bar))
    assert not w;return out
A='G4:1 G4:1 Ab4:1 Bb4:1|Bb4:1 Ab4:1 G4:1 F4:1|Eb4:1 Eb4:1 F4:1 G4:1|';E1='G4:1.5 F4:.5 F4:2';E2='F4:1.5 Eb4:.5 Eb4:2'
mel=L(A+E1,'フロイ デ シェー ネル ゲッ テル フン ケン トホ テル アウス エ リー ジ ウム')+L(A+E2,'ヴィル ベ トレー テン フォイ エル トルン ケン ヒム リ シェ ダイン ハイ リヒ トゥム')+L('F4:1 F4:1 G4:1 Eb4:1|F4:1 G4:.5 ~Ab4:.5 G4:1 Eb4:1|F4:1 G4:.5 ~Ab4:.5 G4:1 F4:1|Eb4:1 F4:1 Bb3:2','ダイ ネ ツァウ ベル ビン デン ヴィー デル ヴァス ディー モー デ シュトレン ゲ タイルト')+L(A+E2,'アル レ メン シェン ヴェル デン ブリュー デル ヴォー ダイン ザンフ テル フリュー ゲル ヴァイルト')
I='Eb3+Bb3 2';V='Bb2+F3 2';V7='Bb2+Ab3 2';IV='Eb3+G3 2'
lh=['|'.join(x) for x in [(I,I),(V7,V),(IV,I),(I,V), (I,I),(V7,V),(IV,I),(V7,IV), (V,I),(V7,I),(V7,I),(IV,V), (I,I),(V7,V),(IV,I),(V7,IV)]]
def note(tok,staff,voice,part):
    a=tok.split(' ');d=float(a[1]);ly=a[2] if len(a)>2 else '';syl='begin' if ly.endswith('-') else 'single';ly=ly.rstrip('-');ty,dot=T[d];o=''
    for i,p in enumerate(a[0].split('+')):
        o+=f"<note>{'<chord/>' if i else ''}<pitch><step>{p[0]}</step><alter>{-1 if p[0] in FL else 0}</alter><octave>{p[-1]}</octave></pitch><duration>{int(d*2)}</duration><voice>{voice}</voice><type>{ty}</type>{'<dot/>'*dot}{f'<staff>{staff}</staff>' if staff else ''}{f'<lyric><syllabic>{syl}</syllabic><text>{ly}</text></lyric>' if ly else ''}</note>"
    return o
def attr(cl,n):return f"<attributes><divisions>2</divisions><key><fifths>{KS}</fifths></key><time><beats>4</beats><beat-type>4</beat-type></time>{f'<staves>{n}</staves>' if n>1 else ''}{cl}</attributes>"
P1='';P2=''
for i,(m,l) in enumerate(zip(mel,lh)):
    br='<print new-system="yes"/>' if i and i%4==0 else '';bar='<barline location="right"><bar-style>light-heavy</bar-style></barline>' if i==15 else ''
    P1+=f'<measure number="{i+1}">{br}'+(attr('<clef><sign>G</sign><line>2</line></clef>',1) if not i else '')+''.join(note(x,0,1,1) for x in m.split('|'))+bar+'</measure>'
    P2+=f'<measure number="{i+1}">{br}'+(attr('<clef><sign>F</sign><line>4</line></clef>',1) if not i else '')+''.join(note(x,0,1,2) for x in l.split('|'))+bar+'</measure>'
x=f'<?xml version="1.0"?><score-partwise version="3.1"><part-list><part-group type="start" number="1"><group-symbol>brace</group-symbol><group-barline>yes</group-barline></part-group><score-part id="P1"><part-name></part-name></score-part><score-part id="P2"><part-name></part-name></score-part><part-group type="stop" number="1"/></part-list><part id="P1">{P1}</part><part id="P2">{P2}</part></score-partwise>'
tk=verovio.toolkit();tk.setOptions({'pageWidth':1900,'pageHeight':2300,'pageMarginLeft':40,'pageMarginRight':0,'pageMarginTop':0,'scale':50,'inputFrom':'musicxml','svgViewBox':True,'footer':'none','header':'none','breaks':'encoded','spacingSystem':16,'minLastJustification':0,'lyricSize':3.1,'lyricTopMinMargin':4.5})
assert tk.loadData(x);open('/tmp/sample.svg','w').write(tk.renderToSVG(1));print(tk.getPageCount())
