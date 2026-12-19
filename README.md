# みらい議会＠松戸市（Cloudflare構成・試作）

Cloudflare Workers + 静的配信で動く試作。サーバー管理なし、無料枠のみで運用する前提。

> 現在は非公開の試作です。議案解説はAIによる下書きで、公開前に原典PDFとの照合が必要です。

## 構成

- `public/` … 静的サイト（index.html + bills.json）。静的資産のリクエストは無料・無制限
- `src/index.js` … Worker。`/api/chat` だけを処理する
  - チャットは Gemini（無料枠）を主、Workers AI を従とするフォールバック
  - 両方上限なら復活時刻つきメッセージ（Cloudflare朝9時 / Gemini17時・夏16時）
  - KVバインディング `CHAT_CACHE` があれば短い質問の回答を30日キャッシュ
- `data/bills.json` … 議案データの原本。更新したら `public/bills.json` にもコピーする
- `wrangler.toml` … 設定。APIキーは書かない

## ローカル確認

```sh
npx wrangler dev
```

## 公開手順（ほりこしのアカウントが必要）

1. Cloudflareアカウント作成（無料、カード不要）
2. `npx wrangler login` → `npx wrangler deploy`
   → `mirai-gikai-matsudo.<アカウント名>.workers.dev` で公開される
3. Google AI StudioでGemini APIキーを発行（**課金は有効化しない**）
4. `npx wrangler secret put GEMINI_API_KEY` で登録
5. （任意）KVキャッシュ有効化: `npx wrangler kv namespace create CHAT_CACHE`
   → 発行IDを wrangler.toml のコメント部分に入れて再デプロイ
6. （任意）eu.org等の無料サブドメインを取得できたらCloudflare DNSに載せてカスタムドメイン設定

## 議案の追加運用（四半期ごと）

1. 松戸市議会ページで新しい定例会の提出議案を確認
2. 議案集PDFを取得し、解説（やさしく／くわしく）を下書き
3. ほりこしが数字と結論を確認
4. `data/bills.json` を更新 → `public/bills.json` にコピー → `wrangler deploy`
5. 採決日（会期最終日）の後に審議結果を status に反映して再デプロイ

## 注意

- これは政党チームみらいが運営しているものではない旨をサイトに表示している
- 本家フォーク要件（ロゴ・色・画像差し替え、ソース公開リンク）に対応済みの見た目にする
- 無料枠の条件は変わることがある。公開前に各サービスの最新条件を確認する
