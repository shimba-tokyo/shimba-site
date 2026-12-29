# shimba.tokyo のサイト

会社ホームページ https://shimba.tokyo/ の元ファイルです。

## しくみ

- `main` ブランチに保存（Commit）されると、Netlify が自動で https://shimba.tokyo/ に反映します。目安は 1〜2 分。
- 公開されるのは `public/` の中だけです。ビルド（変換）はなく、HTML をそのまま配ります。
- このリポジトリは**公開**です。パスワード、まだ出していない情報、下書きのつもりの文章は置かないでください。

## どのページがどのファイルか

| ページ | ファイル |
| --- | --- |
| トップ https://shimba.tokyo/ | `public/index.html` |
| 採用情報 /recruit | `public/recruit.html` |
| 感情 /stores/kanjo | `public/stores/kanjo.html` |
| 根深 /stores/nebuka | `public/stores/nebuka.html` |
| 終りの季節 /stores/owari | `public/stores/owari.html` |
| 積日 /stores/sekijitsu | `public/stores/sekijitsu.html` |
| makimaki /stores/makimaki | `public/stores/makimaki.html` |
| 求人詳細 /jobs/… | `jobs.json` を直して `python3 build_jobs.py` を実行（`public/jobs/*.html`、`sitemap.xml`、`robots.txt` が作り直される） |
| 画像 | `public/images/` |
| 店舗ページ共通の見た目・動き | `public/stores/store.css`、`public/stores/common.js` |

## GitHub の画面で直すとき

1. 上の表のファイルを開き、右上の鉛筆マーク（Edit）を押す。
2. 直したら右上の「Commit changes」を押し、何を直したか一行書いて、もう一度「Commit changes」。
3. 1〜2 分で https://shimba.tokyo/ に反映されます。Netlify にログインする必要はありません。

文章は日本語・英語・繁体字・簡体字の 4 言語分を、同じタグの `data-ja` `data-en` `data-zh-tw` `data-zh-cn` に持っています。
タグの中身（画面に最初に出る日本語）と `data-ja` は同じ文にし、英語・中国語も一緒に直してください。

間違えたときは、GitHub の「History」から前の版に戻せます。

## 求人の運用

- 募集を止めた職種は `jobs.json` から消して再生成する（古い求人を残すと Google の評価が下がります）。
- `valid_through`（掲載期限）は、期限が来る前に延ばす。
- 給与などの条件を変えたら、求人サイト側と必ず揃える。
