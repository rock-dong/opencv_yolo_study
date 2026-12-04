"""HTML page builder for claude_lab (YOLO + OpenCV + RK3566 NPU + Qt on LubanCat-0W).
Same page layout as claude_camera_labs. Expected outputs are read from samples/reference_outputs/,
the files captured on the board by app/scripts/capture_reference.sh (and on WSL for L06/L08)."""
import os
import re
from html import escape as E

from svg import *  # noqa: F401,F403  (Fig and the colour names for the Background figures)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFDIR = os.path.join(ROOT, 'samples', 'reference_outputs')

CSS = r"""
:root{--ink:#162b43;--muted:#52667d;--blue:#1748a0;--line:#d5dde8;--bg:#f4f7fb;--card:#fff;
--wsl:#1e3a8a;--board:#166534;--desk:#7c2d12;--warn:#b91c1c;--tip:#92400e;--code:#0f172a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 'Segoe UI','Microsoft YaHei',sans-serif}
header.top{background:linear-gradient(90deg,#10324a,#0f6b5f);color:#fff;padding:26px 0 22px}
.wrap{width:100%;padding:0 24px}
header.top .kicker{font-size:13px;letter-spacing:.12em;opacity:.8;text-transform:uppercase}
header.top h1{margin:6px 0 4px;font-size:30px;line-height:1.25}
header.top .sub{opacity:.9}
nav.lnav{display:flex;flex-wrap:wrap;gap:6px;margin-top:14px}
nav.lnav a{color:#dbeafe;font-size:13px;text-decoration:none;border:1px solid #ffffff40;border-radius:6px;padding:2px 9px}
nav.lnav a:hover{background:#ffffff22}
main{padding:22px 0 60px}
section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 24px;margin:16px 0}
h2{font-size:21px;margin:0 0 10px;color:#132a4a}
h3{font-size:17px;margin:18px 0 6px;color:#0f6b5f}
code{font-family:Consolas,'Cascadia Mono',monospace;background:#eef2f7;border-radius:4px;padding:1px 5px;font-size:.92em}
pre{font-family:Consolas,'Cascadia Mono',monospace;font-size:13.5px;line-height:1.45;overflow:auto;margin:6px 0 10px;border-radius:8px;padding:10px 14px;white-space:pre}
pre.cmd{background:var(--code);color:#e2e8f0}
pre.out{background:#f8fafc;border:1px solid var(--line);color:#1f2937;max-height:520px}
figure.fig{margin:12px 0;border:1px solid var(--line);border-radius:10px;background:#fff;padding:10px;overflow-x:auto}
figure.fig svg{display:block;width:100%;height:auto;min-width:760px;margin:0 auto}
p.read{font-size:14.5px;color:var(--muted);margin:4px 0}
.lbl{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.04em;border-radius:5px;padding:1px 8px;margin-top:8px;color:#fff}
.lbl.wsl{background:var(--wsl)}.lbl.board{background:var(--board)}.lbl.desk{background:var(--desk)}.lbl.out{background:#64748b}.lbl.edit{background:#7c3aed}.lbl.win{background:#0e7490}
.box{border-left:5px solid;border-radius:8px;padding:10px 14px;margin:10px 0}
.box.tip{border-color:#f59e0b;background:#fffbeb}.box.warn{border-color:#dc2626;background:#fef2f2}
.box.note{border-color:#2563eb;background:#eff6ff}.box.ok{border-color:#16a34a;background:#f0fdf4}
.box b.h{display:block;margin-bottom:2px}
ul,ol{margin:6px 0;padding-left:24px}
li{margin:3px 0}
table{border-collapse:collapse;width:100%;margin:8px 0;font-size:14.5px}
th,td{border:1px solid var(--line);padding:6px 9px;text-align:left;vertical-align:top}
th{background:#eef2f7}
details{border:1px solid var(--line);border-radius:9px;margin:8px 0;background:#fbfcfe}
details>summary{cursor:pointer;padding:9px 14px;font-weight:600;list-style:none}
details>summary::-webkit-details-marker{display:none}
details>summary::before{content:'▸ ';color:#0f6b5f}
details[open]>summary::before{content:'▾ '}
details>div{padding:2px 16px 12px;border-top:1px dashed var(--line)}
details.iv>summary{color:#7c2d12}
.qn{display:inline-block;min-width:34px;font-weight:700;color:#0f6b5f}
.check li{list-style:none;margin-left:-22px}.check li::before{content:'☐ ';color:#16a34a;font-weight:700}
footer.pn{display:flex;justify-content:space-between;gap:16px;margin-top:20px}
footer.pn a{color:var(--blue);text-decoration:none;font-weight:600}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px;text-decoration:none;color:var(--ink);display:block}
.card:hover{border-color:#0f6b5f;box-shadow:0 4px 16px #0f6b5f1a}
.card .n{font-size:12px;font-weight:700;color:#0f6b5f;letter-spacing:.08em}
.card h3{margin:2px 0 4px;color:#132a4a}
.card p{margin:0;color:var(--muted);font-size:14px}
.zh{color:#64748b;font-size:.92em}
figure{margin:10px 0}
figure img{max-width:100%;border:1px solid var(--line);border-radius:8px}
figcaption{font-size:13.5px;color:var(--muted)}
.files code{white-space:nowrap}
"""

LABS = []  # (num, file, title), filled by build.py


def P(s):
    return f'<p>{s}</p>'


def UL(items, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<ul{c}>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'


def OL(items):
    return '<ol>' + ''.join(f'<li>{i}</li>' for i in items) + '</ol>'


LABELS = {'wsl': ('wsl', 'WSL · ~/… on the PC (Ubuntu 20.04)'),
          'board': ('board', 'BOARD · cat@lubancat:~/claude-lab/app (ssh or serial)'),
          'desk': ('desk', 'BOARD DESKTOP · terminal on the HDMI screen (or ssh + DISPLAY=:0)'),
          'win': ('win', 'WINDOWS'), 'edit': ('edit', 'EDIT FILE')}


def CMD(where, text):
    cls, title = LABELS[where]
    return f'<span class="lbl {cls}">{title}</span><pre class="cmd">{E(text.strip(chr(10)), quote=False)}</pre>'


def OUT(text, title='Expected output (captured on this board)'):
    return f'<span class="lbl out">{E(title, quote=False)}</span><pre class="out">{E(text.strip(chr(10)), quote=False)}</pre>'


def READ(s):
    """The 'how to read this figure' line above a Background figure."""
    return f'<p class="read">{s}</p>'


def KEYWORDS(items):
    return BOX('note', 'Key words', UL(items))


def BOX(kind, title, body):
    return f'<div class="box {kind}"><b class="h">{title}</b>{body}</div>'


def TABLE(head, rows):
    h = ''.join(f'<th>{c}</th>' for c in head)
    r = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in rows)
    return f'<table><tr>{h}</tr>{r}</table>'


def STEP(n, title, *parts):
    return f'<h3>Step {n} · {title}</h3>' + ''.join(parts)


def IMG(src, caption, width=None):
    w = f' style="max-width:{width}px"' if width else ''
    return f'<figure><img src="{src}" alt="{E(caption)}"{w}><figcaption>{caption}</figcaption></figure>'


def _blocks(fname):
    """Split a captured file into (command, output) pairs; commands start with '$ '."""
    text = open(os.path.join(REFDIR, fname), encoding='utf-8').read()
    out, cmd, buf = [], None, []
    for line in text.splitlines():
        if line.startswith('$ '):
            if cmd is not None:
                out.append((cmd, '\n'.join(buf).strip('\n')))
            cmd, buf = line[2:], []
        elif cmd is not None:
            buf.append(line)
    if cmd is not None:
        out.append((cmd, '\n'.join(buf).strip('\n')))
    return out


def ref(fname, contains, nth=0, grep=None, drop=None, head=None, info=False):
    """Captured output of the nth command in fname whose command line contains `contains`.
    The 'I RKNN' banner lines (runtime/driver/model versions) are dropped unless info=True."""
    hits = [o for c, o in _blocks(fname) if contains in c]
    if len(hits) <= nth:
        raise KeyError(f'{fname}: no block #{nth} containing {contains!r}')
    lines = hits[nth].splitlines()
    if not info:
        lines = [l for l in lines if not l.startswith('I RKNN')]
    if grep:
        lines = [l for l in lines if re.search(grep, l)]
    if drop:
        lines = [l for l in lines if not re.search(drop, l)]
    if head:
        lines = lines[:head]
    return '\n'.join(lines)


def REF(fname, contains, title='Expected output (captured on this board)', **kw):
    return OUT(ref(fname, contains, **kw), title)


def qa_block(items, prefix, cls=''):
    return ''.join(f'<details class="{cls}"><summary><span class="qn">{prefix}{i}</span>{q}</summary><div>{a}</div></details>'
                   for i, (q, a) in enumerate(items, 1))


def _j(v):
    return ''.join(v) if isinstance(v, (tuple, list)) else v


def page(lab):
    lab = dict(lab, steps=_j(lab['steps']), background=_j(lab.get('background', '')), goal=_j(lab['goal']))
    num = lab['num']
    nav = ''.join(f'<a href="{f}">L{n:02d}</a>' for n, f, _ in LABS)
    idx = [i for i, (n, _, _) in enumerate(LABS) if n == num][0]
    prev = LABS[idx - 1] if idx > 0 else None
    nxt = LABS[idx + 1] if idx + 1 < len(LABS) else None
    pn = (f'<a href="{prev[1]}">← L{prev[0]:02d} {E(prev[2])}</a>' if prev else '<a href="index.html">← Course map</a>') + \
         (f'<a href="{nxt[1]}">L{nxt[0]:02d} {E(nxt[2])} →</a>' if nxt else '<a href="index.html">Course map →</a>')
    files = lab.get('files')
    sec = [f'<section><h2>Goal 目标</h2>{lab["goal"]}</section>',
           f'<section><h2>Outline 大纲</h2>{OL(lab["outline"])}</section>']
    if lab.get('background'):
        sec.append(f'<section><h2>Background 背景知识 (just enough)</h2>{lab["background"]}</section>')
    sec += [f'<section><h2>Hands-on steps 动手步骤</h2>{lab["steps"]}</section>',
            f'<section><h2>Tips &amp; traps 提示与陷阱</h2>{UL(lab["tips"])}</section>',
            f'<section><h2>Questions 问题 <span class="zh">(answer first, then open)</span></h2>'
            f'{qa_block(lab["questions"], "Q")}</section>',
            f'<section><h2>Interview corner 面试角</h2><p class="zh">Say your answer aloud in about one minute before opening it.</p>'
            f'{qa_block(lab["interview"], "I", "iv")}</section>']
    if files:
        sec.append(f'<section class="files"><h2>Files 文件</h2>{UL(files)}</section>')
    sec.append(f'<section><h2>Done when 完成标准</h2>{UL(lab["done"], "check")}</section>')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>L{num:02d} · {E(lab["title"])} · Claude YOLO labs</title>
<link rel="stylesheet" href="course.css"></head><body>
<header class="top"><div class="wrap">
<div class="kicker">Claude YOLO labs · RK3566 LubanCat-0W · OpenCV · NPU · Qt · Lab {num:02d}</div>
<h1>{E(lab["title"])}</h1><div class="sub">{E(lab["zh"])}</div>
<nav class="lnav"><a href="index.html">Course map</a>{nav}<a href="TEACHER_GUIDE.md">Teacher guide</a></nav>
</div></header>
<main><div class="wrap">
{''.join(sec)}
<footer class="pn">{pn}</footer>
</div></main></body></html>
'''
