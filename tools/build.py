#!/usr/bin/env python3
"""Build the single-file index.html from src/index.src.html.

Subsets the fonts to the characters actually used and inlines them as base64 woff2.
Fonts (SIL Open Font License 1.1):
  - LXGW WenKai Regular  https://github.com/lxgw/LxgwWenKai  (pass path to the .ttf)
  - Cormorant Garamond   https://fonts.google.com/specimen/Cormorant+Garamond (tools/fonts/*.woff2)
Usage: python3 tools/build.py /path/to/LXGWWenKai-Regular.ttf
"""
import base64, io, os, re, sys
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src', 'index.src.html')
OUT = os.path.join(ROOT, 'index.html')
WENKAI = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'fonts', 'LXGWWenKai-Regular.ttf')

html = open(SRC, encoding='utf-8').read()
ascii_chars = ''.join(chr(c) for c in range(0x20, 0x7f))
# 注释里的字不会显示：扫描字形前先去掉注释，免得字体子集白白变大
scan = re.sub(r'/\*[\s\S]*?\*/', '', html)
scan = re.sub(r'<!--[\s\S]*?-->', '', scan)
scan = re.sub(r'(?m)(^|[;{}),\s])//[^\n]*', r'\1', scan)
chars = set(ascii_chars) | {c for c in scan if ord(c) > 0x7f} | set(' ·—’“”…，。、：；！？（）')

def sub(path, text, **kw):
    opts = subset.Options()
    opts.flavor = 'woff2'
    opts.layout_features = ['*']
    opts.name_IDs = ['*']
    opts.name_legacy = True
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
latin = ascii_chars + ' ·—’“”…'
cr, cr_n = sub(os.path.join(ROOT, 'tools', 'fonts', 'cg-roman.woff2'), latin)
ci, ci_n = sub(os.path.join(ROOT, 'tools', 'fonts', 'cg-italic.woff2'), latin)

css = (
    "/* Fonts: LXGW WenKai & Cormorant Garamond, SIL Open Font License 1.1 (subset) */\n"
    "@font-face{font-family:'Wenkai';font-style:normal;font-weight:400;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2')}\n"
    "@font-face{font-family:'Cormorant';font-style:normal;font-weight:300 500;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2')}\n"
    "@font-face{font-family:'Cormorant';font-style:italic;font-weight:300 500;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2')}\n"
) % (wk, cr, ci)

assert '/*__FONTS__*/' in html
out = html.replace('/*__FONTS__*/', css)
open(OUT, 'w', encoding='utf-8').write(out)
print('chars:', len(chars), '| wenkai %d KB, cormorant %d+%d KB | index.html %d KB' % (wk_n//1024, cr_n//1024, ci_n//1024, len(out.encode())//1024))
