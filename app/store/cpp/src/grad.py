#!/usr/bin/env python3
"""卒業式ページの画像を作る。素材は capture.js の出力（実際の移調結果）。
使い方: grad.py 元PDF キャプチャのフォルダ 出力フォルダ"""
import os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'scripts'))
import shot1 as A, shots234 as B
src, cap, out = sys.argv[1:4]
def page(p):
    t = os.path.join(cap, os.path.basename(p) + '_300'); subprocess.run(['pdftoppm', '-r', '300', '-png', '-singlefile', p, t], check=True); return Image.open(t + '.png').convert('RGB')
bf, af = page(src), page(os.path.join(cap, 'after_phone.pdf'))
U = bf.width / 744  # 744px 幅の下見での座標 → 300dpi
box = lambda *v: tuple(int(x * U) for x in v)
VOICE = box(40, 122, 292, 194)                       # 歌の段・最初の2小節
KS = [int(x * U) for x in (24, 3, 52, 52)]
SYS = box(34, 122, 292, 300)
W2 = {'6.9inch': (1320, 2868), '6.5inch': (1284, 2778)}

def voice(pg):  # 歌の段だけを切り出し、下の段へ続く縦線を消す
    c = pg.crop(VOICE); ImageDraw.Draw(c).rectangle((0, int(47 * U), int(14 * U), c.height), fill=B.WHITE); return c

def one(W, H):
    A.KEYSIG = KS
    return A.render(W, H, voice(bf), voice(af), A.VARIANTS['graduation'], ('歌も伴奏も、まとめて移調', ['歌', '右手', '左手', '全パート']))

def two(W, H):
    im, d, S = B.base(W, H, '伴奏も、全パート', 'まとめて移調。', '歌・右手・左手の音符と調号を一度に書き換え')
    y = S(680)
    for pg, tag, col in ((bf, '元の楽譜  ♯3つ', (150, 150, 158)), (af, 'CRATEで移調  ♯1つ', B.RED)):
        c = pg.crop(SYS); cw = W - S(120); sh = int(c.height * (cw - S(60)) / c.width)
        card = Image.new('RGB', (cw, sh + S(170)), B.WHITE); cd = ImageDraw.Draw(card); card.paste(c.resize((cw - S(60), sh), Image.LANCZOS), (S(30), S(140)))
        fn = B.f(B.SANS_B, S(50)); tw = cd.textlength(tag, font=fn); cd.rounded_rectangle((S(40), S(34), S(110) + tw, S(118)), S(42), fill=col); cd.text((S(75), S(42)), tag, font=fn, fill=B.WHITE)
        B.shadow_paste(im, card, (S(60), y), r=S(48)); y += card.height + S(70)
    return im.convert('RGB')

def three(W, H):
    im, d, S = B.base(W, H, '元の見た目のまま、', 'PDFに保存。', '印刷して、そのまま譜面台へ')
    ph = H - S(680) - S(330); pw = int(af.width * ph / af.height)
    if pw > W - S(120): pw = W - S(120); ph = int(af.height * pw / af.width)
    B.shadow_paste(im, af.resize((pw, ph), Image.LANCZOS), ((W - pw) // 2, S(680)), r=S(20), blur=40, off=30, alpha=130)
    d = ImageDraw.Draw(im); tf = B.f(B.SANS_B, S(56)); items = ['歌詞もそのまま', '新しい調を記入']; ws = [d.textlength(t, font=tf) + S(90) for t in items]; x = (W - sum(ws) - S(26)) / 2; yb = S(680) + ph + S(80)
    for t, w_ in zip(items, ws):
        d.rounded_rectangle((x, yb, x + w_, yb + S(130)), S(65), outline=B.WHITE, width=S(5)); d.text((x + S(45), yb + S(30)), t, font=tf, fill=B.WHITE); x += w_ + S(26)
    return im.convert('RGB')

def screen(W, H, shot, l1, l2, sub):
    im, d, S = B.base(W, H, l1, l2, sub)
    s = Image.open(os.path.join(cap, shot)).convert('RGB'); y = S(660); r = S(70); sw = W - S(200)
    s = s.resize((sw, int(s.height * sw / s.width)), Image.LANCZOS); s = s.crop((0, 0, sw, min(s.height, H - y + r)))
    B.shadow_paste(im, s, ((W - sw) // 2, y), r=r); return im.convert('RGB')

for tag, (W, H) in W2.items():
    for n, im in (('1_transpose', one(W, H)), ('2_parts', two(W, H)), ('3_pdf', three(W, H)), ('4_step', screen(W, H, 'phone_tp.png', '半音ずつ、', 'ちょうどいい高さへ。', '♭を押すたび、半音下がります'))):
        im.save(f'{out}/phone_{tag}_{n}.png', optimize=True)

def pad(shot, l1, l2, sub):
    W, H = 2064, 2752; im = Image.new('RGBA', (W, H), B.RED + (255,)); d = ImageDraw.Draw(im)
    B.ctext(d, 110, l1, B.f(B.SANS_B, 120), B.WHITE, W); B.ctext(d, 265, l2, B.f(B.SANS_B, 120), B.WHITE, W); B.ctext(d, 435, sub, B.f(B.SANS_M, 54), B.SUB, W)
    s = Image.open(os.path.join(cap, shot)).convert('RGB'); h = H - 560 - 60
    s = s.resize((int(s.width * h / s.height), h), Image.LANCZOS); B.shadow_paste(im, s, ((W - s.width) // 2, 560), r=40); return im.convert('RGB')
for n, a in {'1_transpose': ('pad_after.png', '卒業式の合唱、', '高すぎるなら。', '楽譜を撮って、みんなが歌えるキーに書き換え'), '2_step': ('pad_tp.png', '半音ずつ、', 'ちょうどいい高さへ。', '♭を押すたび、半音下がります'), '3_pdf': ('pad_pdf.png', '元の見た目のまま、', 'PDFに保存。', '印刷して、そのまま譜面台へ')}.items():
    pad(*a).save(f'{out}/pad_13inch_{n}.png', optimize=True)
