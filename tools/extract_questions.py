#!/usr/bin/env python3
"""一般質問通告一覧PDFのテキスト（pdftotext -layout）から質問事項を抽出してJSONにする。
使い方: pdftotext -layout tuukoku.pdf tuukoku.txt && python3 tools/extract_questions.py tuukoku.txt > questions.json
"""
import re, sys, json

def fw(s):
    return s.translate(str.maketrans('０１２３４５６７８９', '0123456789'))

THEMES = [
    ('防災・災害', ['豪雨', '災害', '避難', '冠水', '浸水', 'アンダーパス', 'ハザード', '治水', '水害', '危機管理', '防災', '耐震', '罹災']),
    ('教育・子育て', ['学校', '教育', 'こども', '子ども', '子育て', '保育', '給食', '通園', '性教育', '教師', '児童', 'ＰＴＡ', '性暴力']),
    ('医療・福祉・健康', ['病院', '医療', '健康', '高齢者', '生活保護', '福祉', '救急', 'リンパ', '認知', '女性支援', '終活', '死後', '国民健康保険', 'アレルギー', '予防医療']),
    ('スポーツ・文化', ['マラソン', 'スポーツ', 'メタバース', '体育館', '庭球']),
    ('環境・農業', ['ごみ', '循環型', '動物', '農業', '就農', 'アスベスト', '街路樹', '水辺']),
    ('まちづくり・交通', ['まちづくり', '区画整理', '都市計画', '道路', '自転車', '駅', '公園', '団地', '再開発', '跡地', '立地適正化', '地域', '町会', '市民センター', '公共施設', '庁舎', '拠点', 'ゾーン３０', 'ベンチ', '真間川', '国分川', '遊具', '集会所', '聖地']),
]

def theme(title):
    for name, keys in THEMES:
        if any(k in title for k in keys):
            return name
    return '市政・財政・その他'

def clean(t):
    t = re.sub(r'[⑴⑵⑶⑷⑸⑹⑺⑻]', '', t)
    t = t.replace('質 問 事 項', '').replace('質問事項', '')
    t = re.sub(r'\s+', '', t)
    t = re.sub(r'について[ぁ-んァ-ヶー]{1,2}$', 'について', t)
    t = re.sub(r'(につい|につ)$', 'について', t)
    return t.strip()

text = open(sys.argv[1], encoding='utf-8').read()

# 索引から会派と頁を取る
PARTIES = ['政策実現フォーラム・社民', '松戸志政会', '清風まつど', '日本共産党', '公明党', '無所属', '立憲民主党', '国民民主党']
meta = {}
for line in text.splitlines()[:40]:
    compact = line.replace(' ', '').replace('　', '')
    for m in re.finditer(r'([０-９\d]+)(' + '|'.join(PARTIES) + r')([^０-９\d]{2,8}?)([０-９\d]+)(?=[０-９\d]|$)', compact):
        no = int(fw(m.group(1)))
        if 1 <= no <= 60 and no not in meta:
            meta[no] = {'party': m.group(2), 'page': int(fw(m.group(4)))}

parts = re.split(r'通告順位\s+([０-９\d]+)\s+通告者\s+([^\n]+)', text)
out = []
for i in range(1, len(parts), 3):
    no = int(fw(parts[i]))
    name = parts[i + 1].replace(' ', '').replace('　', '')
    items, cur = [], None
    for line in parts[i + 2].splitlines():
        left = line[:14]
        m = re.match(r'([１-９\d])\s+(.+)', left)
        if m:
            cur = m.group(2).strip()
            items.append(cur)
        elif cur is not None and line.startswith(' ') and left.strip() and len(line) - len(line.lstrip()) < 4:
            items[-1] += left.strip()
            cur = items[-1]
    if not items:  # 番号なし単独項目
        for line in parts[i + 2].splitlines():
            left = line[:14].strip()
            if left and '質問事項' not in left.replace(' ', '') and '備' not in left:
                items = [left]
                break
        # 続き行を足す
        lines = parts[i + 2].splitlines()
        for idx, line in enumerate(lines):
            if line[:14].strip() == items[0] and idx + 1 < len(lines):
                items[0] += lines[idx + 1][:14].strip()
                break
    cleaned = []
    for t in items:
        t = clean(t)
        if t:
            cleaned.append({'title': t, 'theme': theme(t)})
    out.append({'order': no, 'name': name, 'party': meta.get(no, {}).get('party', ''),
                'page': meta.get(no, {}).get('page'), 'items': cleaned})
print(json.dumps(out, ensure_ascii=False, indent=1))
