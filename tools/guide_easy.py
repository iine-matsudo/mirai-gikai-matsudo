#!/usr/bin/env python3
"""ガイド系ページ（about/shikumi/seigan）に やさしく/くわしく・ふりがな切替と図を追加する。
やさしい版の文は EASY に書き、ふりがなは make_ruby と同じ方式で生成して埋め込む。"""
import html, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools/py'))
import pykakasi
k = pykakasi.kakasi()
custom = {'松戸':'まつど','請願':'せいがん','陳情':'ちんじょう','議会':'ぎかい','議員':'ぎいん','市長':'しちょう','定例会':'ていれいかい','委員会':'いいんかい','採決':'さいけつ','議案':'ぎあん','予算':'よさん','条例':'じょうれい','傍聴':'ぼうちょう','招集告示日':'しょうしゅうこくじび','趣旨':'しゅし','署名':'しょめい','押印':'おういん','事務局':'じむきょく','紹介':'しょうかい','審査':'しんさ','結論':'けつろん','要望':'ようぼう','意見':'いけん','原典':'げんてん','解説':'かいせつ','質問':'しつもん','一般質問':'いっぱんしつもん','分野':'ぶんや','会期':'かいき','決算':'けっさん','認定':'にんてい','補正':'ほせい','指定管理':'していかんり','執行部':'しっこうぶ','本会議':'ほんかいぎ','付託':'ふたく','質疑':'しつぎ','提案':'ていあん','理由':'りゆう','説明':'せつめい','役割':'やくわり','選挙':'せんきょ','任期':'にんき','常任':'じょうにん','総務財務':'そうむざいむ','健康福祉':'けんこうふくし','教育環境':'きょういくかんきょう','建設経済':'けんせつけいざい','福祉':'ふくし','医療':'いりょう','教育':'きょういく','環境':'かんきょう','道路':'どうろ','産業':'さんぎょう','運営':'うんえい','広報':'こうほう','特別':'とくべつ','市民':'しみん','関わり方':'かかわりかた','中継':'ちゅうけい','会議録':'かいぎろく','検索':'けんさく','書面':'しょめん','伝える':'つたえる','発行':'はっこう','目的':'もくてき','使い方':'つかいかた','予定':'よてい','要望先':'ようぼうさき','誤り':'あやまり','指摘':'してき','改善':'かいぜん','参考':'さんこう','今後':'こんご','次回':'じかい','追加':'ついか','検討':'けんとう','個人':'こじん','更新':'こうしん','過去':'かこ','少し':'すこし','無理':'むり','賛否':'さんぴ','表示':'ひょうじ','過程':'かてい','答弁':'とうべん','要約':'ようやく','段階':'だんかい','通告':'つうこく','一覧':'いちらん','掲載':'けいさい','反映':'はんえい','結果':'けっか','公式':'こうしき','非公式':'ひこうしき','有志':'ゆうし','政党':'せいとう','仕組み':'しくみ','全国':'ぜんこく','自治体':'じちたい','正確':'せいかく','内容':'ないよう','確認':'かくにん','出典':'しゅってん','履歴':'りれき','評価':'ひょうか','事実':'じじつ','把握':'はあく','時間':'じかん','専門用語':'せんもんようご','数字':'すうじ','段階':'だんかい','飛べる':'とべる','誰':'だれ','何':'なに','遡れる':'さかのぼれる','切り替える':'きりかえる','詳しさ':'くわしさ','概要':'がいよう','気になる':'きになる','読み':'よみ','子ども':'こども','学んでいる':'まなんでいる','関心':'かんしん','防災':'ぼうさい','絞り込めます':'しぼりこめます','確かめる':'たしかめる','該当':'がいとう','直接':'ちょくせつ','開けます':'ひらけます','質問できます':'しつもんできます','回答':'かいとう','書かれていない':'かかられていない','答えられない':'こたえられない','場合':'ばあい','個人情報':'こじんじょうほう','入力':'にゅうりょく','要望を伝えたい':'ようぼうをつたえたい','違い':'ちがい','必要':'ひつよう','受理':'じゅり','文書表':'ぶんしょひょう','全議員':'ぜんぎいん','配られ':'くばられ','出します':'だします','不要':'ふよう','原則':'げんそく','行われません':'おこなわれません','使い分け':'つかいわけ','締切':'しめきり','各':'かく','過ぎると':'すぎると','認めた':'みとめた','除き':'のぞき','次期':'じき','随時':'ずいじ','受け付けています':'うけつけています','決まります':'きまります','提出前':'ていしゅつまえ','確実':'かくじつ','書き方':'かきかた','提出方法':'ていしゅつほうほう','日本語':'にほんご','簡潔':'かんけつ','求める':'もとめる','年月日':'ねんがっぴ','住所':'じゅうしょ','記名':'きめい','事前':'じぜん','相談':'そうだん','引き受けて':'ひきうけて','署名簿':'しょめいぼ','原本':'げんぽん','各ページ':'かくぺーじ','件名':'けんめい','要旨':'ようし','公文書':'こうぶんしょ','情報公開':'じょうほうこうかい','制度':'せいど','対象':'たいしょう','氏名':'しめい','公開':'こうかい','注意':'ちゅうい','書式例':'しょしきれい','公式ページ':'こうしきぺーじ','審査の場':'しんさのば','説明できます':'せつめいできます','希望':'きぼう','過程':'かてい','程度':'ていど','陳述':'ちんじゅつ','機会':'きかい','設けられます':'もうけられます','代理人':'だいりにん','選任届':'せんにんとどけ','提出先':'ていしゅつさき','問い合わせ':'といあわせ','根本':'ねもと','議会棟':'ぎかいとう','電話':'でんわ','議事調査課':'ぎじちょうさか','詳細':'しょうさい','手続き':'てつづき','作成':'さくせい','変更':'へんこう','方向':'ほうこう','示します':'しめします','適正':'てきせい','確かめる':'たしかめる','執行機関':'しっこうきかん','沿って':'そって','実際':'じっさい','進めます':'すすめます','対等':'たいとう','立場':'たちば','けん制':'けんせい','仕組み':'しくみ','年間':'ねんかん','流れ':'ながれ','開く':'ひらく','必要に応じて':'ひつようにおうじて','臨時会':'りんじかい','おおむね':'おおむね','会期':'かいき','当初予算':'とうしょよさん','決める':'きめる','重要':'じゅうよう','置かれます':'おかれます','中心':'ちゅうしん','前年度':'ぜんねんど','給与改定':'きゅうよかいてい','指定':'してい','多くなります':'おおくなります','日程':'にってい','毎回':'まいかい','公表':'こうひょう','決まるまで':'きまるまで','出され':'だされ','議案集':'ぎあんしゅう','掲載':'けいさい','招集日':'しょうしゅうび','急ぐ':'いそぐ','先':'さき','決まる':'きまる','先議':'せんぎ','市政全般':'しせいぜんぱん','分野別':'ぶんやべつ','詳しく':'くわしく','最終日':'さいしゅうび','全議員':'ぜんぎいん','可決':'かけつ','否決':'ひけつ','個人':'こじん','年度途中':'ねんどとちゅう','増減':'ぞうげん','制定':'せいてい','改正':'かいせい','公共施設':'こうきょうしせつ','運営':'うんえい','民間団体':'みんかんだんたい','任せる':'まかせる','相手':'あいて','決定':'けってい','種類':'しゅるい','総務':'そうむ','財政':'ざいせい','保健':'ほけん','まちづくり':'まちづくり','全般':'ぜんぱん','協議':'きょうぎ','意見調整':'いけんちょうせい','企画':'きかく','編集':'へんしゅう','自由':'じゆう','全員':'ぜんいん','開催':'かいさい','傍聴できます':'ぼうちょうできます','方法':'ほうほう','結果':'けっか','議会だより':'ぎかいだより','発行':'はっこう'}
pat = re.compile('(' + '|'.join(sorted(custom, key=len, reverse=True)) + ')')

def ruby(text):
    out = []
    for part in pat.split(text):
        if not part:
            continue
        if part in custom:
            out.append(f"<ruby>{html.escape(part)}<rt>{custom[part]}</rt></ruby>")
            continue
        for item in k.convert(part):
            orig, hira = item['orig'], item['hira']
            if re.search(r'[一-龯々]', orig) and orig != hira:
                out.append(f"<ruby>{html.escape(orig)}<rt>{html.escape(hira)}</rt></ruby>")
            else:
                out.append(html.escape(orig))
    return ''.join(out)

def flow(steps, alt):
    boxes = []
    x = 6
    for s in steps:
        w = max(64, 16 + len(s) * 15)
        boxes.append(f'<g><rect x="{x}" y="14" width="{w}" height="40" rx="10" fill="#0f766e"/><text x="{x+w/2}" y="39" text-anchor="middle" font-size="14" fill="#fff">{html.escape(s)}</text></g>')
        x += w
        if s != steps[-1]:
            boxes.append(f'<text x="{x+7}" y="39" text-anchor="middle" font-size="16" fill="#115e59">→</text>')
            x += 18
    return f'<svg class="fig" viewBox="0 0 {x+6} 68" role="img" aria-label="{html.escape(alt)}">' + ''.join(boxes) + '</svg>'

def cal(months, alt):
    boxes = []
    x = 6
    for m, label in months:
        boxes.append(f'<g><rect x="{x}" y="10" width="76" height="56" rx="8" fill="#fff" stroke="#0f766e" stroke-width="2"/><rect x="{x}" y="10" width="76" height="20" rx="8" fill="#0f766e"/><text x="{x+38}" y="25" text-anchor="middle" font-size="13" fill="#fff">{m}</text><text x="{x+38}" y="52" text-anchor="middle" font-size="12" fill="#1f2937">{label}</text></g>')
        x += 88
    return f'<svg class="fig" viewBox="0 0 {x} 76" role="img" aria-label="{html.escape(alt)}">' + ''.join(boxes) + '</svg>'

# ページ名 -> セクション順に (図SVG, やさしい文)
EASY = {
'about.html': [
  (flow(['議案','やさしい解説','原典で確認'], '議案から解説、原典確認への流れ'),
   '市議会で決めようとしていることを、短い時間で分かるようにするサイトです。議案ごとに「やさしく」と「くわしく」の説明があり、元の公式PDFにもすぐ飛べます。市民有志の非公式サイトで、説明はAIの下書きです。'),
  (flow(['会期を選ぶ','議案か一般質問','やさしく読む'], '使い方の流れ'),
   '上のメニューで会期を選び、「議案」か「一般質問」を切り替えます。まず「やさしく」で全体をつかみ、気になるものだけ「くわしく」を読みましょう。漢字が読みにくいときは「ふりがな」を押してください。'),
  (cal([('12月','採決結果'),('3月','次の定例会'),('その後','少しずつ追加')], '今後の予定'),
   '12月24日の採決結果を載せます。次は3月定例会から一般質問の一覧を載せ、議員ごとの賛否なども検討します。個人で運営しているので、ゆっくりしたペースです。'),
  (flow(['気づいたこと','Xで送る','改善の参考に'], '要望の送り方'),
   '機能の要望や、説明の間違いの指摘は、Xの「いいね松戸市」へ送ってください。'),
],
'shikumi.html': [
  (flow(['市民','選挙','議員と市長'], '市民が議員と市長を選ぶ図'),
   '市民は選挙で市議会議員と市長を選びます。議会は予算や条例を決め、市長は決まったことに沿って市政を進めます。任期はどちらも4年です。'),
  (cal([('3月','当初予算'),('6月','補正・条例'),('9月','決算'),('12月','補正など')], '定例会は年4回'),
   '定例会は年に4回、3月・6月・9月・12月に開かれます。3月は新年度の予算、9月は前年度の決算が中心です。'),
  (flow(['提案','一般質問','委員会審査','採決'], '議案が決まるまでの流れ'),
   '議案が出され、議員が質問し、委員会で詳しく調べ、最後に全議員で採決します。このサイトの解説は、議案が出た段階で載せます。'),
  (flow(['総務財務','健康福祉','教育環境','建設経済'], '4つの常任委員会'),
   '委員会は分野ごとに4つあります。議案は担当の委員会で詳しく審査されます。'),
  (flow(['傍聴','請願・陳情','議会だより'], '市民の関わり方'),
   '会議は傍聴でき、インターネット中継もあります。要望は請願・陳情で伝えられます。'),
],
'seigan.html': [
  (flow(['請願','紹介議員あり','審査と結論'], '請願の流れ'),
   '請願は紹介議員が必要です。委員会で審査され、議会としての結論が出ます。陳情は紹介議員が不要で、全議員に配られますが、原則として審査はありません。'),
  (cal([('請願','告示2日前正午'),('陳情','いつでも')], '締切'),
   '請願の締切は、定例会の招集告示日の2日前の正午までです。陳情はいつでも出せます。'),
  (flow(['書く','紹介議員','事務局へ提出'], '提出の流れ'),
   'A4の紙に、趣旨・日付・住所・署名を書きます。請願は紹介議員の署名も必要です。書けたら市議会事務局へ出します。'),
  (flow(['委員会','3分ほど説明'], '趣旨説明'),
   '請願を審査する委員会で、希望すれば3分ほど自分の言葉で説明できます。'),
  (flow(['市議会事務局','議会棟1階'], '提出先'),
   '提出先は松戸市議会事務局（議会棟1階）です。書式例は公式ページからダウンロードできます。'),
],
}

CSS = """
  .controls { display:flex; gap:8px; flex-wrap:wrap; margin-bottom:12px; }
  .controls button { min-height:44px; padding:8px 16px; border-radius:999px; border:1px solid var(--main); background:#fff; color:var(--main-dark); font-size:14px; cursor:pointer; }
  .controls button[aria-pressed="true"] { background:var(--main); color:#fff; }
  .controls button:focus-visible { outline:3px solid #f59e0b; outline-offset:2px; }
  .fig { width:100%; height:auto; margin:4px 0 10px; }
  rt { font-size:0.55em; }
  .easy-text { font-size:16px; line-height:2; }
"""

JS = """
<script>
(function(){
  var mode='easy', rubyOn=false;
  function apply(){
    document.querySelectorAll('.easy').forEach(function(e){e.style.display=(mode==='easy')?'':'none';});
    document.querySelectorAll('.detail').forEach(function(e){e.style.display=(mode==='detail')?'':'none';});
    document.querySelectorAll('[data-mode]').forEach(function(b){b.setAttribute('aria-pressed', b.dataset.mode===mode?'true':'false');});
    document.getElementById('rubyBtn').setAttribute('aria-pressed', rubyOn?'true':'false');
    document.querySelectorAll('.rt').forEach(function(e){e.innerHTML = rubyOn ? e.dataset.ruby : e.dataset.plain;});
  }
  document.querySelectorAll('[data-mode]').forEach(function(b){b.addEventListener('click',function(){mode=b.dataset.mode;apply();});});
  document.getElementById('rubyBtn').addEventListener('click',function(){rubyOn=!rubyOn;apply();});
  apply();
})();
</script>
"""

CONTROLS = """<div class="controls" role="group" aria-label="表示の切り替え">
<button type="button" data-mode="easy" aria-pressed="true">やさしく</button>
<button type="button" data-mode="detail" aria-pressed="false">くわしく</button>
<button type="button" id="rubyBtn" aria-pressed="false">ふりがな</button>
</div>
"""

root = pathlib.Path(__file__).resolve().parent.parent / 'public'
for name, sections in EASY.items():
    p = root / name
    h = p.read_text(encoding='utf-8')
    if 'class="controls"' in h:
        print(name, 'already done'); continue
    h = h.replace('</style>', CSS + '</style>')
    h = h.replace('<main>\n', '<main>\n' + CONTROLS)
    parts = h.split('<section>')
    assert len(parts) - 1 == len(sections), (name, len(parts)-1, len(sections))
    out = [parts[0]]
    for i, part in enumerate(parts[1:]):
        fig, text = sections[i]
        # 見出しの直後に やさしく ブロックを入れ、残りを detail で包む
        m = re.match(r'(\s*<h2>.*?</h2>\n)', part, re.S)
        head, rest = m.group(1), part[m.end():]
        easy = (f'<div class="easy">{fig}<p class="easy-text rt" '
                f'data-plain="{html.escape(text, quote=True)}" '
                f'data-ruby="{html.escape(ruby(text), quote=True)}">{html.escape(text)}</p></div>\n')
        # rest は </section> まで含む
        rest = rest.replace('</section>', '</div>\n</section>', 1)
        out.append('<section>' + head + easy + '<div class="detail">\n' + rest)
    h = ''.join(out)
    h = h.replace('</body>', JS + '</body>')
    p.write_text(h, encoding='utf-8')
    print(name, 'ok')
