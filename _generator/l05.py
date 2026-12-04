from lib import *


def figure():
    f = Fig('l05', 486, 'RKNN C API: the call order, where the milliseconds go, and what int8 numbers mean',
            'Calls in order: rknn_init, rknn_query, then for every frame rknn_inputs_set, rknn_run, rknn_outputs_get, '
            'rknn_outputs_release, and finally rknn_destroy. For yolov8n one frame takes 46.8 ms with want_float 0 '
            '(39.9 ms on the NPU, 6.9 ms CPU) and 64.0 ms with want_float 1 (39.3 ms NPU, 24.7 ms CPU). '
            'An int8 value q means (q minus zero point) times scale: the YOLOv8 class head with zero point 117 and scale 0.128 '
            'covers minus 31.3 to plus 1.28 (logits), the toolkit YOLOv5 output with zero point minus 128 and scale 1/255 covers 0 to 1 '
            '(sigmoid already inside the model).')
    # A: call order
    f.text(14, 22, 'Call order (rknn_ prefix left out)', 13, INK, 700)
    calls = [('init', 'load the model', PURPLE), ('query', 'tensor attributes', PURPLE), ('inputs_set', 'u8 → int8 (CPU)', PURPLE),
             ('run', 'on the NPU', GREY), ('outputs_get', 'int8 or float (CPU)', PURPLE), ('outputs_release', 'give buffers back', PURPLE),
             ('destroy', 'free the context', PURPLE)]
    for i, (t, ln, c) in enumerate(calls):
        x = 14 + i * 140
        f.box(x, 50, 132, 52, t, [ln], c, mono=True, tsize=13, lsize=11.5, center=True)
        if i:
            f.arrow([(x - 8, 76), (x, 76)], 'thin')
    f.add(f'<path d="M294 112 V120 H846 V112" fill="none" stroke="{BLUE}" stroke-width="2"/>')
    f.text(570, 136, '↻ every frame', 12.5, BLUE, 700, 'middle')
    # B: timing bars, 11 px per ms
    f.text(14, 172, 'yolov8n, one frame (median of 50 runs, rknn_info)', 13, INK, 700)
    X0, K = 214, 11
    for y, title, sub, npu, cpu, tot in ((188, 'want_float = 0', 'int8 outputs', 39.9, 6.9, 46.8),
                                         (238, 'want_float = 1', 'float32 outputs', 39.3, 24.7, 64.0)):
        f.text(14, y + 18, title, 13, INK, 700, mono=True)
        f.text(14, y + 35, sub, 12, MUTED)
        f.rect(X0, y, npu * K, 38, GREY, '#d1d5db', 4, 1.5)
        f.text(X0 + npu * K / 2, y + 24, 'rknn_run on the NPU  %.1f ms' % npu, 12.5, INK, 700, 'middle')
        f.rect(X0 + npu * K, y, cpu * K, 38, PURPLE, '#e9e1f5', 4, 1.5)
        f.text(X0 + npu * K + cpu * K / 2, y + 24, 'CPU %.1f' % cpu, 12.5, PURPLE, 700, 'middle')
        f.text(X0 + (npu + cpu) * K + 8, y + 24, '= %.1f ms' % tot, 13, INK, 700)
    for ms in range(0, 70, 10):
        f.line(X0 + ms * K, 282, X0 + ms * K, 288, MUTED, 1.2)
        f.text(X0 + ms * K, 302, '%d ms' % ms, 11, MUTED, 400, 'middle')
    f.text(14, 300, 'CPU = inputs_set + outputs_get', 11.5, PURPLE)
    # C: int8 number lines
    f.line(10, 320, 990, 320, '#e2e8f0', 1.5, '3 4')
    f.text(14, 344, 'What an int8 value means:  real = (q − zero_point) × scale', 13, INK, 700)
    f.text(986, 344, 'above the bar: int8 q · below: real value', 12, MUTED, 400, 'end')
    A0, A1 = 300, 940
    px = lambda q: A0 + (q + 128) * (A1 - A0) / 255
    for y, title, sub, marks, note in (
            (372, 'YOLOv8 class head', 'zp = 117, scale = 0.128', [(-128, '−31.3', 'start'), (0, '−15.0', 'middle'), (117, '0.0', 'end'), (127, '+1.28', 'start')],
             'logits → your code applies the sigmoid'),
            (436, 'toolkit YOLOv5 output', 'zp = −128, scale = 1/255', [(-128, '0.0', 'start'), (0, '0.50', 'middle'), (127, '1.0', 'end')],
             '0 … 1 → sigmoid inside the model')):
        f.text(14, y + 4, title, 13, INK, 700)
        f.text(14, y + 21, sub, 12, MUTED, mono=True)
        f.rect(A0, y - 7, A1 - A0, 14, SLATE, '#eef2f7', 3, 1.2)
        for q, real, anc in marks:
            dx = {'start': 4, 'end': -4, 'middle': 0}[anc]
            f.line(px(q), y - 12, px(q), y + 12, INK, 2)
            f.text(px(q) + dx, y - 16, 'q = %d' % q, 11, MUTED, 400, anc, mono=True)
            f.text(px(q) + dx, y + 26, real, 12.5, INK, 700, anc)
        f.text(14, y + 38, note, 12, BLUE, 700)
    return f.html()


def _lay(f, x, y, w, h, title, lines, kind, **kw):
    """Box in the colour-blind friendly style: own brightness + a tag (HW, LIB, APP) on the top border."""
    stroke, fill, tc, lc = LAYER[kind][:4]
    f.box(x, y, w, h, title, lines, stroke, fill, tcolor=tc, lcolor=lc, center=True, sw=3, **kw)
    layer_tag(f, x + w - tag_width(kind) - 8, y - 9.5, kind)


def figure_post():
    f = Fig('l05b', 594, 'After rknn_run: from int8 tensors to detections',
            'The NPU run produces six int8 tensors of yolov8n: three 64-channel box tensors and three 80-channel class tensors, '
            '1,209,600 values in all. rknn_outputs_get hands them over, as float32 if want_float is 1. Then four steps of your code run '
            'on the CPU: (1) score: take the best class per cell and keep the cells above the 0.25 threshold, 8400 cells become 40; '
            '(2) box: decode the 64 box numbers into the corners x1, y1, x2, y2; (3) NMS: keep the best of the overlapping boxes, '
            '40 become 5; (4) name: undo the letterbox and look up the class id in coco80.txt. For bus.jpg the result is one bus and '
            'four persons, each with a score and a box. The NPU returns the objects only as encoded numbers; your code decodes them.')
    f.text(14, 22, 'After rknn_run: from int8 tensors to detections (yolov8n, bus.jpg, measured on the board)', 13, INK, 700)
    W, STEP = 148, 166.4
    xs = [10 + i * STEP for i in range(6)]
    stages = [('hw', 'NPU run', ['6 int8 tensors', '3 box + 3 class', '1,209,600 values'], False),
              ('lib', 'outputs_get', ['want_float = 1:', 'int8 → float32', '(q − zp) × scale'], True),
              ('app', 'score', ['best class per cell', 'keep logit ≥ 0.25', 'sigmoid → 0 … 1'], False),
              ('app', 'box', ['DFL: 64 numbers', '→ 4 distances', '→ x1 y1 x2 y2'], False),
              ('app', 'NMS', ['one object, many', 'cells: keep the', 'best, IoU 0.45'], False),
              ('app', 'name', ['undo letterbox', 'class id → text', 'from coco80.txt'], False)]
    for i, (kind, t, ln, mono) in enumerate(stages):
        _lay(f, xs[i], 72, W, 116, t, ln, kind, mono=mono)
        if i:
            f.arrow([(xs[i] - STEP + W + 2, 130), (xs[i] - 2, 130)], 'call', r=2)
        if i >= 2:
            f.badge(xs[i] + 6, 72, i - 1, BLACK)
    for x0, x1, label in ((xs[0], xs[0] + W, 'NPU 39.9 ms'), (xs[1], xs[1] + W, 'CPU 6.9 / 24.7 ms'),
                          (xs[2], xs[5] + W, 'your code, Python: 8.4 ms (measured, bus.jpg)')):
        f.add(f'<path d="M{x0:g} 62 V54 H{x1:g} V62" fill="none" stroke="{BLUE}" stroke-width="2"/>')
        f.text((x0 + x1) / 2, 46, label, 12, BLUE, 700, 'middle')
    for x, s in zip(xs, ('1,209,600 values', '1,209,600 values', '8,400 cells → 40', '40 boxes', '5 boxes', '5 detections')):
        f.text(x + W / 2, 206, s, 12.5, INK, 700, 'middle')
    f.line(10, 224, 990, 224, '#e2e8f0', 1.5, '3 4')
    # bounding box drawing: bus.jpg is 640 x 640 here, drawn at 0.38
    f.text(14, 250, 'What is a bounding box 边界框?', 13, INK, 700)
    fx, fy, k = 64, 290, 0.38
    f.rect(fx, fy, 640 * k, 640 * k, MUTED, '#f1f5f9', 4, 1.5)
    dets = [('person', 0.86, (478, 223, 560, 521)), ('person', 0.86, (212, 241, 284, 507)), ('bus', 0.86, (100, 136, 553, 458)),
            ('person', 0.86, (111, 236, 226, 536)), ('person', 0.31, (80, 327, 116, 514))]
    for name, score, (x1, y1, x2, y2) in sorted(dets, key=lambda d: d[0] == 'bus'):
        bus = name == 'bus'
        f.rect(fx + x1 * k, fy + y1 * k, (x2 - x1) * k, (y2 - y1) * k, ORANGE if bus else BLUE, 'none', 2, 3.5 if bus else 2)
    bx1, by1, bx2, by2 = fx + 100 * k, fy + 136 * k, fx + 553 * k, fy + 458 * k
    for cx, cy in ((bx1, by1), (bx2, by2)):
        f.circle(cx, cy, 4, BLACK, WHITE, 2)
    f.text(bx1 + 6, by1 + 16, '(100, 136)', 11, INK, 700, mono=True, halo=True)
    f.text(bx2 - 6, by2 - 8, '(553, 458)', 11, INK, 700, 'end', mono=True, halo=True)
    f.text(fx, fy - 8, '(0, 0)', 11, MUTED, 700, mono=True)
    f.text(fx + 54, fy - 8, 'x →', 12, MUTED, 700)
    f.text(fx - 8, fy + 44, 'y ↓', 12, MUTED, 700, 'end')
    tx = fx + 640 * k + 24
    f.rect(tx, 296, 22, 14, ORANGE, 'none', 2, 3.5)
    f.text(tx + 30, 308, 'bus 0.86', 12, INK, 700)
    f.rect(tx, 320, 22, 14, BLUE, 'none', 2, 2)
    f.text(tx + 30, 332, '4 × person', 12, INK, 700)
    for i, s in enumerate(('a box is 4 numbers:', 'top-left corner (x1, y1)', 'bottom-right corner (x2, y2)',
                           'in pixels. (0, 0) is the', 'top-left of the picture;', 'y grows downward.')):
        f.text(tx, 366 + i * 18, s, 12, INK if i == 0 else MUTED, 700 if i == 0 else 400)
    # result table
    f.text(520, 250, 'What your code returns (yolov8n, bus.jpg)', 13, INK, 700)
    f.rect(514, 264, 476, 150, SLATE, '#f8fafc', 8, 1.5)
    f.text(530, 288, 'class   score  x1,  y1,  x2,  y2', 12.5, MUTED, 700, mono=True)
    for i, (name, score, (x1, y1, x2, y2)) in enumerate(dets):
        f.text(530, 314 + i * 21, '%-7s %.2f  %3d, %3d, %3d, %3d' % (name, score, x1, y1, x2, y2), 12.5, INK, 700 if name == 'bus' else 400, mono=True)
    for i, (head, rest) in enumerate((('box', 'the rectangle around the object, 4 pixel numbers'),
                                      ('score', 'confidence 0 … 1 (0.86 ≈ 86 % sure): sigmoid of the logit'),
                                      ('name', 'class id → line in coco80.txt (id 5 is bus)'))):
        y = 442 + i * 22
        f.text(520, y, head, 12.5, BLUE, 700)
        f.text(576, y, rest, 12.5, INK)
    f.rect(514, 520, 476, 44, ORANGE, '#fff8e6', 8, 2)
    f.text(752, 540, 'The NPU finds the objects, but returns them encoded.', 13, INK, 700, 'middle')
    f.text(752, 557, 'Steps 1–4 decode them on the CPU (your code; L07, L08, L12).', 12.5, INK, 400, 'middle')
    x = 14
    for kind in ('hw', 'lib', 'app'):
        stroke, fill = LAYER[kind][:2]
        f.rect(x, 565, 28, 20, stroke, fill, 4, 3)
        x += 36
        x += layer_tag(f, x, 565.5, kind) + 6
        f.text(x, 580, LAYER[kind][5], 12.5, INK)
        x += tw(LAYER[kind][5], 12.5) + 24
    return f.html()


def _iou(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    inter = max(w, 0) * max(h, 0)
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def figure_nms():
    # candidates of a schematic scene (200 x 124 units): class, score, box, label position
    cands = [('bus', 0.86, (20, 30, 110, 90), 'tl'), ('bus', 0.74, (27, 35, 117, 97), 'br'), ('bus', 0.53, (13, 40, 103, 93), 'bl'),
             ('person', 0.80, (140, 25, 170, 105), 'tl'), ('person', 0.62, (147, 31, 177, 109), 'br'), ('person', 0.35, (133, 21, 163, 99), 'bl')]
    rounds, kept = [], []
    for cls in ('bus', 'person'):
        left = sorted([c for c in cands if c[0] == cls], key=lambda c: -c[1])
        best = left[0]
        kept.append(best)
        rounds.append((cls, best, [(c, _iou(best[2], c[2])) for c in left[1:]]))
    # the IoU example: two 100 x 100 boxes, one shifted by 20 and one by 60
    ex = {}
    for d in (20, 60):
        ov = (100 - d) ** 2
        ex[d] = (ov, 20000 - ov, ov / (20000 - ov))
    f = Fig('l05c', 650, 'Why YOLO needs NMS: many boxes for one object, then keep the best',
            'Schematic, not a photo. 1: the model has three grids of cells (80x80, 40x40, 20x20 = 8,400 cells); each cell predicts on its own, '
            'so several cells and several grids give a box for the same object. 2: after the score filter 0.25 one object has several '
            'slightly shifted boxes (on bus.jpg: 8,400 cells became 40 boxes). 3: IoU is overlap divided by union; two boxes of 100 by 100 '
            'shifted by 20 have IoU 0.47, shifted by 60 only 0.09. 4: per class, sort by score, keep the best, drop boxes with IoU above 0.45 '
            'against it, repeat with the best box that is left.')
    f.add('<defs><pattern id="l05c-h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
          '<line x1="0" y1="0" x2="0" y2="6" stroke="#374151" stroke-width="1.5"/></pattern></defs>')
    PW, X1, X2 = 474, 8, 518
    f.text(14, 22, 'Why NMS is needed (schematic 示意图, not a photo)', 13, INK, 700)
    ROWS = ((34, 270), (324, 286))

    def panel(x, row, n, title, kind):
        y, h = ROWS[row]
        f.rect(x, y, PW, h, SLATE, '#f8fafc', 10, 1.5)
        f.badge(x + 22, y + 24, n)
        f.text(x + 42, y + 29, title, 14, INK, 700)
        layer_tag(f, x + PW - tag_width(kind) - 12, y + 14, kind)
        return y

    def label(bx, by, bw, bh, score, pos, color, weight=700):
        tx, ty, anc = {'tl': (bx + 2, by - 4, 'start'), 'tr': (bx + bw - 2, by - 4, 'end'),
                       'bl': (bx + 2, by + bh + 12, 'start'), 'br': (bx + bw - 2, by + bh + 12, 'end')}[pos]
        f.text(tx, ty, '%.2f' % score, 11, color, weight, anc, halo=True)

    # 1: three grids
    y = panel(X1, 0, 1, 'Three grids: every cell predicts on its own', 'hw')
    for i, (n, name, cells, stride) in enumerate(((16, '80×80', '6,400 cells', 'stride 8 px'), (8, '40×40', '1,600 cells', 'stride 16 px'),
                                                  (4, '20×20', '400 cells', 'stride 32 px'))):
        gx, gy, G = X1 + 23 + i * 154, y + 50, 120
        c = G / n
        ox1, oy1, ox2, oy2 = gx + 0.16 * G, gy + 0.34 * G, gx + 0.80 * G, gy + 0.76 * G
        for r in range(n):
            for q in range(n):
                cx, cy = gx + (q + .5) * c, gy + (r + .5) * c
                if ox1 <= cx <= ox2 and oy1 <= cy <= oy2:
                    f.rect(gx + q * c, gy + r * c, c, c, '#f6c445', '#f6c445', 0, 0.5)
        for k in range(n + 1):
            f.line(gx + k * c, gy, gx + k * c, gy + G, '#94a3b8', 0.7)
            f.line(gx, gy + k * c, gx + G, gy + k * c, '#94a3b8', 0.7)
        f.rect(gx, gy, G, G, SLATE, 'none', 2, 1.5)
        f.rect(ox1, oy1, ox2 - ox1, oy2 - oy1, ORANGE, 'none', 3, 3)
        f.text(gx + G / 2, gy + G + 19, name + ' = ' + cells.split()[0], 12.5, INK, 700, 'middle')
        f.text(gx + G / 2, gy + G + 35, stride, 12, MUTED, 400, 'middle')
    f.text(X1 + PW / 2, y + 232, 'Yellow cells touch the orange object: each of them gives its own box.', 12.5, INK, 400, 'middle')
    f.text(X1 + PW / 2, y + 250, '(drawn with fewer cells; 8,400 = 6,400 + 1,600 + 400)', 12, MUTED, 400, 'middle')

    # 2: the mess
    y = panel(X2, 0, 2, 'Score ≥ 0.25: many boxes per object', 'app')
    k, sx, sy = 1.45, X2 + (PW - 290) / 2, y + 46
    f.rect(sx, sy, 200 * k, 124 * k, MUTED, '#f1f5f9', 4, 1.5)
    for cls, score, (x1, y1, x2, y2), pos in cands:
        col = ORANGE if cls == 'bus' else BLUE
        f.rect(sx + x1 * k, sy + y1 * k, (x2 - x1) * k, (y2 - y1) * k, col, 'none', 1, 2.5)
    for cls, score, (x1, y1, x2, y2), pos in cands:
        label(sx + x1 * k, sy + y1 * k, (x2 - x1) * k, (y2 - y1) * k, score, pos, INK)
    f.text(sx + 8, sy + 124 * k - 8, 'orange = bus, blue = person (schematic)', 11.5, MUTED, 400)
    f.text(X2 + PW / 2, y + 242, 'Here 6 boxes for 2 objects. On bus.jpg: 8,400 cells → 40 boxes for 5 objects.', 12.5, INK, 400, 'middle')
    f.text(X2 + PW / 2, y + 260, 'Same object, slightly shifted boxes, each with its own score.', 12.5, INK, 400, 'middle')

    # 3: IoU
    y = panel(X1, 1, 3, 'IoU 交并比: how much do two boxes overlap?', 'app')
    bx, by, s = X1 + 26, y + 58, 1.15
    f.rect(bx + 20 * s, by + 20 * s, 100 * s, 100 * s, BLUE, '#cfe6f8', 2, 2.5)
    f.rect(bx, by, 100 * s, 100 * s, BLACK, 'none', 2, 2.5)
    f.rect(bx + 20 * s, by + 20 * s, 80 * s, 80 * s, 'none', 'url(#l05c-h)', 0, 0)
    f.text(bx + 4, by + 16, 'A', 13, BLACK, 700)
    f.text(bx + 120 * s - 4, by + 120 * s - 6, 'B', 13, BLUE, 700, 'end')
    f.text(bx + 60 * s, by + 63 * s, 'overlap', 11.5, BLACK, 700, 'middle', halo=True)
    tx = X1 + 190
    f.text(tx, y + 62, 'IoU = overlap ÷ union', 13.5, INK, 700)
    ov, un, v = ex[20]
    f.text(tx, y + 88, 'A, B: 100 × 100, B is 20 px lower and right', 12, MUTED)
    f.text(tx, y + 110, 'overlap = 80 × 80 = {:,}'.format(ov), 12.5, INK)
    f.text(tx, y + 130, 'union = 20,000 − {:,} = {:,}'.format(ov, un), 12.5, INK)
    f.text(tx, y + 150, 'IoU = {:,} ÷ {:,} = {:.2f}'.format(ov, un, v), 12.5, INK, 700)
    f.text(tx, y + 172, '{:.2f} > 0.45: same object → drop the weaker'.format(v), 12.5, INK, 700)
    ov2, un2, v2 = ex[60]
    f.text(tx, y + 200, 'B 60 px away: IoU = {:,} ÷ {:,} = {:.2f}'.format(ov2, un2, v2), 12.5, INK)
    f.text(tx, y + 220, '{:.2f} ≤ 0.45: another object → keep both'.format(v2), 12.5, INK, 700)
    f.text(X1 + PW / 2, y + 262, 'IoU 0 = no overlap, 1 = the same box. The YOLO threshold is 0.45.', 12.5, MUTED, 400, 'middle')

    # 4: the loop
    y = panel(X2, 1, 4, 'NMS 非极大值抑制: keep the best, drop the rest', 'app')
    k, sx, sy = 1.0, X2 + 14, y + 48
    f.rect(sx, sy, 200 * k, 124 * k, MUTED, '#f1f5f9', 4, 1.5)
    for cls, score, (x1, y1, x2, y2), pos in cands:
        col = ORANGE if cls == 'bus' else BLUE
        if any(c[1] == score and c[0] == cls for c in kept):
            f.rect(sx + x1 * k, sy + y1 * k, (x2 - x1) * k, (y2 - y1) * k, col, 'none', 1, 3)
        else:
            f.rect(sx + x1 * k, sy + y1 * k, (x2 - x1) * k, (y2 - y1) * k, '#9ca3af', 'none', 1, 1.5, '5 4')
    for cls, score, (x1, y1, x2, y2), pos in cands:
        isk = any(c[1] == score and c[0] == cls for c in kept)
        label(sx + x1 * k, sy + y1 * k, (x2 - x1) * k, (y2 - y1) * k, score, pos, INK if isk else MUTED, 700 if isk else 400)
    f.text(sx, sy + 124 * k + 18, 'solid = kept, dashed grey = dropped', 11.5, MUTED)
    tx, ty = X2 + 232, y + 56
    for i, (cls, best, drops) in enumerate(rounds):
        f.text(tx, ty, 'Round %d · %s: keep %.2f' % (i + 1, cls, best[1]), 12.5, BROWN if cls == 'bus' else BLUE, 700)
        for j, (c, v) in enumerate(drops):
            f.text(tx, ty + 19 + j * 17, '%.2f: IoU %.2f > 0.45 → drop' % (c[1], v), 12, INK)
        ty += 19 + len(drops) * 17 + 10
    f.text(tx, ty + 6, '6 boxes → 2 kept', 13, INK, 700)
    f.text(tx, ty + 24, '(bus.jpg: 40 → 5)', 12, MUTED)
    for i, s in enumerate(('Per class: sort by score, keep the best, drop boxes with', 'IoU > 0.45 against it, then repeat with the best box left.',
                           'Scores and boxes here are illustrative 示意的, not measured.')):
        f.text(X2 + PW / 2, y + 238 + i * 17, s, 12.5, MUTED if i == 2 else INK, 400, 'middle')
    f.arrow([(X1 + PW + 3, 169), (X2 - 3, 169)], 'call', r=2)
    x = 14
    for kind in ('hw', 'app'):
        stroke, fill = LAYER[kind][:2]
        f.rect(x, 625, 28, 20, stroke, fill, 4, 3)
        x += 36
        x += layer_tag(f, x, 625.5, kind) + 6
        f.text(x, 640, LAYER[kind][5], 12.5, INK)
        x += tw(LAYER[kind][5], 12.5) + 24
    return f.html()


def figure_yolov5_ranges():
    f = Fig('l05d', 260, 'Reading the two YOLOv5 output ranges',
            'The two number lines share the stored INT8 range of minus 128 to 127. For the ReLU model, minus 128 maps to '
            'real zero and 127 maps to about one. For the demo model, minus 128 maps to about minus 19.65, 83 maps to '
            'real zero, and 127 maps to about plus 4.10. Each line highlights the stored value that maps to real zero.')
    f.text(18, 26, 'Reading the two YOLOv5 output ranges', 16, INK, 700)
    f.text(982, 26, 'Stored INT8 above each line · Real value below', 14, MUTED, 400, 'end')
    axis_start, axis_end = 390, 930
    ranges = (
        (85, 'YOLOv5 ReLU · out[0]', 'zp = −128 · scale ≈ 1/255', 'Scores after sigmoid', BLUE, -128,
         [(-128, '0'), (127, '≈ 1')]),
        (194, 'YOLOv5 demo · out[0]', 'zp = 83 · scale = 0.093136', 'Logits before sigmoid', BROWN, 83,
         [(-128, '−19.65'), (83, '0'), (127, '+4.10')]),
    )
    for y, title, params, score_type, color, zp, ticks in ranges:
        f.rect(12, y - 40, 976, 93, SLATE, '#f8fafc', 8, 1.2)
        f.text(32, y - 12, title, 16, INK, 700)
        f.text(32, y + 11, params, 14, MUTED, mono=True)
        f.text(32, y + 34, score_type, 14, color, 700)
        f.line(axis_start, y, axis_end, y, SLATE, 2.5)
        for q, real in ticks:
            x = axis_start + (q + 128) * (axis_end - axis_start) / 255
            tick_color = color if q == zp else INK
            f.line(x, y - 7, x, y + 7, tick_color, 2)
            if q == zp:
                f.circle(x, y, 5, tick_color, tick_color)
            f.text(x, y - 14, f'q = {q}'.replace('-', '−'), 14, tick_color, 700, 'middle', mono=True)
            f.text(x, y + 29, real, 16, tick_color, 700, 'middle')
    return f.html()


def figure_tensor():
    import math
    BOXF, OBJF, CLSF, CELL = '#f6dfa9', '#e9e1f5', '#cfe6f8', '#f6c445'
    f = Fig('l05e', 640, 'How to read an output tensor: 1×64×80×80, sides, bins, class, anchors',
            'Schematic. 1: the shape 1 by 64 by 80 by 80 means one image, 64 numbers per cell, on a grid of 80 rows and 80 columns; each cell covers 8 by 8 '
            'input pixels. 2: the 64 numbers of one cell are 4 sides times 16 bins; the weighted average of the 16 scores of a side is its distance from the '
            'cell centre, and the four distances give the box. 3: the class head has 80 numbers per cell, one per class; the highest one names the class. '
            '4: YOLOv5 packs 3 anchors times 85 values (4 box, 1 objectness, 80 class) in one tensor of 255 channels; YOLOv8 has two separate tensors, '
            '64 box channels and 80 class channels, without anchors and without objectness.')

    def panel(x, y, w, h, n, title):
        f.rect(x, y, w, h, SLATE, '#f8fafc', 10, 1.5)
        f.badge(x + 22, y + 24, n)
        f.text(x + 42, y + 29, title, 14, INK, 700)

    # ---- 1: the shape
    x, y = 8, 10
    panel(x, y, 380, 304, 1, 'Shape 1×64×80×80 = N C H W')
    f.text(x + 14, y + 52, 'one cell = 8×8 pixels of the 640×640 input (stride 8)', 12, MUTED)
    G, D = 116, 9
    gx, gy = x + 62, y + 100
    for k in range(4, 0, -1):
        f.rect(gx + k * D, gy - k * D, G, G, '#94a3b8', '#e6edf5' if k % 2 else '#f3f6fa', 0, 1)
    f.rect(gx, gy, G, G, SLATE, WHITE, 0, 1.5)
    c = G / 10
    for k in range(1, 10):
        f.line(gx + k * c, gy, gx + k * c, gy + G, '#cbd5e1', 0.8)
        f.line(gx, gy + k * c, gx + G, gy + k * c, '#cbd5e1', 0.8)
    cxy = (gx + 6 * c, gy + 3 * c)
    f.rect(cxy[0], cxy[1], c, c, ORANGE, CELL, 0, 1.5)
    ccx, ccy = cxy[0] + c / 2, cxy[1] + c / 2
    f.line(ccx, ccy, ccx + 4 * D, ccy - 4 * D, ORANGE, 2.5, '5 3')
    f.circle(ccx + 4 * D, ccy - 4 * D, 3.5, ORANGE, ORANGE, 1)
    f.text(gx + G + 4 * D + 8, gy - 4 * D + 14, 'C = 64', 14, INK, 700)
    f.text(gx + G + 4 * D + 8, gy - 4 * D + 30, '64 numbers', 12, MUTED)
    f.text(gx + G + 4 * D + 8, gy - 4 * D + 45, 'for this one cell', 12, MUTED)
    f.line(gx, gy + G + 8, gx + G, gy + G + 8, SLATE, 1.5)
    f.line(gx, gy + G + 3, gx, gy + G + 13, SLATE, 1.5)
    f.line(gx + G, gy + G + 3, gx + G, gy + G + 13, SLATE, 1.5)
    f.text(gx + G / 2, gy + G + 28, 'W = 80 columns', 12.5, INK, 700, 'middle')
    f.line(gx - 10, gy, gx - 10, gy + G, SLATE, 1.5)
    f.line(gx - 15, gy, gx - 5, gy, SLATE, 1.5)
    f.line(gx - 15, gy + G, gx - 5, gy + G, SLATE, 1.5)
    f.text(gx - 16, gy + G / 2 - 2, 'H = 80', 12.5, INK, 700, 'end')
    f.text(gx - 16, gy + G / 2 + 13, 'rows', 12, MUTED, 400, 'end')
    for i, (v, cap) in enumerate((('1', 'N · images'), ('64', 'C · per cell'), ('80', 'H · rows'), ('80', 'W · columns'))):
        bx = x + 12 + i * 91
        f.rect(bx, y + 250, 84, 46, SLATE, WHITE, 7, 1.5)
        f.text(bx + 42, y + 270, v, 17, INK, 700, 'middle', mono=True)
        f.text(bx + 42, y + 288, cap, 11.5, MUTED, 400, 'middle')

    # ---- 2: one cell = 4 sides x 16 bins
    x = 400
    panel(x, y, 592, 304, 2, 'One cell: 64 numbers = 4 sides × 16 bins')
    f.text(x + 14, y + 52, 'Each side has 16 scores (bins 0…15). Red line = their weighted average = the distance (DFL, L08).', 12, MUTED)
    dists = (('left', 3.2), ('top', 5.6), ('right', 2.1), ('bottom', 4.4))
    bx0, bwid, pitch = x + 78, 11, 13
    exp_d = []
    for i, (name, d) in enumerate(dists):
        yb = y + 106 + i * 54
        p = [math.exp(-((j - d) / 1.4) ** 2) for j in range(16)]
        s = sum(p)
        p = [v / s for v in p]
        e = sum(j * v for j, v in enumerate(p))
        exp_d.append(e)
        f.text(x + 14, yb - 12, name, 13, INK, 700)
        f.text(x + 14, yb + 3, 'side', 11.5, MUTED)
        for j, v in enumerate(p):
            h = max(36 * v / max(p), 1)
            f.rect(bx0 + j * pitch, yb - h + 2, bwid, h, BROWN, BOXF, 1, 1)
        f.line(bx0 + e * pitch + bwid / 2, yb - 40, bx0 + e * pitch + bwid / 2, yb + 4, VERM, 2.5)
        f.line(bx0 - 2, yb + 3, bx0 + 16 * pitch, yb + 3, '#94a3b8', 1)
        f.text(bx0 + 16 * pitch + 12, yb - 12, '%.1f cells' % e, 12.5, VERM, 700)
        f.text(bx0 + 16 * pitch + 12, yb + 3, '= %d px' % round(e * 8), 12, MUTED)
    f.text(bx0 + bwid / 2, y + 106 + 3 * 54 + 17, 'bin 0', 11.5, MUTED, 400, 'middle')
    f.text(bx0 + 15 * pitch + bwid / 2, y + 106 + 3 * 54 + 17, 'bin 15', 11.5, MUTED, 400, 'middle')
    # the box those four distances give
    u = 15
    cx, cy = x + 478 + 2 * 0 + 0, y + 160
    cx = x + 490
    dl, dt, dr, db = exp_d
    f.rect(cx - dl * u, cy - dt * u, (dl + dr) * u, (dt + db) * u, '#0072B2', 'none', 3, 3)
    f.rect(cx - u / 2, cy - u / 2, u, u, ORANGE, CELL, 0, 1.5)
    for (x2, y2), lab, off in (((cx - dl * u, cy), '%.1f' % dl, (-2, -6)), ((cx + dr * u, cy), '%.1f' % dr, (-2, -6)),
                               ((cx, cy - dt * u), '%.1f' % dt, (6, 5)), ((cx, cy + db * u), '%.1f' % db, (6, -4))):
        f.line(cx, cy, x2, y2, VERM, 2)
        f.text((cx + x2) / 2 + off[0], (cy + y2) / 2 + off[1], lab, 12, VERM, 700, 'middle', halo=True)
    f.text(cx - 4, y + 280, 'box = centre ± 4 distances', 12, INK, 700, 'middle')
    f.text(cx - 4, y + 296, '× stride 8 px → x1 y1 x2 y2', 12, MUTED, 400, 'middle')

    # ---- 3: class head
    x, y = 8, 324
    panel(x, y, 480, 282, 3, 'Class head 1×80×80×80: 80 scores per cell')
    f.text(x + 14, y + 52, 'One cell, one number per class (schematic, shown after the sigmoid).', 12, MUTED)
    base = y + 196
    pitch3, w3 = 5.5, 4.2
    ax0 = x + 20
    for i in range(80):
        v = 0.02 + 0.07 * abs(math.sin(i * 2.7 + 1))
        if i == 0:
            v = 0.12
        if i == 5:
            v = 0.86
        h = 112 * v
        f.rect(ax0 + i * pitch3, base - h, w3, h, VERM if i == 5 else BLUE, '#f4b393' if i == 5 else CLSF, 0, 0.9)
    f.line(ax0 - 2, base + 1, ax0 + 80 * pitch3, base + 1, SLATE, 1.5)
    f.text(ax0 + 5 * pitch3 + w3 / 2 + 8, base - 112 * 0.86 - 6, 'bus · class id 5 · 0.86', 12.5, VERM, 700, halo=True)
    f.text(ax0, base + 17, 'id 0', 11.5, MUTED)
    f.text(ax0 + 5 * pitch3 + w3 / 2, base + 31, 'person is id 0, bus is id 5', 11.5, MUTED)
    f.text(ax0 + 80 * pitch3, base + 17, 'id 79', 11.5, MUTED, 400, 'end')
    f.text(x + 14, y + 248, 'class = the object type (person, bus …; the COCO list has 80).', 12.5, INK)
    f.text(x + 14, y + 266, 'The tallest bar names the class; its value is the score.', 12.5, INK)

    # ---- 4: yolov5 vs yolov8
    x = 500
    panel(x, y, 492, 282, 4, 'How the numbers are packed: YOLOv5 vs YOLOv8')
    f.text(x + 16, y + 54, 'YOLOv5 · ONE tensor 1×255×80×80 · one zp and scale for all', 12.5, INK, 700)
    for a in range(3):
        gx5 = x + 16 + a * 154
        f.text(gx5 + 73, y + 76, 'anchor %d · 85' % a, 12, INK, 700, 'middle')
        for sx, sw_, fl, st, lab in ((0, 40, BOXF, BROWN, 'box 4'), (40, 28, OBJF, PURPLE, 'obj 1'), (68, 78, CLSF, BLUE, 'class 80')):
            f.rect(gx5 + sx, y + 84, sw_, 34, st, fl, 0, 1.5)
            f.text(gx5 + sx + sw_ / 2, y + 105, lab, 11, INK, 700, 'middle')
    f.text(x + 16, y + 138, '255 = 3 anchors × (4 box + 1 objectness + 80 class); widths not to scale', 12, MUTED)
    f.text(x + 16, y + 168, 'YOLOv8 · TWO tensors per grid · each has its own zp and scale', 12.5, INK, 700)
    f.box(x + 16, y + 180, 200, 50, 'box  1×64×80×80', ['4 sides × 16 bins'], BROWN, BOXF, center=True, tsize=13, lsize=12)
    f.box(x + 232, y + 180, 244, 50, 'class  1×80×80×80', ['80 class scores'], BLUE, CLSF, center=True, tsize=13, lsize=12)
    f.text(x + 16, y + 252, 'YOLOv8: no anchors, no objectness; the best class score is the confidence.', 12, INK)
    f.text(x + 16, y + 270, 'anchor = a preset box size · objectness = "is anything here?" (both in L07)', 12, MUTED)
    f.legend(14, 628, [('fill', CELL, 'the cell being read'), ('fill', BOXF, 'box numbers'), ('fill', OBJF, 'objectness'),
                       ('fill', CLSF, 'class scores')])
    return f.html()


def _arrow_head(f, x1, y1, x2, y2, col, sw=2, hs=8):
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - hs * math.cos(ang), y2 - hs * math.sin(ang)
    px, py = -math.sin(ang) * hs * 0.5, math.cos(ang) * hs * 0.5
    f.line(x1, y1, bx, by, col, sw)
    f.add('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>' % (x2, y2, bx + px, by + py, bx - px, by - py, col))


def figure_cell_box():
    f = Fig('l05f', 444, 'One cell predicts one box: the four distances belong to the box, not to the cell',
            'Schematic crop of the 80 by 80 grid, 12 by 13 cells, one cell is 8 by 8 pixels. The yellow cell has its red centre dot. '
            'The blue box is the predicted object box. From the cell centre the distances to the box edges are left 3.2, right 2.1, top 5.6 and bottom 4.4 '
            'cells, drawn to scale; they differ because the cell lies at the lower right of the object. Multiplied by 8 pixels they give 26, 17, 45 and 35 pixels.')
    x, y, c = 8, 10, 24
    f.rect(x, y, 420, 424, SLATE, '#f8fafc', 10, 1.5)
    f.text(x + 14, y + 26, 'Zoom into the 80×80 grid (1 cell = 8×8 px)', 13.5, INK, 700)
    gx, gy = x + 66, y + 46
    f.rect(gx, gy, 12 * c, 13 * c, '#94a3b8', '#f8fafc', 0, 1.4)
    f.add('<g opacity="0.82" transform="translate(%g %g)"><circle cx="222.8" cy="130" r="19" fill="#dbeafe" stroke="#93c5fd" stroke-width="1.2"/>'
          '<path d="M196 158 Q222.8 148 249.6 158 L263 224 Q264 232 256 233 L249 233 L245 190 L244 248 L250 328 Q250 335 241 335 L234 335 L226 266 '
          'L219.6 266 L211.6 335 L204.6 335 Q195.6 335 195.6 328 L201.6 248 L200.6 190 L196.6 233 L189.6 233 Q181.6 232 182.6 224 Z" '
          'fill="#dbeafe" stroke="#93c5fd" stroke-width="1.2"/></g>' % (gx - 80, gy - 54))
    for k in range(1, 12):
        f.line(gx + k * c, gy, gx + k * c, gy + 13 * c, '#cbd5e1', 0.9)
    for k in range(1, 13):
        f.line(gx, gy + k * c, gx + 12 * c, gy + k * c, '#cbd5e1', 0.9)
    cx, cy = gx + 6.5 * c, gy + 7.5 * c
    bx0, by0 = cx - 3.2 * c, cy - 5.6 * c
    f.rect(bx0, by0, 5.3 * c, 10 * c, '#0072B2', '#e8f2fa', 2, 3, opacity=0.55)
    f.rect(bx0, by0, 5.3 * c, 10 * c, '#0072B2', 'none', 2, 3)
    mx, my = bx0 + 2.65 * c, by0 + 5 * c
    f.line(mx - 5, my, mx + 5, my, '#475569', 1.8)
    f.line(mx, my - 5, mx, my + 5, '#475569', 1.8)
    f.text(mx - 9, my - 6, 'box centre', 11, '#475569', 600, 'end', halo=True)
    f.rect(cx - c / 2, cy - c / 2, c, c, '#b45309', '#f6c445', 0, 2)
    for x2, y2 in ((bx0 + 4, cy), (bx0 + 5.3 * c - 3, cy), (cx, by0 + 4), (cx, by0 + 10 * c - 3)):
        _arrow_head(f, cx + (5 if x2 > cx else -5 if x2 < cx else 0), cy + (5 if y2 > cy else -5 if y2 < cy else 0), x2, y2, VERM)
    f.circle(cx, cy, 4.5, VERM, VERM, 1.5)
    for lab, lx, ly, anc in (('left 3.2', cx - 41, cy + 17, 'middle'), ('right 2.1', cx + 56, cy + 13, 'start'),
                             ('top 5.6', cx - 8, cy - 72, 'end'), ('bottom 4.4', cx - 8, cy + 63, 'end')):
        f.text(lx, ly, lab, 11.5, VERM, 700, anc, mono=True, halo=True)
    f.text(x + 210, y + 392, 'Schematic crop, 12×13 cells · 1 cell = 8 px', 12, MUTED, 400, 'middle')
    f.text(x + 210, y + 410, 'Box = 5.3 × 10.0 cells = 42 × 80 px (drawn to scale)', 12, MUTED, 400, 'middle')

    rx, rw = 444, 548
    f.rect(rx, 10, rw, 66, '#0072B2', '#f8fafc', 9, 1.8)
    f.rect(rx + 14, 24, 16, 16, '#0072B2', '#dbeafe', 3, 2.2)
    f.text(rx + 40, 38, 'Blue box = the predicted object box', 13.5, INK, 700)
    f.text(rx + 14, 60, 'Its 4 edges (left, top, right, bottom) belong to the box, not to the yellow cell.', 12, MUTED)
    f.rect(rx, 86, rw, 66, '#b45309', '#fffbeb', 9, 1.8)
    f.rect(rx + 14, 100, 16, 16, '#b45309', '#f6c445', 3, 1.8)
    f.text(rx + 40, 114, 'Yellow cell = one cell of the grid (the "observer")', 13.5, INK, 700)
    f.text(rx + 14, 136, 'A fixed 8×8 px square. In YOLOv8 every cell predicts its own box.', 12, MUTED)
    f.rect(rx, 162, rw, 92, VERM, '#fff7ed', 9, 1.8)
    f.circle(rx + 22, 177, 5.5, VERM, VERM, 1.5)
    f.text(rx + 40, 182, 'Red dot = the exact centre of the yellow cell', 13.5, INK, 700)
    f.text(rx + 14, 204, 'The dot is always in the middle of the cell. The cell itself sits at the lower right of the object,', 12, MUTED)
    f.text(rx + 14, 221, 'so the distances to the 4 box edges are not symmetric:', 12, MUTED)
    f.text(rx + 14, 243, 'left 3.2 ≠ right 2.1   |   top 5.6 ≠ bottom 4.4', 12.5, VERM, 700, mono=True)
    f.rect(rx, 264, rw, 118, SLATE, WHITE, 9, 1.5)
    f.text(rx + 14, 286, 'From distances to pixels and corners (× stride 8 px)', 13.5, INK, 700)
    for i, (n, d) in enumerate((('left  ', 3.2), ('top   ', 5.6), ('right ', 2.1), ('bottom', 4.4))):
        f.text(rx + 14, 310 + i * 17, '%s %.1f cells × 8 = %.1f ≈ %d px' % (n, d, d * 8, round(d * 8)), 12, INK, 400, mono=True)
    for i, t in enumerate(('x1 = (cx − 3.2) × 8', 'x2 = (cx + 2.1) × 8', 'y1 = (cy − 5.6) × 8', 'y2 = (cy + 4.4) × 8')):
        f.text(rx + 318, 310 + i * 17, t, 12, INK, 700, mono=True)
    f.text(rx + 318, 377, 'cx, cy = cell centre in cells', 11, MUTED)
    f.rect(rx, 392, rw, 42, '#93c5fd', '#eef6fc', 9, 1.5)
    f.text(rx + 14, 410, '3.2 = 0.5 (half of its own cell) + 1 + 1 + 0.7 (the edge falls inside the 4th cell).', 12, INK)
    f.text(rx + 14, 427, 'Many cells on one object compute almost the same box → NMS keeps only the best.', 12, INK, 700)
    return f.html()


def figure_dfl():
    f = Fig('l05g', 452, 'From 16 bin weights to one distance (DFL)',
            'Three steps for one side of the box, for example the left side. The NPU outputs 16 raw scores. The CPU turns them into 16 weights with softmax, '
            'here 15 percent on bin 2, 55 on bin 3, 25 on bin 4 and 5 on bin 5. The weighted average 2 times 0.15 plus 3 times 0.55 plus 4 times 0.25 plus 5 times 0.05 '
            'is 3.20 cells. The four sides together give 4 times 16 equals 64 numbers per cell.')
    for i, (kind, t, ls) in enumerate((('hw', 'NPU output: 16 numbers', ['one side (e.g. left): 16 raw scores']),
                                       ('app', 'CPU: softmax 归一化指数函数', ['gives 16 weights p_i, sum = 100 %']),
                                       ('app', 'CPU: weighted average', ['one continuous distance = 3.20 cells']))):
        _lay(f, 8 + i * 346, 18, 290, 56, t, ls, kind, tsize=14, lsize=12.5)
        if i:
            f.arrow([(8 + i * 346 - 56, 46), (8 + i * 346, 46)], 'call')
    y, x = 94, 8
    f.rect(x, y, 580, 262, SLATE, '#f8fafc', 10, 1.5)
    f.text(x + 14, y + 26, 'Left side as an example: 16 bins (0…15) and their weights p_i', 13.5, INK, 700)
    w = [0.0] * 16
    w[2], w[3], w[4], w[5] = 0.15, 0.55, 0.25, 0.05
    ax0, pitch, base, sc = x + 46, 32, y + 210, 250
    for v in (0.2, 0.4, 0.6):
        f.line(ax0 - 6, base - sc * v, ax0 + 16 * pitch, base - sc * v, '#cbd5e1', 1, '4 3')
        f.text(ax0 - 10, base - sc * v + 4, '%d%%' % round(v * 100), 11, MUTED, 400, 'end', mono=True)
    f.text(ax0 - 10, base + 4, '0%', 11, MUTED, 400, 'end', mono=True)
    for i, v in enumerate(w):
        h = max(sc * v, 3)
        on = v > 0
        f.rect(ax0 + i * pitch + 3, base - h, 24, h, '#b45309' if on else '#c9a34a', '#f6c445' if i == 3 else '#f6dfa9', 2, 1.4 if on else 0.8)
        if on:
            f.text(ax0 + i * pitch + 15, base - h - 5, '%d%%' % round(v * 100), 11.5, INK, 700, 'middle', mono=True, halo=True)
        f.text(ax0 + i * pitch + 15, base + 16, str(i), 11.5, MUTED, 400, 'middle', mono=True)
    e = sum(i * v for i, v in enumerate(w))
    mx = ax0 + e * pitch + 15
    f.line(mx, base + 3, mx, y + 48, VERM, 2.5)
    f.line(mx, y + 48, ax0 + 150, y + 48, VERM, 1.5)
    f.rect(ax0 + 150, y + 36, 200, 24, VERM, VERM, 12, 1)
    f.text(ax0 + 250, y + 52.5, 'weighted average = %.2f cells' % e, 12.5, WHITE, 700, 'middle')
    f.text(ax0 + 8 * pitch, base + 38, 'bin i = a fixed integer distance (unit: cell)', 12.5, INK, 700, 'middle')

    x = 604
    f.rect(x, y, 388, 262, SLATE, '#f8fafc', 10, 1.5)
    f.text(x + 16, y + 26, 'Weighted average', 13.5, INK, 700)
    f.text(x + 16, y + 48, 'distance = Σ (bin i × weight p_i)', 12.5, VERM, 700, mono=True)
    for j, (i, v) in enumerate(((2, .15), (3, .55), (4, .25), (5, .05))):
        yy = y + 78 + j * 22
        if i == 3:
            f.rect(x + 10, yy - 15, 368, 21, '#f6c445', '#fdf1c7', 3, 0.5)
        f.text(x + 16, yy, 'bin %d : %d × %.2f = %.2f' % (i, i, v, i * v), 12.5, INK, 400, mono=True)
    f.text(x + 16, y + 176, 'other 12 bins ≈ 0.00', 12, MUTED, 400, mono=True)
    f.line(x + 14, y + 186, x + 374, y + 186, MUTED, 1)
    f.text(x + 16, y + 205, 'Total: weights 1.00 | distance %.2f cells' % e, 12.5, VERM, 700, mono=True)
    for j, t in enumerate(('Integer bins can still give a fractional distance.', 'Predicting 16 weights (DFL) also lets the model show',
                           'how unsure it is about where the edge is.')):
        f.text(x + 16, y + 226 + j * 15, t, 11.5, MUTED)

    y = 366
    f.rect(8, y, 984, 76, SLATE, '#f8fafc', 10, 1.5)
    f.text(22, y + 24, 'The 4 sides together = the 64 box numbers of one cell', 13.5, INK, 700)
    for i, (n, d) in enumerate((('left', '3.2'), ('top', '5.6'), ('right', '2.1'), ('bottom', '4.4'))):
        f.rect(22 + i * 186, y + 34, 176, 32, '#b45309', '#fffbeb', 8, 1.5)
        f.text(22 + i * 186 + 88, y + 55, '%s: 16 numbers → %s' % (n, d), 13, INK, 700, 'middle')
    f.rect(766, y + 34, 208, 32, INK, INK, 8, 1.5)
    f.text(870, y + 55, '= 4 × 16 = 64 numbers', 13, WHITE, 700, 'middle')
    return f.html()


def figure_reach():
    f = Fig('l05h', 420, 'A small cell is not a narrow view: the receptive field',
            'Schematic. A cell of the grid covers only 8 by 8 pixels, but the convolution layers before it let it see a much larger area, the receptive field. '
            'Left: a bus in the 640 by 640 input, the cell in the lower right of the bus, the green dashed circle for what the cell can see, and the blue box it predicts. '
            'Right: with at most 15 bins a side reaches at most 15 times the stride: 120 pixels on the 80 by 80 grid, 240 on the 40 by 40 grid and 480 on the 20 by 20 grid.')
    TEAL = '#0f766e'
    x, y = 8, 10
    f.rect(x, y, 470, 400, SLATE, '#f8fafc', 10, 1.5)
    f.text(x + 14, y + 26, 'A small cell is not a narrow view', 13.5, INK, 700)
    ix, iy, S = x + 16, y + 46, 200
    f.add('<defs><clipPath id="l05h-clip"><rect x="%g" y="%g" width="%g" height="%g"/></clipPath></defs>' % (ix, iy, S, S))
    f.rect(ix, iy, S, S, SLATE, WHITE, 0, 1.5)
    for k in range(1, 10):
        f.line(ix + k * 20, iy, ix + k * 20, iy + S, '#e2e8f0', 0.8)
        f.line(ix, iy + k * 20, ix + S, iy + k * 20, '#e2e8f0', 0.8)
    ccx, ccy = ix + 126, iy + 112
    f.add('<g clip-path="url(#l05h-clip)"><circle cx="%g" cy="%g" r="88" fill="%s" fill-opacity="0.14" stroke="%s" stroke-width="2.5" stroke-dasharray="6 4"/></g>'
          % (ccx, ccy, TEAL, TEAL))
    f.rect(ix + 36, iy + 62, 128, 84, '#0072B2', '#dbeafe', 8, 3)
    for k in range(3):
        f.rect(ix + 46 + k * 38, iy + 72, 30 if k < 2 else 40, 22, '#93c5fd', '#eff6ff', 3, 1.2)
    f.circle(ix + 66, iy + 148, 11, SLATE, '#9ca3af', 2)
    f.circle(ix + 134, iy + 148, 11, SLATE, '#9ca3af', 2)
    f.rect(ccx - 5, ccy - 5, 10, 10, '#b45309', '#f6c445', 0, 2)
    f.text(ix + S / 2, iy + S + 18, '640×640 input (schematic; the cell is drawn', 11.5, MUTED, 400, 'middle')
    f.text(ix + S / 2, iy + S + 33, 'far bigger than its real 8×8 px)', 11.5, MUTED, 400, 'middle')
    for i, (kind, t) in enumerate((('cell', 'Yellow cell: its position'), ('rf', 'Green circle: what it sees'),
                                   ('box', 'Blue box: the edge it infers'))):
        yy = y + 312 + i * 22
        if kind == 'cell':
            f.rect(x + 16, yy - 10, 14, 14, '#b45309', '#f6c445', 2, 1.8)
        elif kind == 'rf':
            f.circle(x + 23, yy - 3, 8, TEAL, '#d6ece9', 1.8)
        else:
            f.rect(x + 16, yy - 10, 14, 14, '#0072B2', '#dbeafe', 2, 2.2)
        f.text(x + 40, yy + 1, t, 12, INK)
    cards = (('Stacked 3×3 convolutions', ['The view widens layer by layer:', '3×3 → 5×5 → … hundreds of px']),
             ('FPN + SPPF feature fusion', ['Context from the coarse 20×20', 'grid flows back to the 80×80 grid']),
             ('Analogy', ['Standing on one 8×8 tile with', 'an aerial map of the street:', 'precise position, wide view.']))
    for i, (t, ls) in enumerate(cards):
        f.box(x + 236, y + 46 + i * 112, 222, 100, t, ls, TEAL if i == 2 else SLATE, '#f0faf8' if i == 2 else WHITE, tsize=14, lsize=12)

    x = 494
    f.rect(x, y, 498, 400, SLATE, '#f8fafc', 10, 1.5)
    f.text(x + 14, y + 26, 'Three grids, three jobs', 13.5, INK, 700)
    f.text(x + 14, y + 46, 'At most 15 bins: one side reaches at most 15 × stride from the cell centre.', 12, MUTED)
    rows = (('80×80 fine grid', 8, 'small objects · precise position', ORANGE, '#f6c445'),
            ('40×40 middle grid', 16, 'medium objects', BLUE, '#7dbbea'),
            ('20×20 coarse grid', 32, 'large objects (e.g. a bus)', TEAL, '#2f9488'))
    for i, (t, st, role, col, fl) in enumerate(rows):
        ry = y + 62 + i * 88
        f.rect(x + 12, ry, 474, 78, '#cbd5e1', WHITE, 8, 1.2)
        f.text(x + 24, ry + 24, t, 13.5, INK, 700)
        f.text(x + 24 + tw(t, 13.5, True) + 8, ry + 24, 'stride %d' % st, 12, MUTED, 400, mono=True)
        pw = tw(role, 11.5, True) + 20
        f.rect(x + 474 - pw, ry + 9, pw, 22, col, WHITE, 11, 1.4)
        f.text(x + 474 - pw / 2, ry + 24, role, 11.5, INK, 700, 'middle')
        f.rect(x + 24, ry + 44, 15 * st * 0.6, 18, col, fl, 3, 1.5)
        f.text(x + 24 + 15 * st * 0.6 + 10, ry + 58, 'reach 15 × %d = %d px' % (st, 15 * st), 12, INK, 700, mono=True)
    f.rect(x + 12, y + 330, 474, 58, VERM, '#fff7ed', 9, 1.8)
    f.text(x + 24, y + 350, 'Key point: the stride sets how far apart the observers stand;', 12.5, INK, 700)
    f.text(x + 24, y + 367, 'the receptive field sets how far each one can see.', 12.5, VERM, 700)
    f.text(x + 24, y + 383, '(15 × stride is only the upper limit; training decides which grid takes which object.)', 11, MUTED)
    return f.html()


FIGURE = figure()
FIGURE_POST = figure_post()
FIGURE_TENSOR = figure_tensor()
FIGURE_CELLBOX = figure_cell_box()
FIGURE_DFL = figure_dfl()
FIGURE_REACH = figure_reach()
FIGURE_NMS = figure_nms()
FIGURE_YOLOV5_RANGES = figure_yolov5_ranges()


LAB = dict(
    num=5, file='L05_rknn_c_api.html', title='The RKNN C API: tensors, quantization and where the milliseconds go',
    zh='RKNN C API：张量属性、量化参数与时间分解',
    goal=P('Talk to the NPU with the C API that every product app uses (<code>rknn_api.h</code>, <code>librknnrt.so</code>). Print each tensor\'s shape, '
           'layout, data type, zero point and scale; read <b>quantization</b> 量化 parameters like a datasheet; and split one inference into input set, '
           'NPU run and output get — with float and with int8 outputs.'),
    outline=['The call sequence: <code>rknn_init → rknn_query → rknn_inputs_set → rknn_run → rknn_outputs_get → rknn_outputs_release → rknn_destroy</code>',
             'Tensor attributes: dims, fmt (NHWC/NCHW), type (INT8), qnt (AFFINE: zp + scale)',
             'Affine int8: <code>real = (q − zp) × scale</code>',
             '<code>RKNN_QUERY_PERF_RUN</code>: pure NPU time',
             '<code>want_float=1</code> vs <code>0</code>: who de-quantizes, and what it costs'],
    background=(
        READ('Top: the C API calls in order. Middle: where one yolov8n frame spends its time (measured in hands-on step 1). '
             'Bottom: how to read an int8 tensor with its zero point and scale.'),
        FIGURE,
        P('An INT8 model stores every tensor as 8-bit integers plus two numbers per tensor: <b>scale</b> and <b>zero point</b>. The output of YOLOv8\'s class head '
          'with <code>zp=117, scale=0.128</code> can only represent (−128−117)×0.128 = −31.3 … (127−117)×0.128 = +1.28 — logits 对数几率, before the sigmoid S型函数. '
          'The toolkit\'s YOLOv5 outputs have <code>zp=−128, scale=1/255</code>: range 0 … 1, so the <b>sigmoid is already inside the model</b>. '
          'The quantization parameters tell you how the model was exported (L07).'),
        '<span id="out-tensor"></span>',
        READ('Reading the output tensors of yolov8n and yolov5. 1: what the four numbers of <code>1×64×80×80</code> mean. 2: the 64 numbers of one cell are 4 sides × 16 bins, '
             'which give one box. 3: the class head has one score per class. 4: how YOLOv5 and YOLOv8 pack these numbers (schematic 示意图, not measured).'),
        FIGURE_TENSOR,
        READ('Zoom into panel 2, part 1. The yellow cell is one cell of the grid; the blue box is the box it predicts. The four distances are measured from the cell centre to the box edges.'),
        FIGURE_CELLBOX,
        '<span id="dfl"></span>',
        READ('Zoom into panel 2, part 2. How the 16 bin weights of one side become one distance (DFL, L08).'),
        FIGURE_DFL,
        '<span id="reach"></span>',
        READ('Zoom into panel 2, part 3. A cell is only 8×8 px, yet it predicts a large box: the receptive field 感受野 and the three grids (schematic 示意图).'),
        FIGURE_REACH,
        READ('Left to right: the NPU run, the library call, then four steps of your code. The line under the boxes shows how many items are left after each step. '
             'Below: what a bounding box is, and what the code finally returns.'),
        FIGURE_POST,
        P('<b>The NPU does the detection, but it answers in an encoded form.</b> The network has already looked at the picture: its numbers do contain the objects. '
          'They are just not yet readable as "box, score, name". For yolov8n the NPU returns six int8 tensors: for each of the 8,400 cells of the picture '
          '(80×80 + 40×40 + 20×20), 80 class <b>logits</b> (one per class, any number, not yet a probability) and 64 numbers that encode a box. '
          'Four steps of <b>your code</b> decode them into the answer:'),
        UL(['<b>1 score</b>: take the best class logit of each cell and keep the cell only if it passes the threshold (confidence 0.25 is logit −1.1). '
            'The <b>sigmoid</b> then squeezes the logit into 0 … 1: that is the confidence. On <code>bus.jpg</code>, 8,400 cells became 40.',
            '<b>2 box</b>: the 64 numbers are 4 sides × 16 bins. DFL (L08) turns them into the distance from the cell centre to each side, '
            'which gives the corners <code>(x1, y1, x2, y2)</code> on the 640×640 input.',
            '<b>3 NMS</b> (non-maximum suppression 非极大值抑制): neighbouring cells see the same object, so many boxes overlap. Keep the best one and '
            'drop boxes of the same class that overlap it with IoU 交并比 above 0.45. 40 boxes became 5.',
            '<b>4 name</b>: undo the letterbox (L01) and use the class id as a line number in the label file: id 5 is <code>bus</code>.']),
        READ('Step 3 in detail. 1: every cell predicts on its own. 2: so one object gets several boxes. 3: IoU measures how much two boxes overlap. '
             '4: NMS keeps the best box and drops the overlapping ones (schematic 示意图: the numbers are for learning, not measured).'),
        FIGURE_NMS,
        P('Where the int8 formula fits: <code>(q − zp) × scale</code> is applied on the CPU <b>after</b> the NPU run and <b>before</b> step 1 — '
          'inside <code>rknn_outputs_get</code> when <code>want_float = 1</code>, or in your code only for the cells that pass the threshold when '
          '<code>want_float = 0</code> (the C++ code of L12 does this).'),
        BOX('tip', 'Why is this not done on the NPU?',
            P('The complete yolov8n has this decoder inside and gives one <code>1×84×8400</code> output, but it does not run on this NPU: the conversion printed '
              '<code>REGTASK</code> errors (L08, step 3). So we cut the model after the six convolutions and decode on the CPU. '
              'That costs 8.4 ms in Python for <code>bus.jpg</code>, small next to the 39.9 ms on the NPU. '
              'YOLOv5 (L07) is similar: one export has the sigmoid inside the model, but the box decode and the NMS are still CPU code.')),
        BOX('tip', 'Why is want_float = 0 faster, when the NPU time is the same?',
            P('The NPU part is about 39 ms in both rows. The difference is CPU work in <code>rknn_outputs_get</code>: with <code>want_float = 1</code> '
              'the runtime converts all 1.2 million output values of yolov8n to float32 (24.7 ms of CPU instead of 6.9). '
              'With <code>want_float = 0</code> you get the int8 values and de-quantize only the few cells above the threshold.')
            + UL(['Compare in int8: quantize the threshold once per tensor, e.g. <code>logit(0.25)</code> → q, then compare integers.',
                  'Always call <code>rknn_outputs_release</code> after <code>rknn_outputs_get</code>, or memory grows.'])),
        KEYWORDS(['<b>scale / zero point</b>: <code>real = (q − zp) × scale</code>; every tensor has its own pair (printed by <code>rknn_info</code>).',
                  '<b>logit 对数几率</b>: the raw class score of the model, any number (−31.3 … +1.28 here). The sigmoid turns it into a confidence.',
                  '<b>sigmoid S型函数</b>: <code>1 / (1 + e<sup>−x</sup>)</code>; squeezes any number into 0 … 1. Logit 0 gives 0.5; logit −1.1 gives 0.25.',
                  '<b>bounding box 边界框</b>: a rectangle around one object, written as <code>(x1, y1, x2, y2)</code> pixels: top-left and bottom-right corner.',
                  '<b>cell</b>: one square of the output grid; at stride 8 it covers 8×8 input pixels and makes its own prediction.',
                  '<b>side and bin 分档</b>: a box has 4 sides (left, top, right, bottom); each side has 16 bin scores, and their weighted average is the distance from the cell centre (DFL).',
                  '<b>class</b>: the object type (person, bus …); the class head has one score per class, 80 for COCO.',
                  '<b>NMS</b>: non-maximum suppression 非极大值抑制; removes overlapping duplicates of the same object (IoU 交并比 above 0.45), keeps the best score.',
                  '<b>want_float</b>: a flag per output in <code>rknn_outputs_get</code>: 1 = runtime returns float32, 0 = raw int8.',
                  '<b>RKNN_QUERY_PERF_RUN</b>: asks the runtime how long the last <code>rknn_run</code> took on the NPU alone.',
                  '<b>stride (of a tensor row)</b>: bytes per row in memory, sometimes padded; the <code>size_with_stride</code> warning is about this padding.'])),
    steps=(
        STEP(1, 'Build (if L00 step 5 was skipped) and run on the YOLOv8 model',
             CMD('board', '''cd ~/claude-lab/app
make -C c
./build/rknn_info models/yolov8n_cut_rk3566_i8.rknn 50'''),
             REF('L05_rknn_info.txt', 'yolov8n_cut'),
             P('<code>stride_size</code> &gt; <code>size</code> on the 20×20 outputs: the NPU pads rows to an alignment; that is what the harmless '
               '<code>size_with_stride</code> warning is about. <code>rknn_outputs_get</code> removes the padding for you.')),
        STEP(2, 'Compare the two YOLOv5 exports',
             CMD('board', '''./build/rknn_info models/yolov5s_relu_rk3566_i8.rknn 50
./build/rknn_info models/yolov5s_demo150_rk3566.rknn 50'''),
             OUT(ref('L05_rknn_info.txt', 'yolov5s_relu', grep=r'out\[|want_float') + '\n---\n' +
                 ref('L05_rknn_info.txt', 'yolov5s_demo150', grep=r'out\[|want_float')),
             P('Both <code>out[0]</code> tensors 张量 have 255 channels 通道. To read the scores, use <code>real = (q − zp) × scale</code>. '
               'The <b>zero point 零点</b> <code>zp</code> is the stored number that means real zero. The <b>scale 缩放系数</b> is the change in '
               'the real value when <code>q</code> goes up by one. Use the two <code>INT8</code> limits, −128 and 127, to find what each output can store.'),
             FIGURE_YOLOV5_RANGES,
             UL(['<b>ReLU.</b> With <code>zp = −128</code> and scale about <code>1/255</code>, the endpoints 端点 are '
                 '<code>(−128 + 128) / 255 = 0</code> and <code>(127 + 128) / 255 = 1</code>. That range fits scores after '
                 '<b>sigmoid S型函数</b>, which puts scores between 0 and 1.',
                 '<b>Demo.</b> With <code>zp = 83</code>, the endpoints are <code>(−128 − 83) × 0.093136 ≈ −19.65</code> and '
                 '<code>(127 − 83) × 0.093136 ≈ 4.10</code>. This range fits <b>logits 对数几率</b>, the scores before sigmoid. '
                 'For example, <code>q = 83</code> gives a logit of 0, which the decoder turns into a score of 0.5.']),
             P('The ranges are clues. The way each model was exported 导出 confirms where sigmoid runs. '
               'L07 shows how the decoder handles each model.')),
        STEP(3, 'ResNet18 for contrast',
             CMD('board', '''./build/rknn_info models/resnet18_rk3566.rknn 50'''),
             REF('L05_rknn_info.txt', 'resnet18', grep=r'memory|in \[|out\[|want_float'),
             P('One 1000-byte output: float conversion costs nothing measurable. For YOLO the outputs are 1–2 MB, and <code>want_float=1</code> costs 11–17 ms per frame.')),
        STEP(4, 'Read the code',
             UL(['<code>c/rknn_info.c</code>: ~170 lines, every API call with error checks. Find <code>RKNN_QUERY_PERF_RUN</code> and <code>want_float</code>.',
                 '<code>cpp/src/rknn_yolo.hpp</code> (L12) uses <code>want_float = 0</code> and de-quantizes only the cells above the threshold.',
                 'Header: <code>include/rknn_api.h</code> copied from the vendor rknpu2 1.5.0 runtime — it must match the board library version.']))),
    tips=['Always query attributes at runtime instead of hard-coding shapes; the same code then handles 3-output YOLOv5 and 6-output YOLOv8.',
          '<code>rknn_outputs_release</code> after every <code>rknn_outputs_get</code>, or memory grows.',
          'One context is not thread-safe. Use one context per thread (what our pipelines do); <code>rknn_dup_context</code> can share weights.',
          'The NPU clock is scaled by devfreq (200–900 MHz on this board, <code>/sys/class/devfreq/fde40000.npu</code>); idle readings show 600 MHz. Timings vary a few percent between runs.',
          'Zero-copy (<code>rknn_create_mem</code> + <code>rknn_set_io_mem</code>) removes the remaining input/output copies; it is the next step after this course.'],
    questions=[
        ('An output has <code>zp=−58, scale=0.1177</code>. The int8 value is 10. What is the real value?',
         P('(10 − (−58)) × 0.1177 = 8.0.')),
        ('Which part of a YOLO inference does <code>want_float=0</code> speed up and why?',
         P('<code>rknn_outputs_get</code>: the runtime no longer converts ~1.2 M int8 values to float32 on the CPU; your decoder converts only the few cells it needs.')),
        ('How can you tell from <code>rknn_info</code> alone whether a YOLOv5 export has sigmoid inside the model?',
         P('Look at the output quantization: range (−128−zp)×scale … (127−zp)×scale. 0…1 (zp −128, scale 1/255) means probabilities, i.e. sigmoid inside.')),
        ('Why is the input type INT8 with zp −128 although you pass uint8?',
         P('The model was converted with mean 0 / std 255; the runtime maps uint8 0…255 to int8 −128…127 with scale 1/255, folding the normalization into quantization.'))],
    interview=[
        ('Explain affine int8 quantization and how it affects post-processing on an NPU.',
         P('Each tensor stores q in −128…127 with real = (q − zp) × scale, chosen from calibration data. Post-processing can compare thresholds in the int8 domain '
           '(quantize the threshold once) and de-quantize only candidates. Mixing values of very different ranges in one tensor (boxes 0–640 and probabilities 0–1) destroys precision — see L08.')),
        ('Your NPU run is 40 ms but the frame takes 60 ms in the API. Where do the 20 ms go?',
         P('Input layout/type conversion on the CPU, output de-quantization and layout conversion, and synchronization. Measure with PERF_RUN vs wall time, '
           'switch to int8 outputs, then zero-copy buffers.'))],
    files=['<code>app/c/rknn_info.c</code> · <code>app/c/Makefile</code> · <code>app/include/rknn_api.h</code> (rknpu2 1.5.0)'],
    done=['You can read every column of the <code>rknn_info</code> table',
          'You can compute a real value from (q, zp, scale) and the representable range of an output',
          'You can state the float-vs-int8 output cost measured on your board'],
)
