#!/usr/bin/env python3
"""bills.json の title/easy/detail にふりがな（titleRuby等）を付ける。
使い方: pip install pykakasi した環境で python3 tools/make_ruby.py
固有名詞や誤読しやすい語は custom に追加する。
"""
import json, html, re, pathlib
import pykakasi

k = pykakasi.kakasi()
custom = {
    '和名ケ谷': 'わなかや', '北山会館': 'きたやまかいかん', '松戸': 'まつど',
    '新松戸': 'しんまつど', '敬老祝金': 'けいろうしゅくきん', '弔慰金': 'ちょういきん',
    '斎苑': 'さいえん', '焼却': 'しょうきゃく', '擁護': 'ようご', '鋸南': 'きょなん',
    '松ケ丘': 'まつがおか', '施行': 'せこう', '事業会計': 'じぎょうかいけい',
    '同組合': 'どうくみあい', '組合': 'くみあい', '市町村': 'しちょうそん',
    '金額': 'きんがく', '表': 'ひょう', '額': 'がく', '充て': 'あて', '調査書': 'ちょうさしょ',
    '地縁団体': 'ちえんだんたい', '歳入歳出': 'さいにゅうさいしゅつ', '実質収支': 'じっしつしゅうし',
}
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

root = pathlib.Path(__file__).resolve().parent.parent
for path in (root / 'data/bills.json', root / 'public/bills.json'):
    d = json.loads(path.read_text(encoding='utf-8'))
    for e in d.get('changelog', []):
        e['textRuby'] = ruby(e['text'])
    for s in d['sessions']:
        s['labelRuby'] = ruby(s['label'])
        for b in s['bills']:
            b['titleRuby'] = ruby(b['title'])
            b['easyRuby'] = ruby(b['easy'])
            b['detailRuby'] = ruby(b['detail'])
            b['categoryRuby'] = ruby(b['category'])
            b['statusRuby'] = ruby(b['status'])
            b['tagsRuby'] = [ruby(t) for t in b.get('tags', [])]
            b['sourceLabelRuby'] = ruby(b['sourceLabel'])
            if b.get('extraSourceLabel'):
                b['extraSourceLabelRuby'] = ruby(b['extraSourceLabel'])
            if b.get('kind'):
                b['kindRuby'] = ruby(b['kind'])
        for q in s.get('questions', []):
            q['nameRuby'] = ruby(q['name'])
            q['partyRuby'] = ruby(q['party'])
            for i in q['items']:
                i['titleRuby'] = ruby(i['title'])
                i['themeRuby'] = ruby(i['theme'])
    path.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('ruby ok')
