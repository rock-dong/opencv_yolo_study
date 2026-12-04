"""Inline SVG figures for the Background sections (same style as claude_camera_labs L09).

Every figure is drawn on a 1000-px-wide canvas (the page's content width) and scales down on narrow screens.
Colour meaning is the same in every lab, and is never the only cue (labels, ✓/✗, line styles):
  BLUE   your program (app code)            PURPLE  libraries / runtimes / services (user space)
  SLATE  kernel, drivers, device nodes      GREY    hardware blocks (NPU, VPU, ISP, sensor)
  BROWN  memory and data (frames, tensors)  VERM    fails / never do this
  WSL / BOARD panels use the same colours as the command labels on the page.
Palette after Okabe-Ito (colour-blind safe). Build prints a warning when a text line is wider than its box.
L00 and L02 use the stronger colour-blind style at the end of this file (LAYER: own brightness + a text tag per layer).
"""
from html import escape as _esc

FONT = "Segoe UI, Microsoft YaHei, sans-serif"
MONO = "Consolas, 'Cascadia Mono', Menlo, monospace"

INK, MUTED, WHITE, BLACK = '#162b43', '#52667d', '#ffffff', '#111111'
BLUE, PURPLE, SLATE, GREY = '#0072B2', '#5b3a8c', '#334155', '#6b7280'
BROWN, ORANGE, VERM, SKY = '#8a5a00', '#E69F00', '#C2410C', '#56B4E9'
WSL, BOARD = '#1e3a8a', '#166534'

LIGHT = {BLUE: '#f1f7fc', PURPLE: '#f6f3fb', SLATE: '#f1f5f9', GREY: '#f5f6f8', BROWN: '#fdf8ec',
         VERM: '#fff4ed', WSL: '#eef2fb', BOARD: '#eef7f1', BLACK: '#f5f5f5', ORANGE: '#fff8e6', SKY: '#eef8fd'}

# arrow styles: colour, width, dash, head size
ARROW = {
    'call': (BLUE, 2.5, None, 12),        # a call, a command, a file handed over
    'ret': (BLACK, 2.5, None, 12),        # a result coming back
    'data': (ORANGE, 5, None, 17),        # frames / pixels / tensors moving
    'net': (ORANGE, 4, '12 7', 16),       # the network (UDP)
    'hw': (GREY, 2.5, '8 5', 12),         # inside the hardware / kernel
    'sig': (PURPLE, 2.5, '10 4 2 4', 12),  # Qt signal (queued)
    'bad': (VERM, 2.5, '2 5', 12),        # fails / not used
    'thin': (MUTED, 1.6, None, 9),        # include / small pointer
}

WARNINGS = []

_NARROW = set("iIl.,:;'|!jtf()[] ")
_WIDE = set('mwMW@%—')


def tw(s, size, bold=False, mono=False):
    """Approximate rendered width of a text line in px."""
    if mono:
        return len(s) * size * 0.55
    w = 0.0
    for ch in s:
        if ord(ch) > 0x2E80:
            w += 1.0
        elif ch in _NARROW:
            w += 0.30
        elif ch in _WIDE:
            w += 0.85
        elif ch.isupper():
            w += 0.64
        elif ch.isdigit():
            w += 0.55
        else:
            w += 0.52
    return w * size * (1.06 if bold else 1.0)


class Fig:
    def __init__(self, name, height, title, desc, width=1000):
        self.name, self.w, self.h, self.title, self.desc = name, width, height, title, desc
        self.out, self.used = [], set()

    # ---- primitives
    def add(self, s):
        self.out.append(s)

    def text(self, x, y, s, size=13, fill=INK, weight=400, anchor='start', mono=False, halo=False, italic=False):
        fam = f' font-family="{MONO}" style="white-space:pre"' if mono else ''
        it = ' font-style="italic"' if italic else ''
        h = ' paint-order="stroke" stroke="#ffffff" stroke-width="5" stroke-linejoin="round"' if halo else ''
        self.add(f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill}" font-weight="{weight}" '
                 f'text-anchor="{anchor}"{fam}{it}{h}>{_esc(s, quote=False)}</text>')

    def rect(self, x, y, w, h, stroke=INK, fill=WHITE, rx=8, sw=2, dash=None, opacity=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        o = f' opacity="{opacity}"' if opacity is not None else ''
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw:g}"{d}{o}/>')

    def line(self, x1, y1, x2, y2, stroke=MUTED, sw=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{stroke}" stroke-width="{sw:g}"{d}/>')

    def circle(self, cx, cy, r, stroke=INK, fill=WHITE, sw=2):
        self.add(f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:g}"/>')

    def badge(self, x, y, n, color=BLACK):
        self.add(f'<circle cx="{x:g}" cy="{y:g}" r="12" fill="{color}" stroke="#ffffff" stroke-width="2.5"/>')
        self.text(x, y + 4.6, str(n), 13, WHITE, 700, 'middle')

    def _fit(self, s, size, room, bold=False, mono=False):
        if tw(s, size, bold, mono) > room + 1:
            WARNINGS.append('%s: "%s" ~%dpx > %dpx' % (self.name, s, tw(s, size, bold, mono), room))

    # ---- composed shapes
    def box(self, x, y, w, h, title, lines=(), color=BLUE, fill=WHITE, mono=False, lmono=False, tsize=14, lsize=12.5,
            center=False, sw=2, dash=None, tcolor=INK, lcolor=MUTED, pad=11):
        """Rounded box with a bold title and muted lines. center=True centres the text block."""
        self.rect(x, y, w, h, color, fill, 9, sw, dash)
        n = len(lines)
        block = tsize + n * (lsize + 4.5)
        ty = y + (h - block) / 2 + tsize * 0.85 if center or n == 0 else y + 9 + tsize * 0.85
        anchor, tx = ('middle', x + w / 2) if center else ('start', x + pad)
        if title:
            self._fit(title, tsize, w - 2 * pad, True, mono)
            self.text(tx, ty, title, tsize, tcolor, 700, anchor, mono)
        yy = ty + (lsize + 5.5 if title else 0)
        for ln in lines:
            self._fit(ln, lsize, w - 2 * pad, False, lmono)
            self.text(tx, yy, ln, lsize, lcolor, 400, anchor, lmono)
            yy += lsize + 4.5

    def panel(self, x, y, w, h, title, sub=None, color=BLUE):
        """A lane / machine: light fill, coloured header bar."""
        hh = 46 if sub else 32
        self.rect(x, y, w, h, color, LIGHT.get(color, '#f8fafc'), 11, 2)
        self.add(f'<path d="M{x} {y + hh} V{y + 11} a11 11 0 0 1 11 -11 H{x + w - 11} a11 11 0 0 1 11 11 V{y + hh} Z" fill="{color}"/>')
        self._fit(title, 15, w - 16, True)
        self.text(x + w / 2, y + 21, title, 15, WHITE, 700, 'middle')
        if sub:
            self._fit(sub, 12, w - 16)
            self.text(x + w / 2, y + 38, sub, 12, WHITE, 400, 'middle')
        return y + hh

    def arrow(self, pts, style='call', n=None, at=None, label=None, lpos=None, lanchor='middle', lsize=12, lcolor=None,
              seg=None, r=8):
        """Polyline arrow through pts (right angles get rounded corners). n = step badge; label = text with halo."""
        c, sw, dash, hs = ARROW[style]
        self.used.add(style)
        d = [f'M{pts[0][0]:g} {pts[0][1]:g}']
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
            rr = min(r, abs(x1 - x0 + y1 - y0) / 2, abs(x2 - x1 + y2 - y1) / 2)
            ax = x1 - rr * ((x1 > x0) - (x1 < x0))
            ay = y1 - rr * ((y1 > y0) - (y1 < y0))
            bx = x1 + rr * ((x2 > x1) - (x2 < x1))
            by = y1 + rr * ((y2 > y1) - (y2 < y1))
            d.append(f'L{ax:g} {ay:g} Q{x1:g} {y1:g} {bx:g} {by:g}')
        d.append(f'L{pts[-1][0]:g} {pts[-1][1]:g}')
        da = f' stroke-dasharray="{dash}"' if dash else ''
        cap = 'round' if style == 'bad' else 'butt'
        self.add(f'<path d="{" ".join(d)}" fill="none" stroke="{c}" stroke-width="{sw:g}"{da} stroke-linecap="{cap}" '
                 f'stroke-linejoin="round" marker-end="url(#{self.name}-{style})"/>')
        segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        k = seg if seg is not None else max(range(len(segs)), key=lambda i: abs(segs[i][1][0] - segs[i][0][0]) + abs(segs[i][1][1] - segs[i][0][1]))
        (sx0, sy0), (sx1, sy1) = segs[k]
        mx, my = (sx0 + sx1) / 2, (sy0 + sy1) / 2
        if n is not None:
            bx, by = at if at else (mx, my)
            self.badge(bx, by, n)
        if label:
            for i, ln in enumerate(label if isinstance(label, (list, tuple)) else [label]):
                if lpos:
                    lx, ly = lpos
                elif sy0 == sy1:
                    lx, ly = mx, my - 11 - (17 if n is not None and not at else 0)
                else:
                    lx, ly = mx + 18, my + 4
                self.text(lx, ly + i * (lsize + 4), ln, lsize, lcolor or (c if style not in ('data', 'net') else BROWN),
                          700, lanchor if lpos or sy0 == sy1 else 'start', halo=True)

    def legend(self, x, y, items, gap=26):
        """items: ('arrow', style, text), ('box', colour, text) or ('fill', colour, text). Laid out left to right."""
        cx = x
        for kind, what, txt in items:
            if kind == 'arrow':
                self.arrow([(cx, y), (cx + 34, y)], what)
                cx += 42
            else:
                self.rect(cx, y - 8, 22, 16, what, what if kind == 'fill' else LIGHT.get(what, WHITE), 4, 2)
                cx += 30
            self.text(cx, y + 4.5, txt, 12, MUTED)
            cx += tw(txt, 12) + gap

    def html(self, caption=None):
        defs = ''.join(
            f'<marker id="{self.name}-{s}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="{ARROW[s][3]}" '
            f'markerHeight="{ARROW[s][3]}" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" '
            f'fill="{ARROW[s][0]}"/></marker>' for s in sorted(self.used))
        cap = f'<figcaption>{caption}</figcaption>' if caption else ''
        return (f'<figure class="fig"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" role="img" aria-labelledby="{self.name}-t {self.name}-d" '
                f'font-family="{FONT}"><title id="{self.name}-t">{_esc(self.title)}</title>'
                f'<desc id="{self.name}-d">{_esc(self.desc)}</desc><defs>{defs}</defs>'
                f'{"".join(self.out)}</svg>{cap}</figure>')


# Colour-blind friendly layer style (L00, L02): the layers differ in brightness (light blue, yellow, black, mid grey)
# and each box carries a text tag, so colour is never needed to tell them apart.
LAYER = {  # stroke, fill, title colour, line colour, tag, legend text
    'app': ('#0072B2', '#cfe6f8', INK, '#1f3b57', 'APP', 'your program'),
    'lib': ('#8a5a00', '#f6c445', BLACK, '#3d2a00', 'LIB', 'library'),
    'kernel': ('#000000', '#1f2937', WHITE, '#e5e7eb', 'KERNEL', 'kernel driver'),
    'hw': ('#374151', '#9ca3af', BLACK, '#111827', 'HW', 'hardware'),
}


def tag_width(kind):
    return tw(LAYER[kind][4], 11, True) + 14


def layer_tag(f, x, y, kind):
    """The white pill with the layer's tag text (APP, LIB, KERNEL, HW). Returns its width."""
    t, w = LAYER[kind][4], tag_width(kind)
    f.rect(x, y, w, 19, BLACK, WHITE, 9.5, 1.5)
    f.text(x + w / 2, y + 13.5, t, 11, BLACK, 700, 'middle')
    return w
