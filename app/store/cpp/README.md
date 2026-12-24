# カスタムプロダクトページ（2026-11-17 作成・審査前）

| ページ | 1枚目の見出し | URL（審査通過後に有効） |
|---|---|---|
| 合唱向け | 合唱の楽譜を、声域に合わせて移調。 | https://apps.apple.com/jp/app/id6830933661?ppid=9c91a266-25b9-4abf-8495-e19d22ac661a |
| 弾き語り向け | 歌いやすいキーに、写真1枚で。 | https://apps.apple.com/jp/app/id6830933661?ppid=eec984dd-0b4f-4e0d-8e8e-82cfa578ae38 |
| 講師向け | 生徒の声に合わせて、楽譜をすぐ移調。 | https://apps.apple.com/jp/app/id6830933661?ppid=759a9730-8970-48da-a1b1-74d15cb7c7dc |

使い方：Instagram・合唱団への紹介・講師向けチラシなど、相手に合わせてリンクを使い分ける。Apple Ads（Advanced）では広告グループごとに割り当てる。
審査提出：Actions → ASC custom product pages → step: submit

## 卒業式の合唱（下書き 2026-12-24・未提出）
画像は `graduation/`、紹介文は `app/scripts/asc-cpp.py` の PAGES。ストアに下書き登録済み（12/25 0:20、ppid=49b70898-1fe3-4719-9a99-4104425a7e8c、未提出）。
1/8以降、本田さんの了解後に Actions → ASC custom product pages → page: graduation で submit。

### 検索キーワードの割り当て（広告費なしで検索結果に専用ページを出す）
- step: keywords ＝ 確認だけ、step: assign ＝ 割り当て（対応表は `asc-cpp.py` の KEYWORDS）。
- 卒業式ページ：卒業式・卒業ソングを割り当て（審査に通るまで表に出ない）。
- 弾き語り・合唱ページは公開中で、割り当てるとすぐ表に出る。1/7の検索順位の測定後、本田さんの了解を得てから。

### 卒業式ページの画像の作り直し（12/25）
譜例は「蛍の光」（著作権保護期間満了・伴奏は自作）。`src/make-hotaru.py` → `make-hotaru.js` → `capture.js`（アプリで実際に−2移調） → `grad.py`。
紹介文は「配れる・団員に送れる」など配布をすすめる言い方をやめ、保存・印刷にそろえた。公開中の合唱・講師ページは次の更新時に反映する。
