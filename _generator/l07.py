from lib import *


def figure_grids():
    f = Fig('l07c', 530, 'One photo, three grids, and the output tensors of each grid',
            'The 640 by 640 photo is cut into cells three times: 80 by 80 cells of 8 pixels for small objects, 40 by 40 cells of 16 pixels '
            'for medium objects and 20 by 20 cells of 32 pixels for large objects. For each grid YOLOv8n returns two tensors: where, with 64 '
            'numbers per cell, and what, with 80 numbers per cell, one score for each of the 80 classes; 3 grids times 2 gives 6 tensors. YOLOv5s returns one tensor per grid with '
            '255 numbers per cell, where, objectness and what mixed; 3 grids times 1 gives 3 tensors.')
    WHERE, OBJ, WHAT = '#fdecc8', '#e9e1f5', '#dcebf7'

    def stack(x, y, w, h, fill, title):
        for k in (2, 1, 0):
            f.rect(x + k * 5, y - k * 5, w, h, BROWN, fill if k == 0 else WHITE, 4, 1.5)
        f.text(x + w / 2, y + h / 2 + 5, title, 13, INK, 700, 'middle')

    f.text(14, 22, 'Warm-up: the photo is cut into cells three times, and each grid gives its own output tensors', 15, INK, 700)
    f.rect(14, 44, 150, 150, GREY, LIGHT[GREY], 6, 1.5)
    f.text(89, 112, 'your photo', 13, INK, 700, 'middle')
    f.text(89, 130, '640 × 640', 12.5, MUTED, 400, 'middle')
    f.text(89, 146, '(letterbox, L01)', 12, MUTED, 400, 'middle')
    f.arrow([(166, 119), (198, 119)], 'data')
    S = 150
    grids = ((80, 8, 'small objects'), (40, 16, 'medium objects'), (20, 32, 'large objects'))
    for i, (n, px, use) in enumerate(grids):
        x, y = 200 + i * 240, 44
        cx = x + S / 2
        f.rect(x, y, S, S, SLATE, '#f8fafc', 0, 1.5)
        c = S / n
        for j in range(1, n):
            f.line(x + j * c, y, x + j * c, y + S, '#c9d3df', 0.4)
            f.line(x, y + j * c, x + S, y + j * c, '#c9d3df', 0.4)
        k = n // 2
        f.rect(x + k * c, y + k * c, c, c, BLUE, BLUE, 0, 0.5)
        f.text(cx, y + S + 19, 'grid %d × %d cells' % (n, n), 13, INK, 700, 'middle')
        f.text(cx, y + S + 36, '1 cell = %d × %d px → %s' % (px, px, use), 12, MUTED, 400, 'middle')
        # YOLOv8n: two tensors under this grid
        f.arrow([(cx - 58, 236), (cx - 58, 254)], 'thin')
        f.arrow([(cx + 58, 236), (cx + 58, 254)], 'thin')
        stack(cx - 113, 266, 100, 40, WHERE, 'where')
        stack(cx + 3, 266, 100, 40, WHAT, 'what')
        f.text(cx - 58, 326, '1×64×%d×%d' % (n, n), 12, INK, 700, 'middle', mono=True)
        f.text(cx - 58, 342, '4 sides × 16 bins', 11.5, MUTED, 400, 'middle')
        f.text(cx + 58, 326, '1×80×%d×%d' % (n, n), 12, INK, 700, 'middle', mono=True)
        f.text(cx + 58, 342, '80 classes', 11.5, MUTED, 400, 'middle')
        # YOLOv5s: one mixed tensor under this grid
        for k2 in (2, 1, 0):
            f.rect(cx - 80 + k2 * 5, 384 - k2 * 5, 160, 40, BROWN, WHITE, 4, 1.5)
        f.rect(cx - 80, 384, 40, 40, BROWN, WHERE, 0, 0)
        f.rect(cx - 40, 384, 22, 40, BROWN, OBJ, 0, 0)
        f.rect(cx - 18, 384, 98, 40, BROWN, WHAT, 0, 0)
        f.rect(cx - 80, 384, 160, 40, BROWN, 'none', 4, 1.5)
        f.text(cx, 409, 'where + obj + what', 12.5, INK, 700, 'middle')
        f.text(cx, 444, '1×255×%d×%d' % (n, n), 12, INK, 700, 'middle', mono=True)
        f.text(cx, 460, '255 per cell', 11.5, MUTED, 400, 'middle')
    f.line(14, 244, 986, 244, '#e2e8f0', 1.2, '3 4')
    f.line(14, 360, 986, 360, '#e2e8f0', 1.2, '3 4')
    f.text(14, 282, 'YOLOv8n (L05)', 13.5, SLATE, 700)
    f.text(14, 300, '2 tensors per grid', 12, MUTED)
    f.text(14, 398, 'YOLOv5s (this lab)', 13.5, BLUE, 700)
    f.text(14, 416, '1 tensor per grid', 12, MUTED)
    f.text(986, 292, '3 × 2', 13, MUTED, 400, 'end')
    f.text(986, 314, '= 6', 18, INK, 700, 'end')
    f.text(986, 410, '3 × 1', 13, MUTED, 400, 'end')
    f.text(986, 432, '= 3', 18, INK, 700, 'end')
    f.line(14, 476, 986, 476, '#e2e8f0', 1.2, '3 4')
    f.text(14, 498, 'How to read a shape: 1 × C × H × W = 1 photo × C numbers per cell × H rows × W columns of the grid.', 12.5, INK, 700)
    f.text(14, 518, 'Example: in 1×80×80×80 the first 80 is C = the 80 classes (person … toothbrush), one score each; the last two 80s are the grid.', 12, MUTED)
    return f.html()


def figure_anchor():
    f = Fig('l07d', 500, 'What an anchor is and where the nine anchor sizes come from',
            'Left: one cell of the 20 by 20 grid with its three preset box shapes, 116 by 90, 156 by 198 and 373 by 326 pixels, drawn centred on the cell. '
            'The cell tries each shape, so it makes three guesses. Right: the nine anchors grouped by grid. Each grid has tall and wide shapes; a standing '
            'person is tall and the bus is wide. Bottom: the nine sizes were found once by k-means clustering of the box sizes in the COCO training labels, '
            'sorted by size and split three per grid. They are not stored in the rknn file, so every decoder keeps its own copy, and wrong anchors give '
            'wrong box sizes without any error.')
    f.text(14, 22, 'New idea 1: the anchor, a preset box shape that each cell starts from', 15, INK, 700)
    # ---- A: one cell, three preset shapes (half scale)
    f.rect(14, 36, 470, 300, SLATE, '#fbfcfe', 10, 1.5)
    f.text(28, 60, 'A. One cell, three preset shapes', 14, INK, 700)
    gx, gy, gw, gh, c = 28, 74, 288, 224, 16          # 20×20 grid at ½ scale: 32 px cell → 16 px
    for j in range(gw // c + 1):
        f.line(gx + j * c, gy, gx + j * c, gy + gh, '#dde4ec', 0.8)
    for j in range(gh // c + 1):
        f.line(gx, gy + j * c, gx + gw, gy + j * c, '#dde4ec', 0.8)
    cx, cy = gx + 9 * c + c / 2, gy + 7 * c + c / 2
    f.rect(cx - c / 2, cy - c / 2, c, c, BLUE, BLUE, 0, 0.5)
    for (aw, ah), dash, i in (((373, 326), '2 4', 2), ((156, 198), '8 4', 1), ((116, 90), None, 0)):
        w, h = aw / 2, ah / 2
        f.rect(cx - w / 2, cy - h / 2, w, h, ORANGE, 'none', 2, 2.4, dash)
        f.text(cx - w / 2, cy - h / 2 - 5, '%d: %d×%d' % (i, aw, ah), 12, BROWN, 700, halo=True)
    tx = 330
    f.text(tx, 96, 'Blue: one cell of the', 12.5, INK)
    f.text(tx, 113, '20 × 20 grid (32 × 32 px)', 12.5, INK)
    f.text(tx, 144, 'Orange: its 3 anchors,', 12.5, INK)
    f.text(tx, 161, 'preset box shapes in', 12.5, INK)
    f.text(tx, 178, 'pixels, centred on the cell', 12.5, INK)
    f.text(tx, 212, '3 shapes = 3 guesses', 13, INK, 700)
    f.text(tx, 230, 'per cell', 13, INK, 700)
    f.text(tx, 262, 'The model only shifts', 12.5, MUTED)
    f.text(tx, 279, 'and stretches each one', 12.5, MUTED)
    f.text(tx, 296, '(next figure).', 12.5, MUTED)
    f.text(28, 322, 'Drawn at ½ scale. Boxes may reach far outside the cell.', 12, MUTED)
    # ---- B: the nine anchors, grouped by grid
    f.rect(500, 36, 486, 300, SLATE, '#fbfcfe', 10, 1.5)
    f.text(514, 60, 'B. All 9 anchors: 3 per grid, tall and wide', 14, INK, 700)
    groups = (('grid 80 × 80', 'small', ((10, 13), (16, 30), (33, 23)), 2, '×2'),
              ('grid 40 × 40', 'medium', ((30, 61), (62, 45), (59, 119)), 0.8, '×0.8'),
              ('grid 20 × 20', 'large', ((116, 90), (156, 198), (373, 326)), 0.2, '×0.2'))
    for g, (name, size, anchors, k, zoom) in enumerate(groups):
        x0, base = 514 + g * 158, 210
        f.text(x0 + 72, 84, name, 12.5, INK, 700, 'middle')
        f.text(x0 + 72, 100, size + ' objects', 12, MUTED, 400, 'middle')
        widths = [a[0] * k for a in anchors]
        x = x0 + 72 - (sum(widths) + 16) / 2
        for aw, ah in anchors:
            w, h = aw * k, ah * k
            tall = ah > aw * 1.15
            f.rect(x, base - h, w, h, ORANGE, '#f6c453' if tall else WHITE, 2, 2)
            x += w + 8
        f.line(x0 + 4, base + 1, x0 + 140, base + 1, '#c9d3df', 1)
        f.text(x0 + 72, base + 20, ' · '.join('%d×%d' % a for a in anchors), 11.5, BROWN, 700, 'middle')
        f.text(x0 + 72, base + 36, 'zoom ' + zoom, 11, MUTED, 400, 'middle')
    f.rect(514, 262, 14, 14, ORANGE, '#f6c453', 2, 2)
    f.text(534, 274, 'taller than wide', 12, INK)
    f.rect(642, 262, 14, 14, ORANGE, WHITE, 2, 2)
    f.text(662, 274, 'wider than tall', 12, INK)
    f.text(514, 300, 'Real boxes on bus.jpg (step 2): person 82 × 297 is tall,', 12.5, INK)
    f.text(514, 318, 'bus 453 × 321 is wide. Each grid can start from either.', 12.5, INK)
    # ---- bottom: where the numbers come from
    f.text(14, 368, 'Where the 9 numbers come from (once, before training)', 14, INK, 700)
    flow = ((14, 'COCO training labels', 'thousands of real (w, h)'),
            (262, 'k-means 聚类', '→ 9 typical sizes (YOLOv3)'),
            (510, 'sort small → large', '3 per grid: 80, 40, 20'),
            (758, 'copied into your decoder', 'not stored in the .rknn'))
    for i, (x, t, ln) in enumerate(flow):
        f.box(x, 380, 228, 54, t, [ln], BROWN if i < 3 else BLUE, LIGHT[BROWN] if i < 3 else LIGHT[BLUE], center=True, tsize=13, lsize=12)
        if i:
            f.arrow([(x - 20, 407), (x - 2, 407)], 'thin')
    f.text(14, 458, 'Copies: V5_ANCHORS in py/yolo.py · anchors[3][6] in rknn_yolo.hpp · vendor postprocess.cc · toolkit test.py', 12, MUTED)
    f.text(14, 482, '✗ Wrong or missing anchors → every box gets the wrong size, and nothing reports an error.', 13, VERM, 700)
    return f.html()


def figure_cell255():
    f = Fig('l07e', 486, 'Inside one cell of a YOLOv5 output tensor: 255 numbers = 3 anchors × 85',
            'Pick one cell of out[0], shape 1 by 255 by 80 by 80, and read along the channel axis: 255 numbers. Channels 0 to 84 belong to anchor 0, '
            '85 to 169 to anchor 1 and 170 to 254 to anchor 2. The 85 numbers of one anchor are called p0 to p84: p0 to p3 are the box x, y, w, h, '
            'p4 is objectness and p5 to p84 are the 80 class scores, p5 person, p10 bus up to p84 toothbrush. Channel number = a times 85 plus k. '
            'Example: the bus score of anchor 1 at cell x 10, y 5 of out[1] is channel 95.')
    WHERE, OBJ, WHAT = '#fdecc8', '#e9e1f5', '#dcebf7'
    f.text(14, 22, 'New idea 2: one cell holds 255 numbers = 3 anchors × 85', 15, INK, 700)
    # ---- the tensor and one cell
    for k in (4, 3, 2, 1, 0):
        f.rect(24 + k * 9, 62 - k * 7, 140, 110, BROWN, '#fdf8ec' if k else WHITE, 3, 1.4)
    c = 140 / 20
    for j in range(1, 20):
        f.line(24 + j * c, 62, 24 + j * c, 172, '#e6dcc4', 0.5)
        f.line(24, 62 + j * c * 110 / 140, 164, 62 + j * c * 110 / 140, '#e6dcc4', 0.5)
    bx, by = 24 + 9 * c, 62 + 7 * c * 110 / 140
    f.line(bx + c / 2, by + 3, bx + c / 2 + 36, by + 3 - 28, BLUE, 2, '3 3')
    f.rect(bx, by, c, c * 110 / 140, BLUE, BLUE, 0, 0.5)
    f.text(94, 196, 'out[0] · 1×255×80×80', 12.5, INK, 700, 'middle', mono=True)
    f.text(94, 213, 'pick one cell (x, y) and read', 12, MUTED, 400, 'middle')
    f.text(94, 229, 'along the 255 channels (dashed)', 12, MUTED, 400, 'middle')
    f.arrow([(206, 104), (258, 104)], 'data')
    # ---- the 255 of one cell
    X0, W = 270, 716
    f.text(X0, 62, 'The 255 numbers of one cell, in channel order', 13, INK, 700)
    for a in range(3):
        x = X0 + a * W / 3
        f.rect(x, 74, W / 3, 40, PURPLE, '#efe9f8' if a == 0 else '#f8f6fc', 0, 1.5)
        f.text(x + W / 6, 92, 'anchor %d' % a, 13, INK, 700, 'middle')
        f.text(x + W / 6, 108, 'channels %d – %d' % (a * 85, a * 85 + 84), 11.5, MUTED, 400, 'middle')
    # ---- zoom into anchor 0
    f.line(X0, 114, X0, 150, PURPLE, 1.2, '3 3')
    f.line(X0 + W / 3, 114, X0 + W, 150, PURPLE, 1.2, '3 3')
    f.text(X0 - 8, 140, 'zoom', 11.5, MUTED, 400, 'end')
    f.text(X0 - 8, 154, 'anchor 0', 11.5, MUTED, 400, 'end')
    segs = ((X0, 44, WHERE, 'p0', 'x'), (X0 + 44, 44, WHERE, 'p1', 'y'), (X0 + 88, 44, WHERE, 'p2', 'w'), (X0 + 132, 44, WHERE, 'p3', 'h'),
            (X0 + 176, 56, OBJ, 'p4', 'obj'))
    for x, w, fill, t, sub in segs:
        f.rect(x, 150, w, 44, SLATE, fill, 0, 1.2)
        f.text(x + w / 2, 168, t, 12.5, INK, 700, 'middle', mono=True)
        f.text(x + w / 2, 185, sub, 12, INK, 400, 'middle')
    cx0 = X0 + 232
    f.rect(cx0, 150, X0 + W - cx0, 44, SLATE, WHAT, 0, 1.2)
    for x, t, sub in ((cx0 + 34, 'p5', 'person'), (cx0 + 98, 'p6', 'bicycle'), (cx0 + 190, 'p10', 'bus')):
        f.text(x, 168, t, 12.5, INK, 700, 'middle', mono=True)
        f.text(x, 185, sub, 12, INK, 400, 'middle')
    f.text(cx0 + 300, 177, '…', 16, INK, 700, 'middle')
    f.text(X0 + W - 42, 168, 'p84', 12.5, INK, 700, 'middle', mono=True)
    f.text(X0 + W - 42, 185, 'toothbrush', 12, INK, 400, 'middle')
    f.text(X0 + 88, 214, 'box: shift + stretch the anchor (next figure)', 12, MUTED, 400, 'middle')
    f.text(X0 + 204, 232, 'objectness: is there any object?', 12, MUTED, 400, 'middle')
    f.text(cx0 + (X0 + W - cx0) / 2 + 40, 214, '80 class scores: class id = k − 5 (coco80.txt)', 12, MUTED, 400, 'middle')
    f.line(14, 252, 986, 252, '#e2e8f0', 1.5, '3 4')
    # ---- names
    f.text(14, 278, 'The names used in this lab', 13.5, INK, 700)
    names = (('out[s]', 'output tensor s: 0 = 80×80 (stride 8), 1 = 40×40 (16), 2 = 20×20 (32)'),
             ('a', 'anchor number 0, 1, 2 of the cell (block B)'),
             ('x, y', 'cell column and row in the grid'),
             ('p0 … p84', 'the 85 numbers of anchor a; p_k sits in channel a × 85 + k'),
             ('code', 'p = out.reshape(3, 85, h, w)  →  p[a, k, y, x]'))
    for i, (n, t) in enumerate(names):
        y = 302 + i * 24
        f.text(24, y, n, 13, BLUE, 700, mono=True)
        f.text(116, y, t, 12.5, INK, 400, mono=(n == 'code'))
    f.box(600, 266, 386, 140, 'Example: find one number', [
        'the bus score of anchor 1',
        'at cell x = 10, y = 5 in out[1]:',
        'k = 5 + class 5 (bus) = 10',
        'channel = 1 × 85 + 10 = 95',
        '→ out[1][0, 95, 5, 10]'], BLUE, LIGHT[BLUE], tsize=13.5, lsize=12.5, lcolor=INK)
    f.text(14, 438, 'One cell = 3 complete guesses side by side. Each guess has its own box, its own objectness and its own 80 class scores.',
           12.5, INK, 700)
    f.text(14, 462, 'The values are raw numbers or sigmoid outputs, depending on the model file (new idea 4, below).', 12, MUTED)
    return f.html()


def figure_decode():
    f = Fig('l07f', 600, 'Decoding one real cell: the bus on bus.jpg, and why the formulas use 2p minus 0.5 and (2p) squared',
            'The bus was found by out[2], the 20 by 20 grid with stride 32, anchor 1 of 156 by 198 pixels, at cell x 10, y 9. That cell gave p0 0.303, '
            'p1 0.395, p2 0.862, p3 0.651, objectness 0.718 and bus score 0.978. Centre x = (0.303 times 2 minus 0.5 plus 10) times 32 = 323.4, '
            'centre y = 297.3, width = (0.862 times 2) squared times 156 = 463.6, height = 335.5, score 0.702, box 92, 130 to 555, 465. '
            'Bottom left: 2p minus 0.5 lets the centre move from half a cell before the cell to half a cell after it. Bottom right: (2p) squared '
            'scales the anchor by 0 to 4; p = 0.5 keeps the anchor size. Values from the float ONNX model on WSL; the board int8 model gives 0.69.')
    f.text(14, 22, 'New idea 3: decode one cell, with the real numbers of the bus', 15, INK, 700)
    # ---- the photo, the cell, the anchor and the final box
    k, X, Y = 0.4, 24, 44
    f.rect(X, Y, 256, 256, GREY, '#f8fafc', 0, 1.5)
    for j in range(1, 20):
        f.line(X + j * 12.8, Y, X + j * 12.8, Y + 256, '#e3e8ef', 0.6)
        f.line(X, Y + j * 12.8, X + 256, Y + j * 12.8, '#e3e8ef', 0.6)
    f.rect(X + 10 * 12.8, Y + 9 * 12.8, 12.8, 12.8, BLUE, BLUE, 0, 0.5)
    cx, cy, w, h = 323.4, 297.3, 463.6, 335.5
    f.rect(X + (cx - 78) * k, Y + (cy - 99) * k, 156 * k, 198 * k, ORANGE, 'none', 2, 2.4, '6 4')
    f.rect(X + (cx - w / 2) * k, Y + (cy - h / 2) * k, w * k, h * k, BOARD, 'none', 2, 2.6)
    f.text(X + (cx - w / 2) * k + 4, Y + (cy - h / 2) * k - 5, 'bus 0.70', 12, BOARD, 700, halo=True)
    lx = 24
    f.rect(lx, 314, 12, 12, BLUE, BLUE, 0, 0.5)
    f.text(lx + 18, 325, 'cell x = 10, y = 9 of out[2] (20×20)', 12, INK)
    f.line(lx, 342, lx + 14, 342, ORANGE, 2.4, '6 4')
    f.text(lx + 18, 346, 'anchor 1: 156 × 198 (start shape)', 12, INK)
    f.line(lx, 364, lx + 14, 364, BOARD, 2.6)
    f.text(lx + 18, 368, 'decoded box 463.6 × 335.5', 12, INK)
    # ---- the numbers of this cell
    f.text(300, 58, 'What this cell gave (anchor 1)', 13, INK, 700)
    rows = (('p0', '0.303', 'x shift'), ('p1', '0.395', 'y shift'), ('p2', '0.862', 'w stretch'), ('p3', '0.651', 'h stretch'),
            ('p4', '0.718', 'objectness'), ('p10', '0.978', 'bus (class 5)'))
    for i, (n, v, t) in enumerate(rows):
        y = 74 + i * 30
        fill = '#fdecc8' if i < 4 else ('#e9e1f5' if i == 4 else '#dcebf7')
        f.rect(300, y, 228, 26, SLATE, fill, 3, 1)
        f.text(310, y + 18, n, 12.5, INK, 700, mono=True)
        f.text(356, y + 18, v, 12.5, INK, 700, mono=True)
        f.text(414, y + 18, t, 12, INK)
    f.text(300, 276, 'stride = 640 / 20 = 32 px', 12, MUTED)
    # ---- the formulas with numbers
    f.box(548, 44, 438, 192, 'Decode (formulas of py/yolo.py)', [
        'cx = (p0·2 − 0.5 + x) · stride',
        '   = (0.303·2 − 0.5 + 10) · 32 = 323.4',
        'cy = (0.395·2 − 0.5 + 9) · 32  = 297.3',
        'w  = (p2·2)² · anchor_w',
        '   = (0.862·2)² · 156          = 463.6',
        'h  = (0.651·2)² · 198          = 335.5',
        'score = p4 · p10 = 0.718 · 0.978 = 0.702'], SLATE, '#f8fafc', lmono=True, lsize=12.5, lcolor=INK, tsize=13.5)
    f.box(548, 248, 438, 44, '', ['box = cx ± w/2, cy ± h/2 → (92, 130) – (555, 465)'], BOARD, LIGHT[BOARD], lmono=False, lsize=12.5,
          lcolor=INK, center=True)
    f.text(548, 322, 'The bus came from the tall anchor 156 × 198, stretched 3× in width:', 12.5, INK, 700)
    f.text(548, 340, 'an anchor is only a starting shape.', 12.5, INK, 700)
    f.text(548, 362, 'Float ONNX model on WSL; the board int8 model gives 0.69 (step 1).', 12, MUTED)
    f.line(14, 388, 986, 388, '#e2e8f0', 1.5, '3 4')
    # ---- range 1: centre offset
    f.text(14, 412, 'Why 2p − 0.5? The centre may leave its cell by half a cell', 13.5, INK, 700)
    cw, x0, yb = 120, 54, 440
    for i, (t, fill) in enumerate((('left neighbour', WHITE), ('this cell', LIGHT[BLUE]), ('right neighbour', WHITE))):
        f.rect(x0 + i * cw, yb, cw, 50, BLUE if i == 1 else SLATE, fill, 0, 2 if i == 1 else 1)
        f.text(x0 + i * cw + cw / 2, yb + 21, t, 12, INK, 700 if i == 1 else 400, 'middle')
    f.text(x0 + cw * 1.5, yb + 40, 'bus: +0.106 cell', 11.5, BOARD, 700, 'middle')
    f.rect(x0 + cw * 0.5, yb + 52, cw * 2, 12, ORANGE, ORANGE, 6, 0)
    for p in (0, 0.25, 0.5, 0.75, 1):
        off = 2 * p - 0.5
        xx = x0 + cw + off * cw
        f.line(xx, yb + 48, xx, yb + 70, INK, 1.2)
        f.text(xx, yb + 86, 'p = %g' % p, 11.5, INK, 700, 'middle')
        f.text(xx, yb + 101, ('%+g cell' % off).replace('-', '−') if off else '0 (edge)', 11, MUTED, 400, 'middle')
    xb = x0 + cw + (2 * 0.303 - 0.5) * cw
    f.circle(xb, yb + 58, 5, BOARD, BOARD, 1)
    f.text(14, 562, 'Training teaches each object to its own cell and the 2 nearest neighbours,', 12, MUTED)
    f.text(14, 580, 'so a cell must reach half a cell past its edges: −0.5 … +1.5 cells.', 12, MUTED)
    # ---- range 2: size factor
    f.text(506, 412, 'Why (2p)²? The size is 0 … 4 × the anchor', 13.5, INK, 700)
    px, py, pw, ph = 548, 430, 200, 120
    f.line(px, py + ph, px + pw, py + ph, INK, 1.2)
    f.line(px, py, px, py + ph, INK, 1.2)
    for v in (0, 1, 2, 3, 4):
        yy = py + ph - v / 4 * ph
        f.line(px - 4, yy, px + pw, yy, '#e2e8f0' if v else INK, 1)
        f.text(px - 8, yy + 4, '%d×' % v, 11, MUTED, 400, 'end')
    pts = ' '.join('%.1f,%.1f' % (px + t / 50 * pw, py + ph - (2 * t / 50) ** 2 / 4 * ph) for t in range(51))
    f.add(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="2.5"/>')
    for p, col in ((0.5, INK), (0.651, BOARD), (0.862, BOARD), (1.0, INK)):
        xx, yy = px + p * pw, py + ph - (2 * p) ** 2 / 4 * ph
        f.circle(xx, yy, 4.5, col, col, 1)
    for i, (t, col) in enumerate((('p = 0.5 → 1× (keep the anchor)', INK), ('p = 0.651 → 1.70× (bus h)', BOARD),
                                  ('p = 0.862 → 2.97× (bus w)', BOARD), ('p = 1 → 4× (the maximum)', INK))):
        f.text(770, 448 + i * 22, t, 11.5, col, 700)
    for v in (0, 0.5, 1):
        f.text(px + v * pw, py + ph + 15, '%g' % v, 11, MUTED, 400, 'middle')
    f.text(px + pw + 8, py + ph + 4, 'p', 12, MUTED, 700)
    f.text(506, 586, 'YOLOv3 used exp(raw), with no upper limit; the cap at 4× keeps training stable.', 12, MUTED)
    return f.html()


def figure_sigmoid():
    f = Fig('l07g', 540, 'Raw numbers, sigmoid and logit, and the two ways the YOLOv5 model can be exported',
            'A: sigmoid maps any raw number to 0 to 1, with raw 0 giving 0.5; logit is the reverse. The bus objectness 0.718 is raw 0.935, and the '
            'threshold 0.25 is raw minus 1.10. B: the toolkit yolov5s model has the sigmoid inside, so its outputs are 0 to 1 and the decoder uses them '
            'as they are; the vendor demo model outputs raw numbers from minus 19.7 to plus 7.1 and the decoder applies the sigmoid. '
            'C: the decoder compares raw objectness with logit(0.25) first, so on bus.jpg only 54 of 25,200 cells need a sigmoid. '
            'D: with the wrong flag the sigmoid runs twice, every value lands between 0.5 and 0.73, and all 25,200 cells pass.')
    f.text(14, 22, 'New idea 4: raw numbers, sigmoid and logit, and where the sigmoid lives', 15, INK, 700)
    sig = lambda z: 1 / (1 + 2.718281828 ** (-z))
    # ---- A: the curve
    f.rect(14, 36, 476, 262, SLATE, '#fbfcfe', 10, 1.5)
    f.text(28, 60, 'A. sigmoid squeezes any number into 0 … 1', 14, INK, 700)
    px, py, pw, ph = 70, 76, 300, 140
    X = lambda z: px + (z + 6) / 12 * pw
    Y = lambda p: py + ph - p * ph
    for p in (0, 0.25, 0.5, 0.75, 1):
        f.line(px, Y(p), px + pw, Y(p), '#e2e8f0' if p else INK, 1)
        f.text(px - 6, Y(p) + 4, '%g' % p, 11, MUTED, 400, 'end')
    for z in (-6, -3, 0, 3, 6):
        f.text(X(z), py + ph + 15, ('%+d' % z if z else '0').replace('-', '−'), 11, MUTED, 400, 'middle')
    f.text(px + pw + 8, py + ph + 4, 'raw', 12, MUTED, 700)
    pts = ' '.join('%.1f,%.1f' % (X(-6 + t * 0.12), Y(sig(-6 + t * 0.12))) for t in range(101))
    f.add(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="2.5"/>')
    for z, p, col in ((0, 0.5, INK), (0.935, 0.718, BOARD), (-1.099, 0.25, VERM)):
        f.line(X(z), Y(p), X(z), py + ph, col, 1, '3 3')
        f.line(px, Y(p), X(z), Y(p), col, 1, '3 3')
        f.circle(X(z), Y(p), 4.5, col, col, 1)
    f.text(X(0.935) + 8, Y(0.718) + 4, 'bus obj: raw 0.935 → 0.718', 11.5, BOARD, 700, halo=True)
    f.text(X(0) + 8, Y(0.5) + 14, 'raw 0 → 0.5', 11.5, INK, 700, halo=True)
    f.text(X(-1.099) - 6, Y(0.25) - 7, 'conf: raw −1.10 → 0.25', 11.5, VERM, 700, 'end', halo=True)
    for y, n, fm, d in ((256, 'sigmoid S型函数', 'p = 1 / (1 + exp(−raw))', 'raw → 0 … 1'),
                        (278, 'logit 对数几率', 'raw = ln(p / (1 − p))', '0 … 1 → raw (the reverse)')):
        f.text(28, y, n, 12.5, INK, 700)
        f.text(140, y, fm, 12.5, INK, 400, mono=True)
        f.text(318, y, d, 12, MUTED)
    # ---- B: two exports
    f.rect(506, 36, 480, 262, SLATE, '#fbfcfe', 10, 1.5)
    f.text(520, 60, 'B. Same network, two exports: where is the sigmoid?', 14, INK, 700)
    lanes = ((88, 'yolov5s · toolkit export, converted in L06', 'NPU: layers', '+ sigmoid', '0 … 1', 'CPU: use as is',
              'rknn_info: zp −128, scale 1/255 · sigmoid_in_model=True'),
             (192, 'yolov5s-demo · vendor demo model', 'NPU: layers', 'no sigmoid', '−19.7 … +7.1', 'CPU: sigmoid',
              'rknn_info: zp 83, scale 0.0931 · sigmoid_in_model=False'))
    for y, name, hw, hw2, val, cpu, note in lanes:
        f.text(520, y, name, 12.5, INK, 700)
        f.box(520, y + 10, 128, 50, hw, [hw2], GREY, LIGHT[GREY], center=True, tsize=12.5, lsize=12,
              lcolor=INK if 'no' not in hw2 else VERM)
        f.arrow([(650, y + 35), (674, y + 35)], 'data')
        f.box(676, y + 14, 120, 42, val, [], BROWN, LIGHT[BROWN], center=True, tsize=12.5)
        f.arrow([(798, y + 35), (822, y + 35)], 'data')
        f.box(824, y + 10, 148, 50, cpu, [], BLUE, LIGHT[BLUE], center=True, tsize=12.5)
        f.text(520, y + 80, note, 11.5, MUTED, 400, mono=False)
    # ---- C: threshold before sigmoid
    f.rect(14, 314, 476, 214, SLATE, '#fbfcfe', 10, 1.5)
    f.text(28, 338, 'C. Threshold first, sigmoid later (raw outputs)', 14, INK, 700)
    chips = ((28, '25,200 cells', 'raw objectness', BROWN), (186, 'raw ≥ −1.10', '= logit(0.25)', BLUE), (344, '54 cells', 'sigmoid only here', BOARD))
    for i, (x, t, ln, col) in enumerate(chips):
        f.box(x, 352, 132, 52, t, [ln], col, LIGHT[col], center=True, tsize=13, lsize=11.5)
        if i:
            f.arrow([(x - 24, 378), (x - 2, 378)], 'data')
    f.text(28, 432, 'sigmoid only goes up, so  raw ≥ −1.10  ⇔  sigmoid(raw) ≥ 0.25:', 12.5, INK, 700)
    f.text(28, 451, 'the same cells pass, but 25,146 sigmoids are skipped.', 12.5, INK, 700)
    f.text(28, 478, 'The toolkit model already gives 0 … 1, so it compares with 0.25 directly.', 12, MUTED)
    f.text(28, 498, '54 = cells with objectness ≥ 0.25 on bus.jpg, measured with the', 12, MUTED)
    f.text(28, 515, 'toolkit model in float on WSL.', 12, MUTED)
    # ---- D: sigmoid twice
    f.rect(506, 314, 480, 214, VERM, LIGHT[VERM], 10, 1.5)
    f.text(520, 338, 'D. ✗ Wrong flag: the sigmoid runs twice', 14, VERM, 700)
    lx, lw = 540, 400
    f.text(lx, 366, 'after the model\'s sigmoid: spread over 0 … 1', 12, INK)
    f.rect(lx, 374, lw, 12, BLUE, '#cfe3f3', 6, 1)
    f.text(lx, 424, 'after a second sigmoid: squeezed into 0.5 … 0.73', 12, INK)
    a, b = lx + 0.5 * lw, lx + 0.731 * lw
    f.rect(a, 432, b - a, 12, VERM, '#f6c9b3', 6, 1)
    f.line(lx, 386, a, 432, VERM, 1, '3 3')
    f.line(lx + lw, 386, b, 432, VERM, 1, '3 3')
    for v in (0, 0.25, 0.5, 0.75, 1):
        f.line(lx + v * lw, 444, lx + v * lw, 452, INK, 1)
        f.text(lx + v * lw, 466, 'conf 0.25' if v == 0.25 else '%g' % v, 11, VERM if v == 0.25 else MUTED, 700 if v == 0.25 else 400, 'middle')
    f.line(lx + 0.25 * lw, 360, lx + 0.25 * lw, 452, VERM, 1.5, '6 3')
    f.text(520, 492, 'Every value is now ≥ 0.5, so all 25,200 cells pass instead of 54.', 12.5, INK, 700)
    f.text(520, 512, 'Step 4 makes this mistake on purpose and shows the result.', 12, MUTED)
    return f.html()


def figure_pipeline():
    f = Fig('l07h', 520, 'From 25,200 guesses to 5 boxes on bus.jpg',
            'Measured on bus.jpg with the toolkit yolov5s model in float on WSL. 25,200 guesses; 54 have objectness of at least 0.25; 47 have '
            'score = objectness times class score of at least 0.25, 40 person and 7 bus; class-aware NMS with IoU 0.45 keeps 5; unletterbox maps them '
            'to photo pixels. Bottom left: the 7 bus guesses sorted by score; the best is kept and the other 6 overlap it with IoU 0.94 to 0.99 and '
            'are removed. Bottom right: the code adds class id times 4096 to every box, so boxes of different classes land far apart and one NMS '
            'call never lets a person remove a bus.')
    f.text(14, 22, 'Putting it together: 25,200 guesses → 5 boxes (bus.jpg, measured)', 15, INK, 700)
    stages = ((14, '25,200', 'guesses', '3 anchors × 8,400 cells', BROWN),
              (214, '54', 'objectness ≥ 0.25', 'raw test, idea 4', BLUE),
              (414, '47', 'score ≥ 0.25', 'obj × class: 40 person, 7 bus', BLUE),
              (614, '5', 'class-aware NMS', 'IoU > 0.45 → remove', BLUE),
              (814, '5 boxes', 'unletterbox (L01)', 'back to photo pixels', BOARD))
    for i, (x, n, t, ln, col) in enumerate(stages):
        f.rect(x, 40, 172, 96, col, LIGHT[col], 9, 2)
        f.text(x + 86, 72, n, 22, INK, 700, 'middle')
        f.text(x + 86, 96, t, 13, INK, 700, 'middle')
        f.text(x + 86, 116, ln, 11.5, MUTED, 400, 'middle')
        if i:
            f.arrow([(x - 26, 88), (x - 2, 88)], 'data', n=i, at=(x - 14, 64))
    f.text(14, 160, 'Float ONNX model on WSL. The board int8 model gives the same 5 objects (step 1); its scores differ by less than 0.02.', 12, MUTED)
    f.line(14, 176, 986, 176, '#e2e8f0', 1.5, '3 4')
    # ---- NMS on the 7 bus guesses
    f.text(14, 200, 'Inside 3: NMS on the 7 bus guesses (same as L05)', 13.5, INK, 700)
    f.text(14, 220, 'Sort by score. Keep the best. Remove every other bus box with IoU > 0.45 to it.', 12, MUTED)
    bus = ((0.70, None), (0.70, 0.99), (0.49, 0.95), (0.48, 0.94), (0.41, 0.96), (0.41, 0.96), (0.27, 0.95))
    f.text(30, 244, 'score', 11.5, MUTED, 700)
    f.text(330, 244, 'IoU with the best', 11.5, MUTED, 700)
    for i, (s, o) in enumerate(bus):
        y = 254 + i * 30
        keep = o is None
        f.rect(30, y, 240 * s, 22, BOARD if keep else VERM, LIGHT[BOARD] if keep else LIGHT[VERM], 3, 1.5, None if keep else '4 3')
        f.text(36, y + 16, '%.2f' % s, 12, INK, 700, mono=True)
        f.text(330, y + 16, 'best → keep ✓' if keep else '%.2f > 0.45 → remove ✗' % o, 12, BOARD if keep else VERM, 700)
    f.text(14, 482, 'The 7 guesses come from neighbouring cells and anchors that all see the same bus.', 12, MUTED)
    f.text(14, 500, 'The 40 person guesses go through the same loop and leave 4 persons.', 12, MUTED)
    # ---- the + class × 4096 trick
    f.rect(540, 192, 446, 316, SLATE, '#fbfcfe', 10, 1.5)
    f.text(554, 216, 'How "class-aware" is done in one call', 13.5, INK, 700)
    f.text(554, 240, 'nms(boxes + class_id × 4096, scores, 0.45)', 12.5, BLUE, 700, mono=True)
    f.text(554, 262, 'Each class is moved to its own far-away region of x and y,', 12, INK)
    f.text(554, 279, 'so boxes of different classes never overlap (IoU 0).', 12, INK)
    ax, ay, aw = 566, 360, 400
    f.line(ax, ay, ax + aw, ay, INK, 1.2)
    regions = ((0, 'person', 'class 0: 0 … 640', BLUE), (5, 'bus', 'class 5: 20,480 … 21,120', BOARD))
    for k, (cid, name, rng, col) in enumerate(regions):
        x = ax + (0 if cid == 0 else 300)
        f.rect(x, ay - 48, 80, 40, col, LIGHT[col], 3, 2)
        f.text(x + 40, ay - 23, name, 12.5, INK, 700, 'middle')
        f.text(x + 40, ay + 20, rng, 11.5, MUTED, 400, 'middle')
    f.text(ax + 190, ay - 22, '… 4096 per class …', 12, MUTED, 400, 'middle')
    f.text(554, 414, '4096 is much larger than the 640 px input, so regions never touch.', 12, INK)
    f.text(554, 434, 'Only the copy passed to nms() is shifted; the kept boxes', 12, INK)
    f.text(554, 451, 'are read from the original array.', 12, INK)
    f.text(554, 480, 'Result: a person never removes a bus, even when they overlap.', 12.5, BOARD, 700)
    return f.html()


def figure_bridge():
    f = Fig('l07b', 446, 'From YOLOv8n in L05 to YOLOv5s in this lab: what is new and what stays the same',
            'A comparison table. Output tensors: YOLOv8n has 6 (a box and a class tensor per grid), YOLOv5s has 3 (one 255-channel tensor per grid). '
            'Boxes per cell: YOLOv8n makes 1 guess per cell, 8,400 in total; YOLOv5s makes 3, one per anchor, 25,200 in total. '
            'How a box is made: YOLOv8n predicts 4 distances from 16 bins each; YOLOv5s stretches and shifts a preset box called an anchor. '
            'Score: YOLOv8n uses the class score only; YOLOv5s multiplies objectness by the class score. '
            'The same in both: three grids of 80, 40 and 20 cells with stride 8, 16 and 32, then the score threshold, class-aware NMS and unletterbox.')
    f.text(14, 22, 'Same job, older design: YOLOv5s next to the YOLOv8n you know', 15, INK, 700)
    L, C8, C5, W = 14, 184, 594, 392
    f.box(C8, 38, W, 40, 'YOLOv8n · you met it in L05', [], SLATE, LIGHT[SLATE], center=True, tsize=13.5)
    f.box(C5, 38, W, 40, 'YOLOv5s · this lab', [], BLUE, LIGHT[BLUE], center=True, tsize=13.5)
    rows = (('Output tensors', ('6 tensors = 3 grids × 2', ['where: box 1×64×H×W · what: class 1×80×H×W']),
             ('3 tensors = 3 grids × 1', ['1×255×H×W: where + objectness + what mixed']), False),
            ('Boxes per cell', ('1 guess per cell', ['80² + 40² + 20² = 8,400 candidates']),
             ('3 guesses per cell, one per anchor', ['3 × 8,400 = 25,200 candidates']), True),
            ('How a box is made', ('4 distances from the cell centre', ['each = 16 bins → weighted average (DFL)']),
             ('stretch and shift a preset box: the anchor', ['4 numbers: x, y, w, h']), True),
            ('Score', ('class score only', ['sigmoid(class) of the best class']),
             ('objectness × class score', ['objectness = "is there any object here?"']), True))
    for i, (name, v8, v5, new) in enumerate(rows):
        y = 90 + i * 66
        f.text(L + 4, y + 33, name, 13.5, INK, 700)
        f.box(C8, y, W, 56, v8[0], v8[1], SLATE, WHITE, tsize=13, lsize=12)
        f.box(C5, y, W, 56, v5[0], v5[1], ORANGE if new else BLUE, LIGHT[ORANGE] if new else WHITE,
              tsize=13, lsize=12, sw=2.5 if new else 2)
        if new:
            f.rect(C5 + W - 48, y + 8, 40, 20, ORANGE, ORANGE, 10, 0)
            f.text(C5 + W - 28, y + 22, 'new', 12, BLACK, 700, 'middle')
    y = 90 + 4 * 66 + 6
    f.rect(L, y, 972, 58, BOARD, LIGHT[BOARD], 9, 2, '6 4')
    f.text(L + 16, y + 23, 'The same in both: nothing new here', 13.5, BOARD, 700)
    f.text(L + 16, y + 44, '3 grids 80 / 40 / 20 cells · stride 8 / 16 / 32  →  score ≥ conf  →  class-aware NMS (L05)  →  '
           'unletterbox (L01)', 12.5, INK)
    f.text(986, 438, 'orange "new" = explained in the next figures', 12, MUTED, 400, 'end')
    return f.html()


FIGURE_GRIDS = figure_grids()
FIGURE_ANCHOR = figure_anchor()
FIGURE_CELL255 = figure_cell255()
FIGURE_DECODE = figure_decode()
FIGURE_SIGMOID = figure_sigmoid()
FIGURE_PIPELINE = figure_pipeline()
FIGURE_BRIDGE = figure_bridge()


LAB = dict(
    num=7, file='L07_yolov5.html', title='YOLOv5 on a photo: anchors, sigmoid, thresholds and NMS',
    zh='YOLOv5：锚框解码、sigmoid、阈值与非极大值抑制',
    goal=P('Turn three raw output tensors into boxes you can trust. Decode YOLOv5\'s anchor-based heads by hand, apply the confidence threshold and '
           'class-aware <b>NMS</b> 非极大值抑制, and see why the same network exported two ways needs two decoders.'),
    outline=['From YOLOv8 to YOLOv5: three grids, one tensor per grid, and the new idea of anchors',
             'Output layout: 255 = 3 anchors × 85; 85 = 4 box + 1 objectness + 80 classes',
             'Decoding one cell: grid offset, stride, anchor size',
             'Sigmoid and logit: why the decoder tests the raw value first',
             'Score = objectness × class probability, then NMS per class with IoU 交并比',
             'Two exports, two decoders: break the sigmoid setting on purpose'],
    background=(
        P('<b>Why YOLOv5 after YOLOv8?</b> Rockchip\'s own detection demo (<code>rknn_yolov5_demo</code> in rknpu2) is YOLOv5, and many RKNN projects you will meet '
          'still use it. Its <b>anchor</b> 锚框 idea is exactly what YOLOv8 removed, so seeing both makes each one clearer. '
          'Read this lab as "the same pipeline as L05, with a different <b>head</b> 检测头".'),
        '<span id="fig-grids"></span>',
        READ('Top: the photo is cut into a <b>grid</b> 网格 of cells three times, fine to coarse. Middle: YOLOv8n returns two <b>tensors</b> 张量 per grid, '
             '"where" (the box) and "what" (the class). Bottom: YOLOv5s puts both, plus objectness, into one tensor per grid. '
             'In every tensor, the last two numbers of the shape are the grid size. '
             'Where does 64 come from? 4 sides × 16 <b>bins</b> 分档: see <a href="L05_rknn_c_api.html#out-tensor">L05, the output tensor figure</a>; '
             'how 16 bins become one distance: <a href="L05_rknn_c_api.html#dfl">L05, the DFL figure</a>.'),
        FIGURE_GRIDS,
        READ('Each row compares one thing. Left: YOLOv8n from L05. Right: YOLOv5s; an orange box with "new" is a new idea. Bottom: what you already know.'),
        FIGURE_BRIDGE,
        P('The lab uses three models. The two YOLOv5s files do the same job but were exported differently, and that difference matters later (step 4).'),
        TABLE(['name in <code>py/yolo.py</code>', 'file in <code>app/models/</code>', 'where it comes from', 'output values'],
              [['<code>yolov5s</code>', '<code>yolov5s_relu_rk3566_i8.rknn</code>', 'Rockchip\'s YOLOv5s ONNX, converted by you in L06', '0 … 1 (sigmoid inside)'],
               ['<code>yolov5s-demo</code>', '<code>yolov5s_demo150_rk3566.rknn</code>', 'copied from Rockchip\'s rknpu2 1.5.0 demo', '−19.7 … +7.1 (raw, no sigmoid)'],
               ['<code>yolov8n</code>', '<code>yolov8n_cut_rk3566_i8.rknn</code>', 'exported with ultralytics, head cut (L08)', 'as in L05']]),
        READ('New idea 1: the anchor. A: one cell of the coarse grid and its three preset shapes. B: all nine shapes, three per grid; each grid has tall and wide ones. '
             'Bottom: the nine sizes were chosen once from the training labels and live in the decoder code, not in the model file.'),
        FIGURE_ANCHOR,
        P('YOLOv5 took these nine sizes from the YOLOv3 paper, which found them by k-means <b>clustering</b> 聚类 of the box sizes in COCO. '
          'Retraining on very different objects can produce other anchors; then every decoder copy must be updated too.'),
        READ('New idea 2: the 255 channels. Top: one cell of <code>out[0]</code> and its 255 numbers in three blocks, one per anchor. '
             'Middle: the 85 numbers of one anchor, named <code>p0</code> … <code>p84</code>. Bottom: the names used in the rest of this lab, and one worked lookup.'),
        FIGURE_CELL255,
        '<span id="fig-decode"></span>',
        READ('New idea 3: decoding, with the real numbers of the cell that found the bus. Top: the cell on the photo, its six numbers, and the '
             'formulas with those numbers filled in. Bottom: what the two odd-looking parts of the formulas do. All p values are between 0 and 1 here.'),
        FIGURE_DECODE,
        '<span id="fig-sigmoid"></span>',
        READ('New idea 4: the p values above are between 0 and 1 only because of a <b>sigmoid</b> S型函数. A: what sigmoid and its reverse, '
             '<b>logit</b> 对数几率（未归一化分数）, do. B: the two YOLOv5 files differ only in where the sigmoid runs. C: why the decoder tests raw numbers first. '
             'D: what goes wrong when the decoder and the file disagree.'),
        FIGURE_SIGMOID,
        '<span id="fig-pipeline"></span>',
        READ('Putting it together, with the counts measured on bus.jpg. Top: numbers 1 to 4 shrink the guesses to the final boxes. '
             'Bottom left: what NMS does to the 7 bus guesses. Bottom right: the one-line trick that makes NMS class-aware.'),
        FIGURE_PIPELINE,
        BOX('tip', 'Why the decoder must know where the sigmoid runs',
            P('Panel D of the <a href="#fig-sigmoid">sigmoid figure</a> is a prediction: a double sigmoid lets all 25,200 guesses through instead of 54. '
              'In step 4 you make this mistake on purpose and see what it costs on the board. Two ways to stay safe:')
            + UL(['<code>ZOO</code> in <code>py/yolo.py</code> pairs each model file with its <code>sigmoid_in_model</code> flag; the C++ <code>model_zoo()</code> does the same.',
                  'Check a new model with <code>rknn_info</code> (L05): zero point −128 and scale 1/255 on all outputs means 0 … 1.'])),
        KEYWORDS(['<b>grid</b> 网格: the photo cut into equal cells; YOLOv5 uses three, 80×80, 40×40 and 20×20.',
                  '<b>anchor</b>: a preset box size; YOLOv5 predicts how much to stretch it (w, h) and where its centre is inside the cell.',
                  '<b>stride</b>: how many input pixels one grid cell covers (640 / 80 = 8).',
                  '<b>sigmoid</b> S型函数: squeezes any number into 0 … 1; sigmoid(0) = 0.5.',
                  '<b>logit</b> 对数几率: the reverse of sigmoid; logit(0.25) = −1.10, so "score ≥ 0.25" equals "raw ≥ −1.10".',
                  '<b>objectness</b>: the probability that the anchor contains any object; the class score says which one.',
                  '<b>IoU</b> (intersection over union): overlap area ÷ union area of two boxes, 0 … 1.',
                  '<b>NMS</b> (non-maximum suppression): keep the best box, remove others of the same class that overlap it too much.'])),
    steps=(
        STEP(1, 'Run the three course models on the bus photo',
             P('These are the three models from the table in the Background: two YOLOv5s exports and the YOLOv8n you know.'),
             CMD('board', '''cd ~/claude-lab/app
for m in yolov5s yolov5s-demo yolov8n; do python3 py/detect.py assets/bus.jpg --model $m --out results/l07/$m | grep -E '^(objects|npu_ms)'; done'''),
             OUT('\n'.join(ref('L07_detect_bus.txt', k, grep=r'^(objects|npu_ms)') for k in
                          ('--model yolov5s --out', '--model yolov5s-demo --out', '--model yolov8n --out results/l07/yolov8n'))),
             P('All three agree: one bus and four people (the fourth is cut by the image border, low score). The single-photo <code>npu_ms</code> includes first-run warm-up; '
               'steady-state numbers come in L05/L09.'),
             IMG('samples/images/l07_bus_yolov8n.jpg', 'results/l07/yolov8n/first.jpg (board output)', 420)),
        STEP(2, 'Read the boxes',
             CMD('board', 'cat results/l07/yolov8n/boxes.csv'),
             REF('L07_detect_bus.txt', 'boxes.csv'),
             P('Coordinates are in the original photo\'s pixels (letterbox already undone). Check one: the bus spans x 99…552 of a 640-wide photo.')),
        STEP(3, 'Confidence threshold and class filter',
             CMD('board', '''for c in 0.25 0.5 0.75; do python3 py/detect.py assets/bus.jpg --model yolov5s --conf $c --out results/l07/conf$c | grep '^objects'; done
python3 py/detect.py assets/bus.jpg --model yolov8n --classes person --out results/l07/person | grep '^objects' '''),
             OUT('\n'.join(ref('L07_detect_bus.txt', '--conf %s' % c, grep='^objects') for c in ('0.25', '0.5', '0.75')) + '\n' +
                 ref('L07_detect_bus.txt', '--classes person', grep='^objects')),
             P('At 0.75 the bus disappears, because <code>yolov5s</code> scores it 0.69 on the board (obj × class, as in the <a href="#fig-decode">decoding figure</a>): a threshold trades missed objects for fewer false ones. <code>--classes</code> filters after decoding; it does not make the model faster.')),
        STEP(4, 'Break the decoder on purpose',
             P('In <code>py/yolo.py</code>, set <code>sigmoid_in_model=False</code> for <code>"yolov5s"</code> (the toolkit export, which already contains sigmoid) and run step 1 again. '
               'The decoder now applies sigmoid twice, as in panel D of the <a href="#fig-sigmoid">sigmoid figure</a>: every value lands in 0.5…0.73, all 25,200 cells pass the objectness test '
               '(54 in the normal <a href="#fig-pipeline">pipeline figure</a>), and NMS has to sort them out in Python.'),
             OUT('''objects: person 0.52, person 0.52, person 0.52, person 0.51, person 0.51, person 0.51, bus 0.49, bus 0.49, person 0.46, bus 0.42,
         person 0.41, person 0.40, person 0.39, tie 0.39, person 0.39, tie 0.39, person 0.38, ... traffic light ...
post_ms      n=1    median=61721.80 ms''', 'Captured on this board with the wrong setting'),
             P('Dozens of boxes with flat 0.4–0.5 scores and a 62-second post-processing step: that pattern means "decoder and export do not match". '
               'Restore the line afterwards. This is the most common bug when swapping YOLO models.'))),
    tips=['A model and its decoder are a pair: check output count, shapes, and the quantization range (L05) before reusing a decoder.',
          'Class-aware NMS: boxes of different classes never suppress each other. <code>py/yolo.py</code> shifts each class to its own region (<code>+ class × 4096</code>) and runs one NMS; '
          'see the bottom right of the <a href="#fig-pipeline">pipeline figure</a>.',
          'IoU 0.45 is the YOLOv5 default. Lower → fewer overlapping boxes (crowds merge); higher → duplicates survive. '
          'In the <a href="#fig-pipeline">pipeline figure</a> the duplicate bus guesses overlap the best one at 0.94–0.99, so any sensible value removes them.',
          '<code>cv2.dnn.NMSBoxes</code> exists in OpenCV 4.2 too; the course writes NMS in NumPy (and C++) so you can read every line.',
          'The demo model\'s decoder needs sigmoid on all 85 values of every candidate — still cheap after the raw-value threshold.'],
    questions=[
        ('How many candidate boxes does YOLOv5 at 640×640 produce before thresholding?',
         P('3 anchors × (80² + 40² + 20²) = 3 × 8400 = 25,200.')),
        ('A cell at grid (x=10, y=5) on the 40×40 map has p0 = p1 = 0.5. Where is the box centre?',
         P('Stride 16: cx = (0.5·2 − 0.5 + 10)·16 = 168, cy = (0.5·2 − 0.5 + 5)·16 = 88.')),
        ('Why compare the raw objectness with logit(conf) instead of sigmoid(raw) with conf?',
         P('Sigmoid is monotonic, so both tests select the same cells; the logit is computed once, sigmoid would be computed 25,200 times.')),
        ('Two "person" boxes overlap with IoU 0.6, scores 0.9 and 0.8. What does NMS (IoU 0.45) keep? And if the second were a "bicycle"?',
         P('Only the 0.9 person. With different classes both are kept (class-aware NMS).'))],
    interview=[
        ('Explain the YOLOv5 head and decoding in two minutes.',
         P('Three feature maps at strides 8/16/32, each predicting 3 anchors per cell with 4 box terms, objectness and class scores. Box centre = (2σ − 0.5 + grid)·stride, '
           'size = (2σ)²·anchor. Score = obj × class. Threshold, NMS per class, map back through the letterbox.')),
        ('A new model gives boxes that are all slightly too big and shifted. What do you suspect?',
         P('Wrong anchors or strides, a missing/duplicated sigmoid, or letterbox mapping errors (padding not subtracted, scale applied to the wrong axis).'))],
    files=['<code>app/py/yolo.py</code> (<code>ZOO</code>, <code>decode_v5</code>, <code>nms</code>, <code>Detector</code>) · <code>app/py/detect.py</code> · <code>app/assets/coco80.txt</code>'],
    done=['You can decode one YOLOv5 cell by hand',
          'You can explain why the bus disappears at conf 0.75',
          'You broke and fixed the sigmoid setting and saw the effect'],
)
