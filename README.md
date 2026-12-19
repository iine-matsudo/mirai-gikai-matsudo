# みらい議会＠松戸市

松戸市議会の議案を「やさしく」「くわしく」の2段階で解説する、市民有志による非公式サイト。
Cloudflare Workers + 静的配信で、無料枠のみで運用する。

公開URL: https://mirai-gikai-matsudo.iine-matsudo.workers.dev

> 議案解説はAIによる下書きです。正確な内容は各議案の原典リンクで確認してください。

## 構成

- `public/` … 静的サイト（index.html + bills.json + og.png + sitemap.xml + robots.txt）
- `src/index.js` … Worker。`/api/chat` だけを処理する
  - チャットは Gemini（無料枠）を主、Workers AI を従とするフォールバック
  - Geminiキー未登録の間は Workers AI のみで回答する
  - 両方上限なら復活時刻つきメッセージ（Cloudflare朝9時 / Gemini17時・夏16時）
- `data/bills.json` … 議案データの原本。更新したら `public/bills.json` にもコピーする
  - `sessions` 配列に会期ごとの議案を持つ（会期アーカイブ対応）
  - 各議案に `category`（分野絞り込み用）、`tags`、`sourceUrl`（原典PDFの該当ページ）、`status`（審議状況）を持つ
  - `sourceChecked`（出典確認日）と `changelog`（更新履歴）をサイトに表示する
- `wrangler.toml` … 設定。APIキーは書かない

## デプロイ

GitHub連携（Cloudflare Workers Builds）で、`main` への push で自動デプロイされる。
手動の場合は `npx wrangler deploy`。

Gemini APIキーを登録する場合（課金は有効化しない）:

```sh
npx wrangler secret put GEMINI_API_KEY
```

## 議案の追加運用（四半期ごと）

1. 松戸市議会ページで新しい定例会の提出議案を確認
2. 議案集PDFを取得し、解説（やさしく／くわしく）を下書き。原典PDFの該当ページを `sourceUrl` に入れる
3. 数字と結論を原典と照合する
4. `data/bills.json` の `sessions` に新しい会期を追加 → `public/bills.json` にコピー → push（自動デプロイ）
5. 採決日の後に公式審議結果を確認し、各議案の `status` と `changelog`、`sourceChecked` を更新して push

## 注意

- これは政党チームみらいが運営しているものではない旨をサイトに表示している
- 無料枠の条件は変わることがある
