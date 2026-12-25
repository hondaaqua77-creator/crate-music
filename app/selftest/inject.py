# 使い方: inject.py index.html … 自動確認のコードを差し込む（CIの作業用コピーだけ）
import sys,base64,os
d=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1];s=open(p,encoding='utf8').read();end="})();\n</script>\n</body>"
assert s.count(end)==1
js=open(d+'/selftest.js',encoding='utf8').read().replace('__PDF__',base64.b64encode(open(d+'/score.pdf','rb').read()).decode())
import re
m=re.findall(r'function track\([^)]*\)\{',s);assert len(m)==1;s=s.replace(m[0],m[0]+'return;')  # 計測しない
open(p,'w',encoding='utf8').write(s.replace(end,js+end))
