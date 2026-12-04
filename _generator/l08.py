from lib import *


def figure_files():
    f = Fig('l08a', 392, 'From the trained YOLOv8n to the file the NPU runs',
            'Four files in a chain, all made on the PC under WSL. yolov8n.pt (PyTorch weights, 6.2 MB, from Ultralytics) is exported to yolov8n.onnx '
            '(the whole model, one output of 1 by 84 by 8400, 12.3 MB), cut to yolov8n_cut.onnx (first part only, six outputs, 12.1 MB) and '
            'converted to yolov8n_cut_rk3566_i8.rknn (INT8, 3.4 MB), which is deployed to the board. Converting the uncut ONNX file as it is '
            'gives a file that does not run on the board (step 3).')
    f.text(14, 22, 'Warm-up: the chain of files, from the trained model to the board', 15, INK, 700)
    f.rect(6, 34, 988, 190, WSL, LIGHT[WSL], 11, 1.5)
    f.text(18, 54, 'on your PC · WSL', 13, WSL, 700)
    W, G, X0, Y, H = 190, 56, 16, 66, 76
    files = (('yolov8n.pt', 'PyTorch weights · 6.2 MB', 'trained by Ultralytics'),
             ('yolov8n.onnx', 'the whole model · 12.3 MB', 'ONE output 1×84×8400'),
             ('yolov8n_cut.onnx', 'first part only · 12.1 MB', 'SIX outputs (L05)'),
             ('yolov8n_cut_rk3566_i8.rknn', 'INT8 for the NPU · 3.4 MB', 'the file the board loads'))
    for i, (name, l1, l2) in enumerate(files):
        x = X0 + i * (W + G)
        f.box(x, Y, W, H, name, [l1, l2], BROWN, LIGHT[BROWN], mono=True, tsize=11.5, lsize=12)
        if i:
            f.arrow([(x - G + 5, Y + H / 2), (x - 5, Y + H / 2)], 'call', n=i)
    x2 = X0 + (W + G)
    f.arrow([(x2 + W / 2, Y + H + 2), (x2 + W / 2, 170)], 'bad')
    f.box(x2 - 12, 172, 232, 44, 'convert it as it is?', ['does not run on the board (step 3)'], VERM, LIGHT[VERM], dash='5 4', tsize=12.5, lsize=12)
    x4 = X0 + 3 * (W + G)
    f.arrow([(x4 + W / 2, Y + H + 2), (x4 + W / 2, 268)], 'call', n=4)
    f.box(x4, 270, W, 70, 'on the board', ['py/detect.py loads it', 'and runs it on the NPU'], BOARD, LIGHT[BOARD], tsize=13, lsize=12)
    f.text(14, 258, 'What each number does', 13, INK, 700)
    rows = (('yolo export', 'step 1 · writes the trained model as an ONNX file, the open format of L06 (export 导出)'),
            ('cut_onnx.py', 'step 2 · keeps the layers up to the six head convolutions, drops the rest (cut 裁剪)'),
            ('convert.py', 'step 2 · quantizes to INT8 with rknn-toolkit2, as in L06; 12.1 MB becomes 3.4 MB'),
            ('deploy.sh', 'L06 · copies the .rknn file to the board, where py/detect.py loads it (step 4)'))
    for i, (tool, what) in enumerate(rows):
        y = 284 + i * 30
        f.badge(26, y - 4, i + 1)
        f.text(46, y, tool, 12.5, INK, 700, mono=True)
        f.text(46 + 13 * 12.5 * 0.55 + 4, y, what, 12.5, MUTED)
    return f.html()


def figure_parts():
    f = Fig('l08b', 552, 'The three parts of YOLOv8n: backbone, neck and head, with the real shapes of the ONNX file',
            'Three rows, one per grid: 80 by 80, 40 by 40 and 20 by 20 cells. The photo (1 by 3 by 640 by 640) enters the backbone, layers 0 to 9, which halves the '
            'grid at every step: layer 4 gives 1 by 64 by 80 by 80, layer 6 gives 1 by 128 by 40 by 40, layer 9 gives 1 by 256 by 20 by 20. The neck, layers 10 to 21, '
            'mixes the rows: it enlarges the deep maps by 2 and merges them with the finer ones, then shrinks with a stride 2 convolution and merges again. Its outputs '
            'are layer 15, 18 and 21 with the same three shapes. The head, layer 22, has per row a box convolution cv2 and a class convolution cv3, '
            'which give the six tensors 1 by 64 by H by W and 1 by 80 by H by W.')
    f.text(14, 22, 'Warm-up: backbone, neck and head, one row per grid', 15, INK, 700)
    top, RH = 88, 128
    cy = [top + i * RH + 58 for i in range(3)]
    f.panel(146, 36, 220, 440, 'backbone 骨干网络', 'layers 0–9 · reads the photo', GREY)
    f.panel(392, 36, 280, 440, 'neck 颈部网络', 'layers 10–21 · mixes deep and fine', GREY)
    f.panel(700, 36, 290, 440, 'head 检测头', 'layer 22 · writes boxes and classes', GREY)
    for k in (1, 2):
        f.line(14, top + k * RH, 986, top + k * RH, '#cbd5e1', 1.2, '3 4')
    f.box(14, 44, 112, 46, 'photo', ['1×3×640×640'], BROWN, LIGHT[BROWN], center=True, tsize=13, lsize=11.5, lmono=True)
    f.arrow([(70, 92), (70, cy[0]), (158, cy[0])], 'data')
    f.text(156, 106, 'layers 0–3: 640 → 320 → 160 → 80', 11.5, MUTED)
    rows = ((80, 8, 'small objects', 'layer 4', '1×64×80×80', 'layer 15'),
            (40, 16, 'medium objects', 'layer 6', '1×128×40×40', 'layer 18'),
            (20, 32, 'large objects', 'layer 9', '1×256×20×20', 'layer 21'))
    for i, (n, st, use, bl, shape, nl) in enumerate(rows):
        y = cy[i]
        f.text(14, y + 34, 'grid %d × %d' % (n, n), 13, INK, 700)
        f.text(14, y + 51, 'stride %d px' % st, 12, MUTED)
        f.text(14, y + 67, use, 12, MUTED)
        f.box(160, y - 28, 192, 56, bl, [shape], GREY, LIGHT[GREY], center=True, tsize=13, lsize=12, lmono=True)
        f.box(432, y - 28, 200, 56, nl, [shape], GREY, LIGHT[GREY], center=True, tsize=13, lsize=12, lmono=True)
        f.arrow([(354, y), (430, y)], 'data', label='merge', lpos=(392, y - 12))
        f.box(740, y - 48, 230, 44, 'cv2.%d · box' % i, ['1×64×%d×%d' % (n, n)], GREY, LIGHT[GREY], tsize=12.5, lsize=12, lmono=True)
        f.box(740, y + 4, 230, 44, 'cv3.%d · class' % i, ['1×80×%d×%d' % (n, n)], GREY, LIGHT[GREY], tsize=12.5, lsize=12, lmono=True)
        f.arrow([(634, y), (716, y), (716, y - 26), (738, y - 26)], 'data')
        f.arrow([(634, y), (716, y), (716, y + 26), (738, y + 26)], 'data')
        if i < 2:
            mid = y + RH / 2 + 4
            f.arrow([(256, y + 30), (256, cy[i + 1] - 30)], 'data', label='grid ÷ 2', lpos=(268, mid), lanchor='start')
            f.arrow([(412, cy[i + 1] - 30), (412, y + 30)], 'data', label='upsample ×2', lpos=(424, mid), lanchor='start')
            f.arrow([(652, y + 30), (652, cy[i + 1] - 30)], 'data', label='stride-2 conv', lpos=(640, mid), lanchor='end')
    f.text(14, 500, 'The head reads layers 15, 18 and 21: the three grids of L07 (the code names the rows P3, P4 and P5).', 13, INK, 700)
    f.text(14, 520, 'Simplified: the neck has 12 layers; each card is only the last layer of its row. Layer 12 is also reused, but is not drawn.', 12, MUTED)
    f.text(14, 538, 'A shape reads 1 × C × H × W: one photo, C numbers per cell, an H × W grid. 1×64×80×80 = 64 numbers on each of 80 × 80 cells.', 12, MUTED)
    return f.html()


def figure_stacks():
    f = Fig('l08c', 404, 'Inside layer 22: the six small convolution stacks that stay on the NPU',
            'For each of the three rows the head has two stacks of three convolutions. The box stack cv2 and the class stack cv3 both start with a 3 by 3 convolution '
            'that reads the neck output (64, 128 or 256 channels), then a second 3 by 3 convolution and a final 1 by 1 convolution. The box stack always has 64 channels, '
            'the class stack 80. The final 1 by 1 convolution has no activation, so the six outputs are raw numbers. The model we run ends here.')
    f.text(14, 22, 'Inside layer 22: per row, a box stack (cv2) and a class stack (cv3), three convolutions each', 15, INK, 700)
    rows = ((15, 64, 80), (18, 128, 40), (21, 256, 20))
    for i, (layer, c, n) in enumerate(rows):
        T = 52 + i * 100
        f.box(14, T + 18, 160, 48, 'layer %d' % layer, ['1×%d×%d×%d' % (c, n, n)], GREY, LIGHT[GREY], center=True, tsize=13, lsize=12, lmono=True)
        f.arrow([(176, T + 42), (200, T + 42), (200, T + 19), (226, T + 19)], 'data')
        f.arrow([(176, T + 42), (200, T + 42), (200, T + 65), (226, T + 65)], 'data')
        for (name, cout, y) in (('cv2.%d · box' % i, 64, T), ('cv3.%d · class' % i, 80, T + 46)):
            cin = (c, cout, cout)
            for k, kk in enumerate(('3×3', '3×3', '1×1')):
                x = 230 + k * 104
                f.box(x, y, 84, 38, kk + ' conv', ['%d → %d' % (cin[k], cout)], GREY, LIGHT[GREY], center=True, tsize=12.5, lsize=11.5)
                if k:
                    f.arrow([(x - 18, y + 19), (x - 2, y + 19)], 'thin')
            f.arrow([(516, y + 19), (556, y + 19)], 'data')
            f.box(560, y, 176, 38, name, ['1×%d×%d×%d' % (cout, n, n)], BROWN, LIGHT[BROWN], center=True, tsize=12.5, lsize=11.5, lmono=True)
    f.line(752, 40, 752, 350, VERM, 3, '9 6')
    f.text(770, 96, 'After the last 1×1 conv there is', 12.5, INK, 700)
    f.text(770, 114, 'no activation, so the six outputs', 12.5, INK, 700)
    f.text(770, 132, 'are raw numbers:', 12.5, INK, 700)
    f.text(770, 158, '• box: 16 bin scores per side (L05)', 12.5, MUTED)
    f.text(770, 176, '• class: 80 logits per cell (L07)', 12.5, MUTED)
    f.text(770, 320, '✂ we cut right here:', 12.5, VERM, 700)
    f.text(770, 338, 'the six outputs are the end', 12.5, VERM, 700)
    f.text(14, 376, 'cv2 and cv3 are only names from the Ultralytics code; the digit after the dot is the row (cv2.0 belongs to the 80 × 80 grid).', 12, MUTED)
    f.text(14, 394, 'The first conv of a stack reads the neck output (64, 128 or 256 channels); after that every conv keeps 64 (box) or 80 (class) channels.', 12, MUTED)
    return f.html()


def figure_tail():
    f = Fig('l08d', 492, 'The tail the stock model adds after the six outputs, and that we cut away',
            'The six outputs stay on the NPU: three box tensors cv2 and three class tensors cv3. The stock model continues with five steps, all for 8400 cells at once. '
            'Join: the three grids are concatenated, 6400 plus 1600 plus 400 cells, giving 1 by 64 by 8400 and 1 by 80 by 8400. DFL: softmax over the 16 bins and a weighted sum '
            'give four distances, 1 by 4 by 8400. dist2bbox: cell centre plus or minus the distances, times the stride, gives centre x, centre y, width and height in pixels. '
            'Sigmoid turns the 80 class logits into scores between 0 and 1. Concat joins 4 box numbers and 80 scores into one 1 by 84 by 8400 tensor. '
            'The course decoder decode_v8 does the DFL, box and sigmoid steps on the CPU instead, but only for the cells that pass an early threshold test, which the stock tail does not have.')
    f.text(14, 22, 'What the full model does next: five small steps, for all 8400 cells at once', 15, INK, 700)
    def step(x, y, w, title, lines, shape, note, cpu):
        f.box(x, y, w, 96, title, lines, GREY, '#f3f4f6', dash='5 4', tcolor=MUTED, tsize=13, lsize=12, lcolor=MUTED)
        f.text(x + 4, y + 114, shape, 12, INK, 700, mono=True)
        f.text(x + 4, y + 132, note, 11.5, BLUE if cpu else MUTED, 700 if cpu else 400)

    f.box(14, 70, 176, 96, 'cv2 · box ×3', ['1×64×80×80', '1×64×40×40', '1×64×20×20'], BROWN, LIGHT[BROWN], lmono=True, tsize=13, lsize=12, lcolor=INK)
    f.box(14, 250, 176, 96, 'cv3 · class ×3', ['1×80×80×80', '1×80×40×40', '1×80×20×20'], BROWN, LIGHT[BROWN], lmono=True, tsize=13, lsize=12, lcolor=INK)
    f.line(207, 40, 207, 396, VERM, 3, '9 6')
    f.text(215, 38, '✂ cut', 12.5, VERM, 700)
    f.text(14, 366, 'kept on the NPU', 12, MUTED, 700)
    f.arrow([(192, 118), (222, 118)], 'thin')
    f.arrow([(192, 298), (222, 298)], 'thin')
    step(224, 70, 170, 'join the grids', ['concat 拼接 the 3 grids:', '6400 + 1600 + 400', '= 8400 cells'], '1×64×8400', 'not needed', False)
    step(224, 250, 170, 'join the grids', ['concat 拼接 the 3 grids:', '6400 + 1600 + 400', '= 8400 cells'], '1×80×8400', 'not needed', False)
    step(424, 70, 170, 'DFL', ['softmax over the 16 bins,', 'then Σ bin × weight', '(L05)'], '1×4×8400', 'decode_v8(): kept cells only', True)
    step(624, 70, 170, 'dist2bbox', ['cell centre ∓ distances,', 'then × stride', '(8, 16 or 32)'], '1×4×8400', 'decode_v8(): kept cells only', True)
    step(424, 250, 170, 'sigmoid', ['logit → score 0 … 1', 'for every class', '(L07)'], '1×80×8400', 'decode_v8(): best number only', True)
    step(824, 160, 162, 'concat', ['4 box numbers +', '80 scores', '= 84 per cell'], '1×84×8400', 'not needed', False)
    f.arrow([(396, 118), (422, 118)], 'thin')
    f.arrow([(596, 118), (622, 118)], 'thin')
    f.arrow([(796, 118), (905, 118), (905, 158)], 'thin')
    f.arrow([(396, 298), (422, 298)], 'thin')
    f.arrow([(596, 298), (905, 298), (905, 258)], 'thin')
    f.text(14, 420, 'The "anchor points" of dist2bbox are not anchor boxes: they are the 8400 cell centres (x + 0.5, y + 0.5), stored as a constant. Strides: 8 for 6400 cells, 16 for 1600, 32 for 400.', 12, MUTED)
    f.text(14, 438, 'The DFL step is a 1×1 convolution whose 16 weights are exactly 0, 1, … 15: the bins of L05 are constants in the file, not outputs.', 12, MUTED)
    f.text(14, 456, 'The stock file gives the box as centre x, centre y, width, height; decode_v8() goes straight to the corners x1 y1 x2 y2.', 12, MUTED)
    f.text(14, 478, 'decode_v8() also adds a step the stock tail does not have: an early threshold filter before DFL, box and sigmoid (figure below, step 2).', 12, BLUE, 700)
    return f.html()


def figure_why():
    f = Fig('l08e', 470, 'Why we cut: one shared INT8 ruler ruins the scores, and the 8400-cell tail does not fit the NPU',
            'Reason 1, accuracy. INT8 stores each tensor on one ruler of 256 ticks. The uncut output is one tensor of 1 by 84 by 8400 that holds box numbers up to 640 and scores '
            'between 0 and 1, so on the 20 calibration photos its ruler runs from 0 to 641.4 and one tick is 2.52. A score of 0.88 is less than half a tick, so it rounds to 0; '
            'simulated on bus.jpg, all scores become 0. After the cut there are six tensors with their own rulers: the box ticks are 0.118, 0.094 and 0.083, the class ticks '
            '0.128, 0.201 and 0.227. Reason 2, it does not fit. When the toolkit converts the uncut file it reports a value 0x20d0, which is 8400, above the limit 0x7ff, and a value 0x20cf, '
            'which is 8399, above the limit 0x1fff. On the board the run fails at the multiply by stride, times out after 6 seconds and the NPU resets.')
    f.text(14, 22, 'Why cut at all? Two reasons, both caused by the 8400-cell tail', 15, INK, 700)
    f.panel(6, 34, 488, 424, 'Reason 1 · accuracy', 'INT8 gives every tensor one ruler of 256 ticks (L06)', GREY)
    f.panel(506, 34, 488, 424, 'Reason 2 · it does not fit', 'the NPU cannot run the 8400-cell tail', GREY)
    X0, X1 = 30, 470
    f.text(24, 100, 'One tensor 1×84×8400 holds boxes (0 … 640) and scores (0 … 1),', 12.5, INK)
    f.text(24, 118, 'so both share one ruler. Its range on the 20 calibration photos:', 12.5, INK)
    f.rect(X0, 142, X1 - X0, 22, BROWN, LIGHT[BROWN], 3, 1.5)
    f.text(250, 158, 'boxes: 0 … 640 px', 12, INK, 400, 'middle')
    f.rect(X0, 142, 4.3, 22, ORANGE, ORANGE, 0, 1)
    f.text(X0, 136, 'zoom on the first 6 units ↓', 11.5, BROWN, 700)
    f.text(X0, 182, '0', 11.5, MUTED)
    f.text(X1, 182, '641.4', 11.5, MUTED, 400, 'end')
    f.line(X0, 166, X0, 206, MUTED, 1, '3 3')
    f.line(X0 + 4.3, 166, X1, 206, MUTED, 1, '3 3')
    k = 70
    f.rect(X0, 222, k, 16, VERM, LIGHT[VERM], 2, 1.5)
    f.text(X0, 214, 'scores 0 … 1', 11.5, VERM, 700)
    f.line(X0, 240, X1, 240, INK, 1.5)
    for v, lab in ((0, '0'), (2.515, '2.52'), (5.03, '5.03')):
        f.line(X0 + v * k, 232, X0 + v * k, 248, INK, 1.5)
        f.text(X0 + v * k, 264, lab, 11.5, INK, 400, 'middle')
    f.circle(X0 + 0.88 * k, 230, 5, VERM, VERM)
    f.text(X0 + 0.88 * k + 8, 264, '0.88 → 0', 11.5, VERM, 700)
    f.line(X0 + 1.2575 * k, 214, X0 + 1.2575 * k, 248, VERM, 1.5, '4 3')
    f.text(X0 + 1.2575 * k + 6, 214, 'half a tick = 1.26', 11.5, VERM, 700)
    f.text(X0 + 1.2575 * k + 6, 228, 'left of it: rounds to 0', 11.5, VERM)
    f.text(250, 284, 'the ticks are 641.4 / 255 = 2.52 apart', 11.5, MUTED, 400, 'middle')
    f.box(24, 296, 452, 54, 'one ruler: every score becomes 0', ['simulated on bus.jpg: best score 0.88 → 0.00, 41 scores above 0.25 → 0'],
          VERM, LIGHT[VERM], tsize=13, lsize=12)
    f.text(24, 374, 'After the cut: six tensors, six rulers (real values, rknn_info in L05)', 12.5, INK, 700)
    f.text(24, 394, 'box tensors    one tick = 0.118 · 0.094 · 0.083', 11.5, INK, mono=True)
    f.text(24, 411, 'class tensors  one tick = 0.128 · 0.201 · 0.227', 11.5, INK, mono=True)
    f.text(24, 438, 'The single ruler had 2.52: 11 to 30 times coarser.', 12.5, INK, 700)
    X = 526
    f.text(X, 100, 'When the toolkit converts the uncut file (step 3) it prints:', 12.5, INK)
    f.text(X, 118, '"REGTASK: the value does not fit its field". The numbers:', 12.5, INK)
    sc = 400 / 8400
    for y, lim, limtxt, val, valtxt in ((140, 2047, 'limit 0x7ff = 2047', 8400, 'value 0x20d0 = 8400'),
                                        (218, 8191, 'limit 0x1fff = 8191', 8399, 'value 0x20cf = 8399')):
        f.text(X, y, limtxt, 12, MUTED)
        f.rect(X, y + 5, lim * sc, 12, GREY, LIGHT[GREY], 2, 1.5)
        f.text(X, y + 36, valtxt, 12, VERM, 700)
        f.rect(X, y + 41, val * sc, 12, VERM, '#f9c9b0', 2, 1.5)
    f.text(X, 292, '8400 = 6400 + 1600 + 400 cells; 0x20cf is 8400 − 1.', 12, INK, 700)
    f.box(522, 308, 456, 88, 'on the board (step 3)',
          ['"failed to submit" at /model.22/Mul_2 (the × stride step)', 'then a 6 s timeout and "RKNPU: soft reset"', 'the output stays stuck at one value, 325.65'],
          VERM, LIGHT[VERM], tsize=13, lsize=12)
    f.text(X, 420, 'After the cut no tensor has 8400 cells (the largest grid: 6400).', 12.5, INK, 700)
    f.text(X, 440, 'It converts without errors and runs in about 40 ms (step 4).', 12.5, MUTED)
    return f.html()


def figure_decoder():
    f = Fig('l08g', 420, 'decode_v8() on the CPU: a cheap test first, then the real work only on the cells that pass',
            'Six steps of decode_v8 with the numbers of bus.jpg. 1: pair each box tensor with its class tensor, 8400 cells in total. 2: the early threshold filter. '
            'The largest of the 80 raw class numbers of a cell is compared with the logit of the threshold, minus 1.10, without any sigmoid; 41 of the 8400 cells pass. '
            '3: for the 41 cells, class by argmax and score by sigmoid. 4: DFL, softmax over the 16 bins of each of the four sides. 5: box corners from the cell centre, the distances and the stride. '
            '6: NMS keeps 5 objects. Below, the same work in the stock tail: DFL on all 8400 cells is 33,600 softmaxes, in decode_v8 only 164, because the filter comes first.')
    f.text(14, 22, 'What decode_v8() does with the six tensors: a cheap test first, then the real work on a few cells', 15, INK, 700)
    stages = (('1 · pair', ['(box, class) pairs', 'cv2.0 + cv3.0', 'cv2.1 + cv3.1 …'], '8400 cells', '6400 + 1600 + 400', False),
              ('2 · early filter', ['best = cls.max(0)', 'best ≥ −1.10', '(= logit(0.25))'], '41 cells pass', 'of 8400, so 0.5 %', True),
              ('3 · class, score', ['cid = argmax', 'sigmoid(best)', 'kept cells only'], '41 × (id, score)', 'see the class figure', False),
              ('4 · DFL', ['softmax, 16 bins', 'Σ bin × weight', 'kept cells only'], '41 × 4 distances', 'as in L05', False),
              ('5 · box corners', ['(x + 0.5 ∓ d) × s', 'x1 y1 x2 y2', 's = 8, 16 or 32'], '41 boxes', 'in 640 × 640 pixels', False),
              ('6 · NMS', ['drop boxes of the', 'same class that', 'overlap > 0.45'], '5 objects', 'as in L07', False))
    W, G, Y = 142, 27, 66
    for i, (title, lines, count, note, hot) in enumerate(stages):
        x = 6 + i * (W + G)
        f.box(x, Y, W, 96, title, lines, BLUE, LIGHT[BLUE], lmono=True, tsize=13, lsize=11, lcolor=INK, sw=3.5 if hot else 2)
        f.text(x + 2, Y + 118, count, 12.5, BLUE if hot else INK, 700)
        f.text(x + 2, Y + 135, note, 11.5, MUTED)
        if i:
            f.arrow([(x - G + 1, Y + 48), (x - 1, Y + 48)], 'thin')
    f.text(6 + (W + G) + 2, Y - 8, '★ not in the stock tail', 12, BLUE, 700)
    f.text(14, 238, 'Why the order matters: the work of the DFL step, counted in softmaxes of 16 values', 13, INK, 700)
    f.text(14, 262, 'The stock tail: DFL on every cell, 8400 × 4 sides = 33,600 softmaxes', 12.5, INK)
    f.rect(14, 270, 970, 22, GREY, LIGHT[GREY], 3, 1.5, '5 4')
    f.text(14, 316, 'decode_v8(): the filter comes first, so DFL runs on 41 × 4 sides = 164 softmaxes', 12.5, BLUE, 700)
    f.rect(14, 324, 970 * 164 / 33600, 22, BLUE, '#cfe3f3', 1, 1.5)
    f.text(14 + 970 * 164 / 33600 + 10, 340, '← this thin sliver, 0.5 %', 12, BLUE, 700)
    f.text(14, 372, 'The sigmoid saves even more: 8400 × 80 = 672,000 numbers in the stock tail, 41 in decode_v8().', 12, MUTED)
    f.text(14, 390, 'The filter can compare raw logits because the sigmoid keeps the order (L07): score ≥ 0.25 is the same as logit ≥ −1.10.', 12, MUTED)
    f.text(14, 408, 'Numbers: float yolov8n_cut.onnx on bus.jpg in WSL, conf 0.25 and NMS IoU 0.45 (the course defaults). The C++ decoder runs the same test on the int8 values.', 12, MUTED)
    return f.html()


def figure_classes():
    f = Fig('l08f', 486, 'The 80 numbers of one cell: the position is the class, the height is the confidence',
            'Two cells of the 20 by 20 grid, computed with the cut model on bus.jpg, after the sigmoid. Each bar is one of the 80 class numbers, in the order of coco80.txt. '
            'Left, a cell on the bus: only the bar at position 5 is tall, 0.85. The position 5 is the line for bus in coco80.txt, so the class is bus; the height 0.85 is the confidence. '
            'Right, a cell in the top left corner of the photo, where there is no object: all 80 bars are almost zero. The decoder reads the 80 numbers twice: the largest value, '
            'cls.max, is the confidence, and its position, cls.argmax, is the class. The 80 numbers are separate answers, not shares of 100 percent: they add up to 0.85 on the bus cell and to about 0 in the empty cell.')
    f.text(14, 22, 'One cell, 80 numbers: the position says which class, the height says how sure', 15, INK, 700)
    pitch, bw = 5.4, 4.2

    def chart(px, title, sub, top, tallest):
        f.panel(px, 34, 488, 262, title, sub, GREY)
        x0, base, sc = px + 36, 250, 130
        f.line(x0 - 6, base - sc, x0 + 80 * pitch, base - sc, '#cbd5e1', 1, '3 4')
        f.text(x0 - 10, base - sc + 4, '1.0', 11, MUTED, 400, 'end')
        f.text(x0 - 10, base + 4, '0', 11, MUTED, 400, 'end')
        for i in range(80):
            v = top if i == tallest else 0
            h = max(1.6, v * sc)
            hot = i == tallest and v > 0.5
            f.rect(x0 + i * pitch, base - h, bw, h, VERM if hot else BLUE, '#f4b393' if hot else '#cfe3f3', 0, 0.9)
        f.line(x0 - 4, base + 1, x0 + 80 * pitch, base + 1, SLATE, 1.5)
        f.text(x0, base + 30, '0 = person', 11.5, MUTED)
        f.text(x0 + 80 * pitch - 4, base + 30, '79 = toothbrush', 11.5, MUTED, 400, 'end')
        f.text(x0 + 40 * pitch, base + 30, 'position', 11.5, MUTED, 400, 'middle')
        return x0, base, sc

    x0, base, sc = chart(6, 'A cell on the bus', 'cell (9, 8) of the 20 × 20 grid, 80 numbers after the sigmoid', 0.847, 5)
    bx = x0 + 5 * pitch + bw / 2
    f.line(bx, base + 3, bx, base + 8, VERM, 1.5)
    f.text(bx, base + 18, '5', 12, VERM, 700, 'middle')
    f.text(bx + 14, base - 0.847 * sc - 4, 'position 5 = bus', 12.5, VERM, 700, halo=True)
    f.text(bx + 14, base - 0.847 * sc + 14, 'height 0.85 = confidence', 12.5, VERM, 700, halo=True)
    f.text(x0 + 24 * pitch, base - 62, 'the other 79 numbers are below 0.003', 12, MUTED)
    f.text(x0 + 24 * pitch, base - 46, '(drawn as thin stubs)', 12, MUTED)

    x0, base, sc = chart(506, 'A cell with no object', 'cell (0, 0), the top left corner of the photo', 0.0, -1)
    f.text(x0 + 6, base - 100, 'all 80 numbers are below 0.001:', 12.5, INK, 700)
    f.text(x0 + 6, base - 82, 'nothing here, so the cell is skipped', 12.5, INK, 700)
    f.text(x0 + 6, base - 62, 'the best score is far under the 0.25 threshold', 12, MUTED)

    f.box(6, 312, 320, 98, 'how sure?  →  the value', ['best  = cls.max(0)', 'score = sigmoid(best)', 'bus cell: 0.85'],
          BLUE, LIGHT[BLUE], lmono=True, tsize=13.5, lsize=12.5, lcolor=INK)
    f.box(340, 312, 320, 98, 'which class?  →  the position', ['cid  = cls.argmax(0)', 'name = coco80.txt[cid]', 'bus cell: 5 → bus'],
          BLUE, LIGHT[BLUE], lmono=True, tsize=13.5, lsize=12.5, lcolor=INK)
    f.box(674, 312, 320, 98, 'not a share of 100 %', ['80 separate answers, 80 sigmoids.', 'sum of the 80: bus cell 0.85, empty cell 0.00.',
                                                      'A softmax would force 1.00 everywhere.'], GREY, LIGHT[GREY], tsize=13.5, lsize=12.5)
    f.text(14, 436, 'The six outputs of the model are logits (raw numbers); this figure shows them after the sigmoid, which decode_v8() applies only to the best number of a cell.', 12, MUTED)
    f.text(14, 454, 'Computed in WSL: yolov8n_cut.onnx (float) on bus.jpg. The board runs INT8 and gives 0.86 for the bus (step 4); the idea is the same.', 12, MUTED)
    f.text(14, 472, 'The order of the 80 positions is fixed by the training data (the COCO label list), so position 5 means bus in every YOLOv8n model trained on COCO.', 12, MUTED)
    return f.html()


def figure():
    f = Fig('l08', 232, 'Decode one cell of the 80 by 80 grid: four distances, each a softmax over 16 bins',
            'Example numbers. A cell of the 80 by 80 grid has a centre at (x + 0.5, y + 0.5). Each of its four sides, left, top, right and bottom, has 16 bin scores. '
            'The softmax turns the 16 scores of the left side into weights, and the expected value of the bin number is the distance, here 1.7 cells. '
            'With the four distances the box corners follow from the formulas shown, times the stride, and the score is the sigmoid of the largest of the 80 class logits.')
    # decode one cell
    f.text(14, 22, 'Decode one cell (example numbers)', 13, INK, 700)
    gx, gy, c = 40, 38, 30
    for j in range(7):
        f.line(gx + j * c, gy, gx + j * c, gy + 5 * c, '#cbd5e1', 1)
    for j in range(6):
        f.line(gx, gy + j * c, gx + 6 * c, gy + j * c, '#cbd5e1', 1)
    cx, cy = gx + 2.5 * c, gy + 2.5 * c
    d = dict(l=1.7, t=1.3, r=2.2, b=1.5)
    f.rect(cx - d['l'] * c, cy - d['t'] * c, (d['l'] + d['r']) * c, (d['t'] + d['b']) * c, ORANGE, 'none', 1, 3)
    f.arrow([(cx, cy), (cx - d['l'] * c + 2, cy)], 'thin')
    f.arrow([(cx, cy), (cx, cy - d['t'] * c + 2)], 'thin')
    f.arrow([(cx, cy), (cx + d['r'] * c - 2, cy)], 'thin')
    f.arrow([(cx, cy), (cx, cy + d['b'] * c - 2)], 'thin')
    f.circle(cx, cy, 4, BLUE, BLUE)
    f.text(cx - 27, cy - 5, 'left', 11, INK, 700, 'middle', halo=True)
    f.text(cx + 34, cy - 5, 'right', 11, INK, 700, 'middle', halo=True)
    f.text(cx + 6, cy - 22, 'top', 11, INK, 700, 'start', halo=True)
    f.text(cx + 6, cy + 30, 'bottom', 11, INK, 700, 'start', halo=True)
    f.text(gx + 3 * c, gy + 5 * c + 20, 'cell centre (x + 0.5, y + 0.5)', 11.5, MUTED, 400, 'middle')
    # 16-bin distribution for the left side
    p = [0.05, 0.35, 0.45, 0.12, 0.03] + [0.0] * 11
    e = sum(i * v for i, v in enumerate(p))
    hx, hb, bw = 290, 172, 15
    f.text(hx, 44, 'left side: 16 bins → softmax', 12.5, INK, 700)
    for i, v in enumerate(p):
        h = max(2, v * 200)
        f.rect(hx + i * bw, hb - h, bw - 3, h, PURPLE, '#e9e1f5', 1, 1)
    f.line(hx - 2, hb, hx + 16 * bw, hb, INK, 1.2)
    for b in (0, 5, 10, 15):
        f.text(hx + b * bw + 6, hb + 16, str(b), 11, MUTED, 400, 'middle')
    ex = hx + e * bw + 6
    f.line(ex, 64, ex, hb + 4, VERM, 2)
    f.text(ex + 6, 72, 'expected value = %.1f cells' % e, 12, VERM, 700)
    f.text(hx, hb + 36, 'd = Σ p_b · b   (b = 0 … 15)', 12.5, INK, 700, mono=True)
    f.box(560, 32, 430, 180, 'box and score of cell (x, y), stride s',
          ['x1 = (x + 0.5 − d_left)   · s', 'y1 = (y + 0.5 − d_top)    · s', 'x2 = (x + 0.5 + d_right)  · s',
           'y2 = (y + 0.5 + d_bottom) · s', 'score = sigmoid(max of 80 logits)', 'class = index of that max'],
          SLATE, '#f8fafc', lmono=True, lsize=13, lcolor=INK)
    return f.html()




FIGURE = figure()
FIGURE_FILES = figure_files()
FIGURE_PARTS = figure_parts()
FIGURE_STACKS = figure_stacks()
FIGURE_TAIL = figure_tail()
FIGURE_WHY = figure_why()
FIGURE_CLASSES = figure_classes()
FIGURE_DECODER = figure_decoder()


LAB = dict(
    num=8, file='L08_yolov8.html', title='YOLOv8: export, cut the tail, decode DFL boxes',
    zh='YOLOv8：导出、裁剪尾部、DFL 解码',
    goal=P('Bring a current-generation, anchor-free detector to this NPU without vendor scripts: export YOLOv8n with Ultralytics, '
           'learn its three parts (backbone 骨干网络, neck 颈部网络, head 检测头) and the tail that the NPU cannot run, '
           '<b>cut the graph</b> 裁剪计算图 before that tail, convert, and decode the six head tensors on the CPU.'),
    outline=['The chain of files: trained model → ONNX → cut ONNX → RKNN → board',
             'Backbone, neck and head: where the three grids (80, 40, 20) come from',
             'Inside the head: the box stack cv2 and the class stack cv3 give six tensors',
             'The 80 numbers of one cell: the position is the class, the value is the confidence',
             'The tail of the full model: 8400 cells, DFL, dist2bbox, sigmoid',
             'Why cut: the INT8 ruler is too coarse, and the 8400-cell tail does not fit the NPU',
             'Cutting the ONNX with onnx.utils.extract_model',
             'Decoding on the CPU: early filter first, then DFL and box corners for the kept cells',
             'YOLOv8n vs YOLOv5s on this board: speed and scores'],
    background=(
        P('<b>Where does this lab start?</b> In <a href="L05_rknn_c_api.html">L05</a> you ran a finished YOLOv8n file, and in <a href="L06_convert.html">L06</a> '
          'you converted a YOLOv5s that already existed as an ONNX file. Here you build the YOLOv8n file yourself, starting from the trained model. '
          'The model comes from <b>Ultralytics</b>, the company and Python package behind YOLOv5 and YOLOv8. '
          'Two steps are new: <b>export</b> 导出 (step 1) and <b>cut</b> 裁剪 (step 2).'),
        '<span id="fig-files"></span>',
        READ('One box is one file, left to right. A number is the tool that turns one file into the next; the list below says what each tool does. '
             'The red dashed box is a shortcut that does not work: step 3 shows it.'),
        FIGURE_FILES,
        P('<b>Three parts.</b> Every YOLO network has the same plan, and the tensors between its layers are called <b>feature maps</b> 特征图. '
          'The <b>backbone</b> 骨干网络 reads the photo and shrinks it step by step to 80 × 80, 40 × 40 and 20 × 20 cells; every shrink keeps more numbers per cell, '
          'and a deeper cell has looked at a larger part of the photo (<a href="L05_rknn_c_api.html#reach">receptive field 感受野, L05</a>). '
          'The <b>neck</b> 颈部网络 mixes the three maps: it enlarges a deep map (<b>upsample</b> 上采样: every cell is copied into 2 × 2 cells) and merges it with the finer one, '
          'then shrinks again with a stride-2 convolution and merges again, so each grid gets both fine detail and deep meaning. '
          'The <b>head</b> 检测头 turns each mixed map into the boxes and class scores you know from <a href="L07_yolov5.html#fig-grids">L07</a>.'),
        '<span id="fig-parts"></span>',
        READ('Left to right: the photo goes through the three parts. Each row is one grid. Orange arrows are feature maps on the move, grey boxes are layers, '
             'and the numbers are the real shapes in <code>yolov8n.onnx</code>. The six boxes on the right are the six tensors of L05 and L07.'),
        FIGURE_PARTS,
        P('<b>Why three rows?</b> Objects come in many sizes. A cell of the 20 × 20 grid has seen a large part of the photo, which suits a bus; '
          'a cell of the 80 × 80 grid has seen only a little, which suits a small object. Three grids cover small, medium and large objects in one pass.'),
        BOX('note', 'Names you will meet in papers and code',
            UL(['<b>scale</b>: papers and code call the three rows "scales" (multi-scale detection). They are the same three grids; this lab says <b>grid</b>. '
                'It is not the <b>scale</b> of an INT8 tensor (L05, L06), which is a different thing.',
                '<b>P3, P4, P5</b>: the code\'s names for the rows, from stride 8, 16 and 32 (2³, 2⁴, 2⁵).',
                '<b>head</b>: Ultralytics\' config file calls layers 10 to 22 all "head". The papers, and this course, call layers 10 to 21 the neck '
                'and only layer 22 the head.'])),
        P('<b>Inside layer 22.</b> In the ONNX file the head is the layer <code>model.22</code>. For every row it holds two small stacks of convolutions 卷积, '
          'named <b>cv2</b> (box) and <b>cv3</b> (class) in the Ultralytics code; the digit after the dot is the row, so <code>cv2.0</code> is the box stack of the 80 × 80 grid. '
          'Each stack is three convolutions, and they are the part of the head that stays on the NPU.'),
        '<span id="fig-stacks"></span>',
        READ('Three rows, as in the figure above. Left: the neck output of the row. Middle: the two stacks, with the channels in and out of every convolution. '
             'Right: the six output tensors, which are the ones of L05 and L07. The red line is where this lab cuts the model.'),
        FIGURE_STACKS,
        P('<b>What are the 80 numbers?</b> The class stack ends with 80 channels, so every cell of a class tensor holds <b>80 numbers</b>: one for each object type of the COCO list, '
          'the 80 names in <code>app/assets/coco80.txt</code>. What a number means depends on its <b>position</b> in the 80 (the <b>class id</b> 类别编号, counted from 0): '
          'position 0 is always <code>person</code>, position 2 is <code>car</code>, position 5 is <code>bus</code>. The order comes from the training data, not from the code. '
          'So the 80 numbers answer two questions at once. <b>Which class?</b> is the <i>position</i> of the largest number. <b>How sure?</b> is its <i>value</i> (after the sigmoid of '
          '<a href="L07_yolov5.html#fig-sigmoid">L07</a>, 0 … 1). A single number never carries both; you need the whole list of 80 to find the winner. '
          'A schematic version of this idea is panel 3 of the <a href="L05_rknn_c_api.html#out-tensor">output tensor figure</a> in L05; here the numbers are real.'),
        '<span id="fig-classes"></span>',
        READ('Two cells of the 20 × 20 grid, each drawn as 80 bars, one bar per number, in the order of <code>coco80.txt</code>. Left: a cell on the bus; one bar is tall. '
             'Right: a cell in the empty top left corner; every bar is almost zero. The three boxes below show how the decoder reads such a cell, and why the 80 numbers are not shares of 100 %.'),
        FIGURE_CLASSES,
        P('<b>The full model does not stop there.</b> After the six outputs it adds a <b>tail</b> that turns them into one answer, <code>1×84×8400</code>: '
          '4 box numbers + 80 class scores for each of the 8400 cells. The tail is five small steps, and you already know two of them: DFL (L05) and sigmoid (L07).'),
        '<span id="fig-tail"></span>',
        READ('Left of the red line: what stays. Right of it: the tail, in dashed boxes because it is not in our model. The upper lane makes the box, the lower lane the class scores, '
             'and they meet in one tensor. Under each box: its output shape, and in blue the steps that <code>decode_v8()</code> does on the CPU instead.'),
        FIGURE_TAIL,
        P('<b>Why cut at all?</b> The full model would be simpler: one file, one output. It fails for two reasons, and both come from the tail you just saw. '
          '<b>1. Accuracy.</b> INT8 stores every tensor on one ruler of 256 ticks (<a href="L06_convert.html#ruler">L06</a>); one tick is the <b>scale</b> of L05. '
          'The single <code>1×84×8400</code> tensor holds box numbers up to 640 and scores between 0 and 1, so its ruler is very coarse. '
          '<b>2. It does not fit.</b> The tail works on tensors that are 8400 cells long, and the NPU cannot run them.'),
        '<span id="fig-why"></span>',
        READ('Left, reason 1: the same tensor on one ruler. The orange mark on the long bar is zoomed below it; every score falls inside the first half tick. '
             'Right, reason 2: the numbers in the toolkit error, and what the board does with the uncut file (you will see it yourself in step 3).'),
        FIGURE_WHY,
        P('The fix is the cut: the six outputs each get their own ruler, and the tail moves to the CPU (<code>decode_v8()</code>), which computes with ordinary float numbers. '
          'Rockchip\'s own model zoo does the same: its YOLOv8 example removes the subgraphs after the same two convolutions per row and keeps their outputs '
          '(<a href="https://github.com/airockchip/rknn_model_zoo/blob/main/examples/yolov8/README.md" target="_blank">rknn_model_zoo, examples/yolov8</a>).'),
        P('<b>The CPU side.</b> The stock tail runs DFL, box and sigmoid on all 8400 cells. <code>decode_v8()</code> turns the order around: '
          'first a cheap <b>early filter</b> 提前过滤, a threshold test on the raw numbers, and only then the same steps for the few cells that pass. '
          'The test needs no sigmoid, because the sigmoid keeps the order of the numbers (<a href="L07_yolov5.html#fig-sigmoid">L07</a>), so it compares the raw logit with <code>logit(0.25)</code> = −1.10.'),
        READ('Six steps, left to right, all in <code>decode_v8()</code> except the last (NMS is in <code>postprocess()</code>). Under each box: how much data is left after the step, '
             'for the photo bus.jpg. The thick box is the step the stock tail does not have. The two bars at the bottom count the DFL work with and without it.'),
        '<span id="fig-decoder"></span>',
        FIGURE_DECODER,
        P('The DFL step is the subject of <a href="L05_rknn_c_api.html#dfl">L05</a>. The figure below follows one of the 41 cells, here a cell of the 80 × 80 grid, the whole way to a box, with example numbers.'),
        READ('Left: one cell and its four distances to the sides of the box. Middle: the 16 bin scores of the left side, and their weighted average. '
             'Right: the formulas that turn the four distances into box corners in pixels, and the score and class, which are the two readings of the 80 numbers in the <a href="#fig-classes">class figure</a>.'),
        '<span id="fig-decode"></span>',
        FIGURE,
        BOX('tip', 'Why 16 bins per side instead of one number?',
            P('YOLOv8 predicts each side\'s distance as a small probability distribution over 0 … 15 cells (<a href="L05_rknn_c_api.html#dfl">DFL, L05</a>). The expected value is the distance, '
              'which copes well with blurry edges. On the CPU this is 4 softmaxes of 16 values per kept cell — cheap, because only cells above the threshold are decoded.')
            + UL(['<code>decode_v8()</code> (Python) and <code>RknnYolo::decode_v8()</code> (C++) do the steps of the <a href="#fig-decoder">decoder figure</a>, with the early filter first.',
                  '<code>host/check_decoders.py</code> checks <code>decode_v8()</code> against the full ONNX model and Ultralytics on WSL: the same 5 boxes on bus.jpg.'])),
        KEYWORDS(['<b>feature map</b> 特征图: the tensor between two layers, <code>1 × C × H × W</code>; every layer of the backbone and neck makes one.',
                  '<b>backbone</b> 骨干网络: layers 0 to 9; reads the photo and shrinks it to the 80 × 80, 40 × 40 and 20 × 20 maps.',
                  '<b>neck</b> 颈部网络: layers 10 to 21; <b>upsample</b> 上采样 (copy every cell into 2 × 2 cells) and merge, so each grid gets fine detail and deep meaning.',
                  '<b>head</b> 检测头: layer 22; for each grid a box stack <code>cv2</code> and a class stack <code>cv3</code>. It is the part that stays on the NPU.',
                  '<b>grid</b> 网格 (also called "scale" in papers): one of the three rows, strides 8, 16 and 32 (P3, P4, P5). Not the INT8 scale.',
                  '<b>class id</b> 类别编号: the position 0 … 79 of a number among the 80 of a cell, and the line number in <code>coco80.txt</code> (0 person, 2 car, 5 bus).',
                  '<b>logit</b> 对数几率 and <b>score</b>: the raw class number of the model is a logit; the sigmoid of it is the score, the confidence 置信度 (0 … 1) the decoder reports (L07).',
                  '<b>early filter</b> 提前过滤: the threshold test on the raw logits that <code>decode_v8()</code> runs first; only the cells that pass are decoded (41 of 8400 on bus.jpg).',
                  '<b>tail</b> 尾部: this course\'s name for the steps the full model adds after the six head outputs: join, DFL, dist2bbox, sigmoid, concat.',
                  '<b>anchor-free</b>: YOLOv8 has no preset box sizes; each cell predicts distances to the four box sides.',
                  '<b>DFL</b> (distribution focal loss): the training method behind the 16-bin side distributions (L05).',
                  '<b>cut / extract a graph</b> 裁剪: make the model end at chosen tensors (<code>host/cut_onnx.py</code> with <code>onnx.utils.extract_model</code>).'])),
    steps=(
        STEP(1, 'Export YOLOv8n to ONNX (WSL)',
             CMD('wsl', '''cd /mnt/d/RockChip/opencv_study/claude_lab/host/models
~/claude_lab_venvs/yolo_export/bin/yolo export model=yolov8n.pt format=onnx opset=12 imgsz=640 simplify=True'''),
             REF('L08_yolov8.txt', 'yolo export', title='Expected output (WSL)'),
             P('<code>opset=12</code> and a static 640×640 shape keep the graph simple for toolkit 1.5.0. <code>yolov8n.pt</code> is downloaded automatically the first time.'),
             P('In the log, <code>output shape(s) (1, 84, 8400)</code> and <code>12.3 MB</code> describe the first ONNX file of the <a href="#fig-files">file figure</a>: '
               'one output, the full model with its <a href="#fig-tail">tail</a>.')),
        STEP(2, 'Look at the head, then cut the tail',
             P('Open <code>host/models/yolov8n.onnx</code> in <a href="https://netron.app" target="_blank">Netron</a> and find the last <code>Conv</code> of <code>cv2.0</code> and of <code>cv3.0</code>: '
               'the ends of the two stacks in the <a href="#fig-stacks">head figure</a>. Follow their outputs: <code>Reshape</code> and <code>Concat</code>, the first steps of the '
               '<a href="#fig-tail">tail figure</a>. The script cuts exactly there and keeps the six last convolutions as outputs:'),
             CMD('wsl', '''cd /mnt/d/RockChip/opencv_study/claude_lab
~/claude_lab_venvs/rknn150/bin/python host/cut_onnx.py host/models/yolov8n.onnx host/models/yolov8n_cut.onnx --yolov8-head
~/claude_lab_venvs/rknn150/bin/python host/convert.py host/models/yolov8n_cut.onnx --out app/models/yolov8n_cut_rk3566_i8.rknn'''),
             OUT(ref('L08_yolov8.txt', 'cut_onnx') + '\n' + ref('L08_yolov8.txt', 'yolov8n_cut.onnx --out', head=2), 'Expected output (WSL)'),
             P('The six lines are the six tensors of the head figure, in the order the decoders expect. The cut file is almost as big as before (12.3 → 12.1 MB), '
               'because the tail has almost no weights; what changes is the number of outputs, one before and six now.'),
             BOX('note', 'Why not let the toolkit cut?', P('<code>rknn.load_onnx(..., outputs=[...])</code> is the documented way, but both toolkit 1.5.0 and 1.5.2 crash with a segmentation fault on this model. '
                 'Cutting the ONNX file first with <code>onnx.utils.extract_model</code> is reliable and lets you inspect the result.'))),
        STEP(3, 'The uncut model, for the record (do not deploy it)',
             REF('L08_yolov8.txt', 'host/models/yolov8n.onnx --out host/models/yolov8n_full', title='Conversion of the uncut model (WSL)', head=4),
             OUT(ref('L08_yolov8.txt', 'RKNNLite load_rknn') + '\n' + ref('L08_yolov8.txt', 'dmesg'), 'Captured once on this board'),
             P('This is reason 2 of the <a href="#fig-why">why-cut figure</a>. In the conversion log (scroll the box to the right), <code>value: 0x20d0</code> is 8400 and <code>limit: 0x7ff</code> is 2047. '
               'On the board, <code>Mul:/model.22/Mul_2</code> is the "× stride" step of the <a href="#fig-tail">tail figure</a>.'),
             P('Output stuck at one value (325.65), 6.4 s per run, kernel <code>RKNPU: soft reset</code>. The board recovered by itself, but a product would hang. '
               'The file is kept in <code>host/models/</code> only as evidence.')),
        STEP(4, 'Run it and compare with YOLOv5s',
             CMD('board', '''cd ~/claude-lab/app
python3 py/detect.py assets/bus.jpg --model yolov8n --out results/l08/bus | grep -E '^objects'
./build/rknn_info models/yolov8n_cut_rk3566_i8.rknn 50 | grep want_float
./build/rknn_info models/yolov5s_relu_rk3566_i8.rknn 50 | grep want_float'''),
             OUT(ref('L07_detect_bus.txt', '--model yolov8n --out results/l07/yolov8n', grep='^objects') + '\n' +
                 ref('L05_rknn_info.txt', 'yolov8n_cut', grep='want_float') + '\n' +
                 ref('L05_rknn_info.txt', 'yolov5s_relu', grep='want_float')),
             P('YOLOv8n: 40 ms on the NPU vs 48 ms for YOLOv5s, with similar or better scores (the bus: 0.86 vs 0.69). It is the course default. '
               'Both models use three grids (L07); what differs is the head: anchors and objectness in YOLOv5s, distances and class scores only in YOLOv8n.')),
        STEP(5, 'Read the decoder',
             P('Find the six steps of the <a href="#fig-decoder">decoder figure</a> in the code: the pairs, the early filter (<code>np.nonzero(best >= thr)</code>), class and score, DFL, the corners and the stride (NMS is in <code>postprocess()</code>). Class and score are the two readings of the 80 numbers, <code>max</code> (confidence) and <code>argmax</code> (class), as in the <a href="#fig-classes">class figure</a>; DFL and the corners are the <a href="#fig-decode">one-cell figure</a>.'),
             UL(['Python: <code>decode_v8()</code> in <code>py/yolo.py</code> — vectorized over the cells that pass <code>logit(conf)</code>.',
                 'C++: <code>RknnYolo::decode_v8()</code> in <code>cpp/src/rknn_yolo.hpp</code> — works directly on int8 values; the threshold is quantized once per tensor.',
                 'Both pair outputs as (box, cls) in the order produced by <code>cut_onnx.py</code> and shown in the <a href="#fig-stacks">head figure</a>: cv2.0, cv3.0, cv2.1, cv3.1, cv2.2, cv3.2.']))),
    tips=['YOLO11 and newer ultralytics models use the same <code>cv2/cv3</code> Detect head; <code>cut_onnx.py --yolov8-head</code> looks for it under <code>model.22</code> or <code>model.23</code>. Their attention blocks may need a newer toolkit — try, then check the board log.',
          'A custom-trained YOLOv8 with N classes has <code>(1, N, H, W)</code> class tensors; the decoders read N from the shape.',
          'Keep <code>imgsz</code> at 640 unless you also change the course code\'s 640 assumptions (letterbox size is read from the model in C++).',
          'Ultralytics fuses BatchNorm into Conv on export; you will not see BN nodes in Netron.'],
    questions=[
        ('Where does 8400 come from, and what does the stock output <code>1×84×8400</code> hold per cell?',
         P('80 × 80 + 40 × 40 + 20 × 20 = 6400 + 1600 + 400 = 8400 cells. Each cell has 84 numbers: 4 box numbers and 80 class scores.')),
        ('A paper says "detection at three scales". Which numbers in this lab are meant, and is it the INT8 scale of L05?',
         P('The three grids, 80 × 80, 40 × 40 and 20 × 20 (strides 8, 16, 32). It is not the INT8 scale, which is the size of one tick of a tensor\'s ruler.')),
        ('One cell of a class tensor has 80 numbers. How does the decoder get the class and the confidence from them, and what does an empty cell look like?',
         P('The largest number gives the confidence (after the sigmoid), and its position gives the class: <code>cls.max(0)</code> and <code>cls.argmax(0)</code>, then <code>coco80.txt[id]</code>. '
           'In an empty cell all 80 numbers stay low, so even the best one is far under the threshold and the cell is skipped.')),
        ('A cell scores 0.85 at position 5 and almost 0 elsewhere. Is it "85 % bus, 15 % something else"?',
         P('No. Each of the 80 numbers has its own sigmoid, so they are 80 separate answers to "is there a <i>this class</i> here?" and do not add up to 1. '
           'Here the sum is 0.85, and in an empty cell it is about 0.')),
        ('DFL gives the expected distances d = (2.0, 1.5, 3.0, 4.5) (left, top, right, bottom) at cell x=10, y=20 of the 80×80 map. What is the box?',
         P('Stride 8: x1 = (10.5 − 2)·8 = 68, y1 = (20.5 − 1.5)·8 = 152, x2 = (10.5 + 3)·8 = 108, y2 = (20.5 + 4.5)·8 = 200.')),
        ('Why is there no objectness channel in YOLOv8?',
         P('The class score itself is trained to be the detection confidence (task-aligned assignment); one sigmoid per class replaces obj × class.')),
        ('Why does decode_v8() test the threshold before the DFL step, and why can it do the test without the sigmoid?',
         P('Almost every cell is empty (41 of 8400 pass on bus.jpg), so DFL on all of them would waste about 33,000 softmaxes. The sigmoid keeps the order of numbers, '
           'so <code>score ≥ 0.25</code> is the same as <code>logit ≥ logit(0.25) = −1.10</code>: compare the raw largest number first, and apply the sigmoid only to the few that pass.')),
        ('Why quantize the threshold instead of de-quantizing all class logits in C++?',
         P('Comparing int8 values is one instruction per cell and class; only cells above the threshold are de-quantized and decoded.')),
        ('What exactly fails when you run the uncut model on this board?',
         P('NPU jobs for the large 8400-wide tail ops (e.g. <code>/model.22/Mul_2</code>) cannot be submitted/complete; librknnrt reports <code>failed to submit</code>, the driver times out after ~6 s and soft-resets the NPU, and the output is garbage. '
           'The toolkit already warns at conversion time: the value 8400 (<code>0x20d0</code>) is above the limit 2047 (<code>0x7ff</code>).')),
        ('The uncut model also has an accuracy problem. Why does one INT8 tensor with boxes and scores hurt the scores?',
         P('One tensor has one ruler of 256 ticks. Boxes reach 640, so one tick is about 2.5, and a score below 1.26 (half a tick) rounds to 0. '
           'After the cut, every tensor has its own, much finer ruler.'))],
    interview=[
        ('How do you deploy a model whose post-processing does not suit the NPU?',
         P('Cut the graph before it (extract_model or the converter\'s outputs option), run the backbone, neck and head on the NPU, and implement the rest on the CPU, '
           'vectorized and thresholded early. Validate against the original framework on known images.')),
        ('YOLOv5 vs YOLOv8 decoding — the key differences?',
         P('v5: 3 anchors per cell, objectness, box = sigmoid offsets × anchors. v8: anchor-free, no objectness, box = DFL expected distances from the cell centre, separate class logits.'))],
    files=['<code>host/cut_onnx.py</code> · <code>host/convert.py</code> · <code>host/models/yolov8n*.onnx</code> · <code>app/py/yolo.py</code> · <code>app/cpp/src/rknn_yolo.hpp</code>'],
    done=['You exported, cut and converted YOLOv8n yourself and the board detects the bus',
          'You can name the backbone, the neck and the head, and say what the three grids are',
          'You can read the class and the confidence from the 80 numbers of one cell',
          'You can explain both reasons to cut the tail',
          'You can decode one DFL box by hand'],
)
