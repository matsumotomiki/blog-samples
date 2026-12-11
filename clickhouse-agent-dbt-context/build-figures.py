#!/usr/bin/env python3
"""記事の図（SVG）を figures.html に書き出す。座標は幅 920 の中で決めている。"""
YEL, BG, INK, CARD, WHITE, SUB, DIM, EDGE = '#FBFF56', '#151515', '#161600', '#2b2b2b', '#ffffff', '#c4c4c4', '#7a7a7a', '#5c5c5c'


def card(x, y, w, h, title, sub, kind='plain'):
    cx = x + w // 2
    if kind == 'strong':
        box = f'<rect x="{x+3}" y="{y+3}" width="{w-6}" height="{h-6}" rx="20" fill="{BG}" stroke="{YEL}" stroke-width="6"/>'
        tcls = 't a'
    elif kind == 'ghost':
        box = f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" rx="20" fill="none" stroke="{DIM}" stroke-width="4" stroke-dasharray="14 10"/>'
        tcls = 't b s'
    else:
        box = f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" rx="20" fill="{CARD}" stroke="{EDGE}" stroke-width="3"/>'
        tcls = 't b'
    return f'''{box}
<text x="{cx}" y="{y+h//2-10}" class="{tcls}">{title}</text>
<text x="{cx}" y="{y+h//2+44}" class="t s">{sub}</text>'''


def down(x, y1, y2, color=YEL):
    return f'''<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2-24}" stroke="{color}" stroke-width="6"/>
<path d="M{x-18} {y2-28} L{x} {y2} L{x+18} {y2-28} Z" fill="{color}"/>'''


def up(x, y1, y2):
    return f'''<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2+24}" stroke="{YEL}" stroke-width="6"/>
<path d="M{x-18} {y2+28} L{x} {y2} L{x+18} {y2+28} Z" fill="{YEL}"/>'''


def right(y, x1, x2):
    return f'''<line x1="{x1}" y1="{y}" x2="{x2-24}" y2="{y}" stroke="{YEL}" stroke-width="6"/>
<path d="M{x2-28} {y-18} L{x2} {y} L{x2-28} {y+18} Z" fill="{YEL}"/>'''


def left(y, x1, x2):
    return f'''<line x1="{x1}" y1="{y}" x2="{x2+24}" y2="{y}" stroke="{YEL}" stroke-width="6"/>
<path d="M{x2+28} {y-18} L{x2} {y} L{x2+28} {y+18} Z" fill="{YEL}"/>'''


# 図1: 失敗の原因。計画の誤りが大半で、SQL のエラーはほとんど無い
failures = f'''<svg width="920" height="560" viewBox="0 0 920 560">
<text x="0" y="44" class="t b" style="text-anchor:start">計画の誤り</text>
<text x="920" y="44" class="t a" style="text-anchor:end">53〜82%</text>
<rect x="0" y="72" width="920" height="96" rx="16" fill="{CARD}"/>
<rect x="0" y="72" width="754" height="96" rx="16" fill="{YEL}" opacity="0.45"/>
<rect x="0" y="72" width="488" height="96" rx="16" fill="{YEL}"/>
<text x="0" y="222" class="t s" style="text-anchor:start">誤ったテーブルや結合を選ぶ</text>
<text x="0" y="356" class="t b" style="text-anchor:start">SQL のエラー</text>
<text x="920" y="356" class="t s" style="text-anchor:end">ほぼ 0%</text>
<rect x="0" y="384" width="920" height="96" rx="16" fill="{CARD}"/>
<rect x="0" y="384" width="14" height="96" rx="7" fill="{SUB}"/>
<text x="0" y="534" class="t s" style="text-anchor:start">構文や実行時のエラー</text>
</svg>'''

# 図2: エージェントに見せる層と見せない層
layers = f'''<svg width="920" height="900" viewBox="0 0 920 900">
<text x="0" y="40" class="t s" style="text-anchor:start">エージェントに見せない</text>
{card(0, 70, 440, 170, 'raw', '取り込んだまま', 'ghost')}
{card(480, 70, 440, 170, 'staging', '整形の途中', 'ghost')}
{down(220, 252, 372, DIM)}
{down(700, 252, 372, DIM)}
<text x="460" y="326" class="t s">dbt</text>
<text x="0" y="424" class="t a" style="text-anchor:start">エージェントに見せる</text>
{card(0, 454, 440, 170, 'dds', 'エンティティごと', 'strong')}
{card(480, 454, 440, 170, 'marts', '集計済み', 'strong')}
{down(220, 636, 740)}
{down(700, 636, 740)}
<rect x="0" y="752" width="920" height="140" rx="20" fill="{YEL}"/>
<text x="460" y="812" class="t b k">エージェント</text>
<text x="460" y="864" class="t k" style="font-weight:400">読み取り専用のロール</text>
</svg>'''

# 図3: dbt のリポジトリから、常に読むものと必要なときに読むものへ分かれる
context = f'''<svg width="920" height="1000" viewBox="0 0 920 1000">
{card(0, 0, 920, 170, 'dbt のリポジトリ', '説明、用語集、ルール、スキル', 'strong')}
{down(460, 182, 330)}
<text x="500" y="268" class="t a" style="text-anchor:start">GitHub Actions</text>
<text x="0" y="392" class="t a" style="text-anchor:start">常に読む</text>
<rect x="0" y="416" width="920" height="150" rx="20" fill="{YEL}"/>
<text x="460" y="480" class="t b k">コンテキストファイル</text>
<text x="460" y="532" class="t k" style="font-weight:400">用語集とテーブルの説明</text>
<text x="0" y="648" class="t s" style="text-anchor:start">必要なときだけ読む</text>
{card(0, 672, 440, 170, '列の説明', 'クエリの直前', 'ghost')}
{card(480, 672, 440, 170, 'スキル', '領域ごとの手順', 'ghost')}
<text x="460" y="930" class="t s">列の数が増えても、常に読む量は増えない</text>
</svg>'''

# 図4: 会話を採点して直す循環
loop = f'''<svg width="920" height="640" viewBox="0 0 920 640">
{card(0, 0, 400, 180, '本番の会話', '全件を記録', 'strong')}
{right(90, 412, 508)}
{card(520, 0, 400, 180, 'LLM が採点', '原因を分類')}
{down(720, 192, 448)}
{card(520, 460, 400, 180, '修正の PR', '説明文を直す')}
{left(550, 508, 412)}
{card(0, 460, 400, 180, '評価テスト', '他を壊していないか')}
{up(200, 448, 192)}
<text x="460" y="310" class="t a">毎週</text>
<text x="460" y="362" class="t s">回す</text>
</svg>'''

page = f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>figures</title><style>
body {{ margin: 40px; background: #fff; font-family: -apple-system, "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif; }}
.figure {{ width: 1000px; box-sizing: border-box; padding: 40px; background: {BG}; border-radius: 28px; margin-bottom: 60px; }}
svg {{ display: block; overflow: visible; }}
.t {{ font-size: 36px; text-anchor: middle; fill: {WHITE}; }}
.b {{ font-size: 40px; font-weight: 700; }}
.s {{ fill: {SUB}; }}
.a {{ fill: {YEL}; font-weight: 700; }}
.k {{ fill: {INK}; font-weight: 700; }}
</style></head><body>
<div class="figure" id="fig-failures">{failures}</div>
<div class="figure" id="fig-layers">{layers}</div>
<div class="figure" id="fig-context">{context}</div>
<div class="figure" id="fig-loop">{loop}</div>
</body></html>'''
open('figures.html', 'w', encoding='utf-8').write(page)
