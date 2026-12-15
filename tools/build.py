#!/usr/bin/env python3
"""Build the single-file index.html from src/index.src.html.

Subsets the fonts and inlines them as base64 woff2.
The Chinese font keeps every GB2312 character (plus common extras and punctuation), so copy
edited later directly in index.html still renders in the same typeface. The covered code points
are also written into the page (GLYPHS) so the #check panel can flag characters outside it.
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
# 常用字全集：GB2312 全部 7445 个字符 + 口语里常见、但 GB2312 没收的字 + 常用符号
for b1 in range(0xA1, 0xF8):
    for b2 in range(0xA1, 0xFF):
        try: chars.add(bytes([b1, b2]).decode('gb2312'))
        except UnicodeDecodeError: pass
chars |= set('喵啵嘤咩哒呐嗯噢喔嘿吖叭嘞嚯嗐呗哇噗嗝咻瞅蹭撸怼嘚啰嘟囔叨唠嗷哼嘁咦诶欸哎呦哟咧呜嘶嘎噜噔叽咕哩啾滴瞄瞧唔嘛啦呀咯哦')
for a, b in [(0xA0, 0xFF), (0x2010, 0x205E), (0x2190, 0x21FF), (0x2460, 0x24FF), (0x2600, 0x27BF), (0x3000, 0x303F), (0xFF01, 0xFF5E)]:
    chars |= {chr(c) for c in range(a, b + 1)}
_cmap = TTFont(WENKAI).getBestCmap()
chars = {c for c in chars if ord(c) in _cmap or ord(c) < 0x80}

def ranges36(cps):
    """连续码位压成区间，36 进制，写进页面供检查面板判断某个字在不在内置字体里"""
    def b36(n):
        d = '0123456789abcdefghijklmnopqrstuvwxyz'; r = ''
        while True:
            n, m = divmod(n, 36); r = d[m] + r
            if not n: return r
    cps = sorted(cps); out = []; i = 0
    while i < len(cps):
        j = i
        while j + 1 < len(cps) and cps[j + 1] == cps[j] + 1: j += 1
        out.append(b36(cps[i]) if i == j else b36(cps[i]) + '-' + b36(cps[j])); i = j + 1
    return ','.join(out)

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
latin = ascii_chars + ' ·—’“”…' + ''.join(chr(c) for c in range(0xA0, 0x100)) + '–‘‚„•′″'
cr, cr_n = sub(os.path.join(ROOT, 'tools', 'fonts', 'cg-roman.woff2'), latin)
ci, ci_n = sub(os.path.join(ROOT, 'tools', 'fonts', 'cg-italic.woff2'), latin)

css = (
    "/* Fonts: LXGW WenKai & Cormorant Garamond, SIL Open Font License 1.1 (subset) */\n"
    "@font-face{font-family:'Wenkai';font-style:normal;font-weight:400;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2')}\n"
    "@font-face{font-family:'Cormorant';font-style:normal;font-weight:300 500;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2')}\n"
    "@font-face{font-family:'Cormorant';font-style:italic;font-weight:300 500;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2')}\n"
) % (wk, cr, ci)

assert '/*__FONTS__*/' in html and '"";/*__GLYPHS__*/' in html
out = html.replace('/*__FONTS__*/', css).replace('"";/*__GLYPHS__*/', '"%s";' % ranges36(ord(c) for c in chars if ord(c) > 0x7f))
open(OUT, 'w', encoding='utf-8').write(out)
print('chars:', len(chars), '| wenkai %d KB, cormorant %d+%d KB | index.html %d KB' % (wk_n//1024, cr_n//1024, ci_n//1024, len(out.encode())//1024))
