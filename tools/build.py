#!/usr/bin/env python3
"""Build the single-file index.html from src/index.src.html.

Subsets the fonts and inlines them as base64 woff2. The Chinese font keeps every GB2312
character (plus punctuation), so the two lines can be rewritten later directly in index.html
and still render in the same typeface.
Fonts (SIL Open Font License 1.1):
  - LXGW WenKai Light   https://github.com/lxgw/LxgwWenKai  (pass the path to the .ttf)
  - Cormorant Garamond  https://fonts.google.com/specimen/Cormorant+Garamond (tools/fonts/cg-italic.woff2)
Usage:
  python3 tools/build.py /path/to/LXGWWenKai-Light.ttf            -> index.html (dev blocks removed)
  python3 tools/build.py /path/to/LXGWWenKai-Light.ttf --dev OUT  -> OUT with the dev blocks kept
"""
import base64, io, os, re, sys
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src', 'index.src.html')
WENKAI = sys.argv[1]
DEV_OUT = sys.argv[sys.argv.index('--dev') + 1] if '--dev' in sys.argv else None
OUT = DEV_OUT or os.path.join(ROOT, 'index.html')

html = open(SRC, encoding='utf-8').read()
if not DEV_OUT:
    html = re.sub(r'[ \t]*//DEV\{[\s\S]*?//\}DEV\n?', '', html)
    assert 'DEV' not in html.replace('DEVICE', '')

ascii_chars = ''.join(chr(c) for c in range(0x20, 0x7f))
chars = set(ascii_chars) | {c for c in html if ord(c) > 0x7f}
for b1 in range(0xA1, 0xF8):
    for b2 in range(0xA1, 0xFF):
        try: chars.add(bytes([b1, b2]).decode('gb2312'))
        except UnicodeDecodeError: pass
for a, b in [(0xA0, 0xFF), (0x2010, 0x205E), (0x3000, 0x303F), (0xFF01, 0xFF5E)]:
    chars |= {chr(c) for c in range(a, b + 1)}
cmap = TTFont(WENKAI).getBestCmap()
chars = {c for c in chars if ord(c) in cmap}

def sub(path, text):
    opts = subset.Options()
    opts.flavor = 'woff2'
    opts.layout_features = ['*']
    opts.name_IDs = ['*']
    opts.notdef_outline = True
    opts.hinting = False
    opts.desubroutinize = True
    f = TTFont(path)
    s = subset.Subsetter(opts)
    s.populate(text=text)
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = 'woff2'
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode('ascii'), len(buf.getvalue())

wk, wk_n = sub(WENKAI, ''.join(sorted(chars)))
latin = ascii_chars + ''.join(chr(c) for c in range(0xA0, 0x100)) + '–—‘’“”…·'
ci, ci_n = sub(os.path.join(ROOT, 'tools', 'fonts', 'cg-italic.woff2'), latin)

css = (
    "/* Fonts: LXGW WenKai Light & Cormorant Garamond Italic, SIL Open Font License 1.1 (subset) */\n"
    "@font-face{font-family:'WK';font-style:normal;font-weight:300;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}\n"
    "@font-face{font-family:'CG';font-style:italic;font-weight:400;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}\n"
) % (wk, ci)

assert html.count('/*__FONTS__*/') == 1
out = html.replace('/*__FONTS__*/', css)
open(OUT, 'w', encoding='utf-8').write(out)
print('chars:', len(chars), '| wenkai-light %d KB, cormorant-italic %d KB | %s %d KB' % (wk_n // 1024, ci_n // 1024, os.path.basename(OUT), len(out.encode()) // 1024))
