export NODE_PATH=$(npm root -g); cd /home/claude/debate/bench
(cd ac; cp ../det.js .; timeout 400 node det.js >/dev/null); timeout 900 node det.js >/dev/null
for s in ${1-s11 s12}; do (cd hold/$s; sed "s/pdf|jpg/jpg/" ../../det.js>det.js; timeout 600 node det.js>/dev/null); done; python3 dur.py > dur.txt; grep "'plain'" dur.txt; python3 score.py | tail -1; python3 key.py | tail -1
