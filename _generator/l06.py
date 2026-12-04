from lib import *


def figure():
    f = Fig('l06', 470, 'Converting ONNX to a quantized RKNN file with rknn-toolkit2 1.5.0',
            'host/convert.py takes yolov5s_relu.onnx (float32, NCHW 1x3x640x640), sets mean 0 and std 255 and the target rk3566 (1), '
            'loads the ONNX file (2), builds with quantization using 20 COCO photos (3) and exports an RKNN format v4 file (4). '
            'Inside build, the float model runs on every photo, the value range of each tensor is recorded, and a scale and zero point '
            'are chosen so that the range maps to the 256 int8 steps from minus 128 to 127.')
    f.panel(10, 10, 980, 430, 'WSL · host/convert.py', 'rknn150 venv · rknn-toolkit2 1.5.0', WSL)
    f.box(26, 70, 420, 56, 'yolov5s_relu.onnx', ['float32 · NCHW 1 × 3 × 640 × 640'], BROWN, LIGHT[BROWN])
    f.arrow([(236, 126), (236, 150)], 'call', n=1, at=(212, 138))
    f.box(26, 150, 420, 56, 'rknn.config(mean_values=[[0,0,0]],', ['std_values=[[255,255,255]], target_platform="rk3566")'],
          PURPLE, mono=True, lmono=True, tsize=12.5, lsize=12)
    f.arrow([(236, 206), (236, 230)], 'call', n=2, at=(212, 218))
    f.box(26, 230, 420, 44, 'rknn.load_onnx(model)', [], PURPLE, mono=True, tsize=12.5)
    f.arrow([(236, 274), (236, 298)], 'call', n=3, at=(212, 286))
    f.box(26, 298, 420, 56, 'rknn.build(do_quantization=True,', ['dataset="host/build/dataset.txt")  # 20 photos'],
          PURPLE, mono=True, lmono=True, tsize=12.5, lsize=12)
    f.arrow([(236, 354), (236, 378)], 'call', n=4, at=(212, 366))
    f.box(26, 378, 420, 50, 'rknn.export_rknn(…_rk3566_i8.rknn)', ['RKNN format v4 → loads on the board  ✓'], BROWN, LIGHT[BROWN],
          mono=True, tsize=12.5)
    f.arrow([(446, 326), (490, 326), (490, 260), (506, 260)], 'thin')
    # inside build
    f.rect(506, 66, 468, 362, PURPLE, WHITE, 10, 2)
    f.text(740, 90, 'inside rknn.build(): calibration', 14, PURPLE, 700, 'middle')
    for i in range(3):
        f.rect(530 + i * 9, 106 + i * 7, 54, 38, GREY, '#dbeefa', 2, 1.2)
    f.text(612, 124, '20 COCO photos', 13, INK, 700)
    f.text(612, 142, 'host/calib/*.jpg', 12, MUTED, mono=True)
    f.arrow([(740, 156), (740, 176)], 'thin')
    f.box(530, 176, 420, 44, 'run the float model on each photo', ['record the value range of every tensor'], PURPLE, center=True)
    f.arrow([(740, 220), (740, 236)], 'thin')
    # histogram of one tensor
    import math
    bx, by, bw = 560, 316, 360
    for i in range(36):
        v = math.exp(-((i - 13) / 7.0) ** 2) * 62 + 4
        f.rect(bx + i * 10, by - v, 8, v, BROWN, '#f6dfa9', 1, 0.8)
    f.text(bx + 6, by - 64, 'values seen', 11.5, MUTED)
    f.text(bx + 6, by - 49, 'in one tensor', 11.5, MUTED)
    f.line(bx - 4, by - 76, bx - 4, by + 4, VERM, 2)
    f.line(bx + bw, by - 76, bx + bw, by + 4, VERM, 2)
    f.text(bx - 4, by - 80, 'min', 12, VERM, 700, 'middle')
    f.text(bx + bw, by - 80, 'max', 12, VERM, 700, 'middle')
    f.rect(bx - 4, by + 12, bw + 4, 14, SLATE, '#eef2f7', 3, 1.2)
    f.text(bx - 4, by + 42, '−128', 12, INK, 700, 'middle')
    f.text(bx + bw, by + 42, '127', 12, INK, 700, 'middle')
    f.text(bx + bw / 2, by + 42, '256 int8 steps', 12, MUTED, 400, 'middle')
    f.text(740, 392, 'scale ≈ (max − min) / 255, zero point = where 0.0 lands', 12.5, INK, 700, 'middle')
    f.text(740, 412, 'too few or odd photos → wrong range → lower accuracy', 12, VERM, 700, 'middle')
    f.legend(14, 456, [('box', BROWN, 'file'), ('box', PURPLE, 'toolkit call'), ('arrow', 'call', 'next call')])
    return f.html()


def figure_why():
    import math
    GREEN = '#166534'
    DATA_FILL, CUT_FILL, TICK_ON, TICK_OFF = '#f6dfa9', '#f4b393', '#f6c445', '#eef2f7'
    LO, HI = -3.5, 5.5          # the real values of the schematic tensor

    def dens(u):                 # mostly small values, a few strong ones near +5
        return (math.exp(-((u - 0.40) / 0.16) ** 2) + 0.55 * math.exp(-((u - 0.93) / 0.045) ** 2)
                + 0.12 * math.exp(-((u - 0.05) / 0.05) ** 2))

    f = Fig('l06b', 748, 'Why INT8 needs calibration: one ruler of 256 ticks per tensor',
            'Schematic. INT8 stores every tensor on a ruler with only 256 ticks from minus 128 to 127. The same real values (minus 3.5 to 5.5) '
            'are shown on three rulers. A: a ruler that is far too long (minus 40 to 40, a guess) uses only about 29 ticks, so close values share a tick. '
            'B: a ruler that is too short (minus 3 to 4) cuts the strong values off at 127. C: a ruler fitted to the min and max measured on the '
            'calibration photos uses all 256 ticks and cuts nothing. Below: the ruler ranges of five real tensors on the board are all different '
            '(for example 0 to 1 and minus 31 to 1.3), so the range has to be measured with real photos; the toolkit then freezes it in the .rknn '
            'file and the NPU never adjusts it.')
    f.text(14, 22, '1  The same real values on three rulers: INT8 gives every tensor a ruler of only 256 ticks (−128 … 127)', 14, INK, 700)
    f.text(14, 44, 'Orange = the values one tensor really produces (schematic): mostly small, a few strong ones near +5. Only the ruler changes.',
           12.5, MUTED)
    PW, PH, Y0, RW = 322, 350, 56, 210
    BASE, HH = 176, 100

    def poly(f, rx0, ppu, rlo, u0, u1, fill, stroke, base, n=60):
        pts = []
        for i in range(n + 1):
            u = u0 + (u1 - u0) * i / n
            pts.append((rx0 + (LO + (HI - LO) * u - rlo) * ppu, base - HH * dens(u)))
        d = 'M%.1f %.1f ' % (pts[0][0], base) + ' '.join('L%.1f %.1f' % p for p in pts) + ' L%.1f %.1f Z' % (pts[-1][0], base)
        f.add('<path d="%s" fill="%s" stroke="%s" stroke-width="1.2" stroke-linejoin="round"/>' % (d, fill, stroke))

    cases = (
        ('A', 'Ruler too long (a guess)', '✗ ticks are too coarse', VERM, -40.0, 40.0,
         ['Data fills only ≈ 29 of the 256 ticks.', 'Close values share a tick: small differences',
          'are rounded away. Example (L05 class head,', 'ruler ±200): scores 25–50 % get ≤ 2 ticks',
          '(tick 1.57) instead of 9 ticks.']),
        ('B', 'Ruler too short (few photos)', '✗ strong values are cut off', VERM, -3.0, 4.0,
         ['Finest ticks (0.027), but the ruler is short.', 'Above +4.0 everything becomes 127, below',
          '−3.0 everything becomes −128. The strong', 'hump near +5 is flattened like a clipped',
          'audio wave: weak or missed detections.']),
        ('C', 'Ruler fitted by calibration', '✓ every tick is useful', GREEN, LO, HI,
         ['Ruler = min … max measured on the photos.', 'All 256 ticks sit where the values really are:',
          'tick 0.035, nothing is cut off.', 'Price: the photos must look like the real',
          'scenes, or the ruler turns into A or B.']),
    )
    for k, (letter, title, verdict, col, rlo, rhi, lines) in enumerate(cases):
        px = 8 + k * (PW + 17)
        f.rect(px, Y0, PW, PH, col, LIGHT[col], 10, 2)
        f.badge(px + 22, Y0 + 24, letter, col)
        f.text(px + 42, Y0 + 29, title, 14, INK, 700)
        f.text(px + 14, Y0 + 52, verdict, 13, col, 700)
        rx0, ry, base = px + (PW - RW) / 2, Y0 + 188, Y0 + BASE
        ppu = RW / (rhi - rlo)
        step = (rhi - rlo) / 255
        # histogram
        if letter == 'B':
            u_in0, u_in1 = (rlo - LO) / (HI - LO), (rhi - LO) / (HI - LO)
            poly(f, rx0, ppu, rlo, 0, u_in0, CUT_FILL, VERM, base)
            poly(f, rx0, ppu, rlo, u_in1, 1, CUT_FILL, VERM, base)
            poly(f, rx0, ppu, rlo, u_in0, u_in1, DATA_FILL, BROWN, base)
            f.text(rx0 + RW + 22, base - 62, 'cut → 127', 11.5, VERM, 700, 'middle', halo=True)
        else:
            poly(f, rx0, ppu, rlo, 0, 1, DATA_FILL, BROWN, base)
        # ruler: 32 blocks of 8 ticks
        bw = RW / 32
        x_a, x_b = rx0 + (LO - rlo) * ppu, rx0 + (HI - rlo) * ppu
        for i in range(32):
            used = letter != 'A' or (rx0 + (i + 1) * bw > x_a and rx0 + i * bw < x_b)
            f.rect(rx0 + i * bw, ry, bw, 16, '#94a3b8', TICK_ON if used else TICK_OFF, 0, 0.8)
        f.rect(rx0, ry, RW, 16, SLATE, 'none', 3, 2)
        for x in (rx0, rx0 + RW):
            f.line(x, ry, x, base - HH - 8, SLATE, 1.5, '4 3')
        if letter == 'A':
            f.text((x_a + x_b) / 2, base - HH - 12, 'all the data', 12, BROWN, 700, 'middle')
        f.text(rx0, ry + 34, ('%+g' % rlo).replace('-', '−'), 13, INK, 700, 'middle')
        f.text(rx0 + RW, ry + 34, ('%+g' % rhi).replace('-', '−'), 13, INK, 700, 'middle')
        f.text(px + PW / 2, ry + 34, 'tick = %.3g' % step, 12, MUTED, 400, 'middle')
        f.text(rx0, ry + 50, 'int8 −128', 11.5, MUTED, 400, 'middle')
        f.text(rx0 + RW, ry + 50, 'int8 127', 11.5, MUTED, 400, 'middle')
        ey = Y0 + 254
        f.rect(px + 8, ey, PW - 16, 90, col, WHITE, 8, 1.2)
        for j, ln in enumerate(lines):
            f._fit(ln, 12.5, PW - 36)
            f.text(px + 18, ey + 19 + j * 16.5, ln, 12.5, INK)

    # 2: why photos
    Y2 = Y0 + PH + 22
    f.text(14, Y2, '2  Why real photos are needed: every tensor needs its own ruler, and only real data shows its range', 14, INK, 700)
    PY, PH2 = Y2 + 10, 278
    f.rect(8, PY, 484, PH2, SLATE, '#f8fafc', 10, 1.5)
    f.rect(508, PY, 484, PH2, SLATE, '#f8fafc', 10, 1.5)
    f.text(22, PY + 26, 'Measured on the board (L05 rknn_info): 5 tensors, 5 rulers', 13.5, INK, 700)
    rows = (('yolov5s_relu output (sigmoid inside)', -128, 0.003922), ('yolov5s_demo150 output (raw logits)', 83, 0.093136),
            ('yolov8n class head 80×80', 117, 0.127868), ('yolov8n box head 80×80', -58, 0.117659), ('resnet18 output (1000 classes)', -70, 0.118524))
    AX0, PPU = 24, 4.9
    xz = AX0 + 32 * PPU
    for i, (name, zp, sc) in enumerate(rows):
        y = PY + 52 + i * 38
        lo, hi = (-128 - zp) * sc, (127 - zp) * sc
        f.text(24, y, name, 12.5, INK, 700)
        f.line(xz, y + 6, xz, y + 23, MUTED, 1, '3 3')
        f.rect(AX0 + (lo + 32) * PPU, y + 6, max((hi - lo) * PPU, 2), 14, SLATE, TICK_ON, 3, 1.5)
        f.text(312, y + 17, ('%+.3g … %+.3g · tick %.3g' % (lo, hi, sc)).replace('-', '−').replace('+0 ', '0 '), 11.5, MUTED)
    f.text(xz, PY + 44, '0', 11.5, MUTED, 400, 'middle')
    f.text(22, PY + PH2 - 28, 'One shared ruler (−32 … +24, tick 0.22) would give the', 12.5, VERM, 700)
    f.text(22, PY + PH2 - 11, '0 … 1 output only ≈ 5 ticks. Each tensor gets its own.', 12.5, VERM, 700)

    f.text(522, PY + 26, 'What the photos do', 13.5, INK, 700)
    bx, bw2 = 522, 340
    steps = (('Feed ~20 photos', ['they should look like what the board will see'], BROWN, LIGHT[BROWN]),
             ('Run the float model', ['record min … max of every tensor'], PURPLE, WHITE),
             ('Choose each ruler', ['scale = (max − min) / 255, plus the zero point'], PURPLE, WHITE),
             ('Frozen in the .rknn file', ['the NPU never adjusts it at run time'], BROWN, LIGHT[BROWN]))
    for i, (t, ls, c, fl) in enumerate(steps):
        y = PY + 38 + i * 54
        f.box(bx, y, bw2, 44, t, ls, c, fl)
        if i:
            f.arrow([(bx + bw2 / 2, y - 11), (bx + bw2 / 2, y)], 'thin')
    ytop, ybot = PY + 38 + 22, PY + 38 + 3 * 54 + 22
    f.arrow([(bx + bw2, ybot), (bx + bw2 + 20, ybot), (bx + bw2 + 20, ytop), (bx + bw2, ytop)], 'hw')
    for j, ln in enumerate(('only offline:', 'test accuracy,', 'change photos,', 'rebuild')):
        f.text(bx + bw2 + 30, PY + 118 + j * 16, ln, 12, MUTED, 700)
    f.text(bx, PY + PH2 - 11, 'No feedback on the board: a wrong ruler stays wrong until you rebuild.', 12.5, VERM, 700)
    f.legend(14, PY + PH2 + 18, [('fill', DATA_FILL, 'real values (schematic)'), ('fill', CUT_FILL, 'values cut off by the ruler'),
                                 ('fill', TICK_ON, 'int8 tick in use'), ('fill', TICK_OFF, 'unused tick')])
    return f.html()


FIGURE = figure()
FIGURE_WHY = figure_why()


LAB = dict(
    num=6, file='L06_convert.html', title='Model conversion on WSL: ONNX → quantized RKNN for this runtime',
    zh='模型转换：在 WSL 上把 ONNX 量化为与板端运行库匹配的 RKNN',
    goal=P('Convert an ONNX detector into an INT8 <code>.rknn</code> that the board\'s librknnrt 1.5.0 accepts, and understand every argument: '
           'target platform, mean/std, calibration images, quantization, export. Prove the version rule with the file header.'),
    outline=['rknn-toolkit2 workflow: <code>config → load_onnx → build(quantize) → export_rknn</code>',
             'mean_values / std_values: normalization moved into the model',
             'Calibration 校准 data: what INT8 quantization learns from 20 photos',
             'Toolkit 1.5.0 vs 1.5.2: format v4 vs v6',
             'Reading the build warnings'],
    background=(
        P('<b>The soul of calibration</b>: INT8 stores every tensor on a ruler with only 256 ticks. Calibration decides, for each tensor, where that ruler starts and how long it is. '
          'The right length is known only after the float model has seen real pictures, because the values between layers depend on the picture.'),
        '<span id="ruler"></span>',
        READ('Top: the same real values on three rulers (too long, too short, fitted). Bottom: why real photos are needed, and why the ruler is frozen afterwards.'),
        FIGURE_WHY,
        READ('Next, the order of the calls (lower priority). Left: the four calls of <code>host/convert.py</code>. Right: what <code>build()</code> does with the calibration photos.'),
        FIGURE,
        P('<b>mean/std</b>: the network was trained on pixels / 255. Putting <code>std=255</code> into the config makes the NPU do that division, so the app can pass raw uint8 RGB. '
          'The model\'s input becomes NHWC uint8 for the API, which is why <code>rknn_info</code> shows <code>fmt=NHWC type=INT8 zp=−128</code>.'),
        BOX('tip', 'Worked example: what mean and std do to one pixel',
            P('<code>rknn.config(mean_values=[[0,0,0]], std_values=[[255,255,255]], …)</code> gives the model one rule for the input, per channel (R, G, B): '
              '<code>input = (pixel − mean) / std</code>. Here: <code>(pixel − 0) / 255</code>, which turns a raw uint8 pixel 0…255 into the 0…1 range the network was trained on.')
            + TABLE(['raw pixel (uint8)', '(pixel − 0) / 255', 'int8 value the NPU receives'],
                    [['0', '0.000', '−128'], ['128', '0.502', '0'], ['200', '0.784', '72'], ['255', '1.000', '127']])
            + UL(['One value per channel: a model trained with ImageNet normalization would use e.g. <code>mean=[[123.675, 116.28, 103.53]]</code> and '
                  '<code>std=[[58.395, 57.12, 57.375]]</code>. Copy the numbers the model was trained with.',
                  'The division is not a separate float step on the board: <code>rknn_info</code> shows the input as <code>zp=−128, scale=0.003922</code> (= 1/255), '
                  'so the int8 value is simply <code>pixel − 128</code>. (Derived from the tensor attributes, not traced inside the runtime.)',
                  'Wrong settings do not give an error, only bad results: with <code>std=[[1,1,1]]</code> the network sees 200 instead of 0.784 (interview question below).'])),
        BOX('tip', 'Why calibration photos matter',
            P('INT8 needs a value range for every tensor. Too few or unrepresentative photos → ranges too narrow (values clip) or too wide (steps too coarse) → lower accuracy. '
              'The course uses the 20 COCO images from the LubanCat AI archive (<code>example/datasets/COCO/subset</code>); for your own scenes, calibrate with your own frames.')
            + UL(['Toolkit 1.5.0 writes format v4; 1.5.2 and newer write v6, which this board\'s runtime rejects (L00).',
                  '<code>quantized_algorithm="normal"</code> uses the min/max range; the toolkit also offers other algorithms for difficult models.'])),
        KEYWORDS(['<b>quantization</b>: storing tensors as int8 plus a scale and zero point, so the NPU can use fast integer maths.',
                  '<b>calibration</b>: running sample inputs through the float model to measure each tensor\'s value range.',
                  '<b>clipping 截断</b>: a value outside the ruler is forced to the end tick (127 or −128), so its size is lost.',
                  '<b>mean / std</b>: input normalization <code>(pixel − mean) / std</code>, done on the NPU when put into the config.',
                  '<b>target_platform</b>: the chip the file is compiled for (<code>rk3566</code>); a file for another chip does not load.'])),
    steps=(
        STEP(1, 'Build all course models (WSL, about 1 minute)',
             CMD('wsl', '''cd /mnt/d/RockChip/opencv_study/claude_lab
bash host/build_models.sh'''),
             OUT('''app/models/resnet18_rk3566.rknn              RKNN format v4
app/models/yolov5s_demo150_rk3566.rknn       RKNN format v4
app/models/yolov5s_relu_rk3566_i8.rknn       RKNN format v4
app/models/yolov8n_cut_rk3566_i8.rknn        RKNN format v4''', 'Expected output (last lines)'),
             P('It extracts <code>yolov5s_relu.onnx</code> from the local rknn-toolkit2-1.5.2 tarball (Rockchip\'s YOLOv5s export: ReLU instead of SiLU, which quantizes better), '
               'exports YOLOv8n with ultralytics (L08), converts both with toolkit 1.5.0 and copies the vendor 1.5.0 demo model.')),
        STEP(2, 'Convert one model by hand and read the log',
             CMD('wsl', '''~/claude_lab_venvs/rknn150/bin/python host/convert.py host/models/yolov5s_relu.onnx --out app/models/yolov5s_relu_rk3566_i8.rknn'''),
             REF('L06_convert.txt', 'convert.py', title='Expected output (WSL)', drop=r'^\$|od -An|toolkit 1\.5|vendor'),
             P('The four warnings say the same thing: the API now takes and returns <b>int8</b>. Python\'s RKNNLite converts outputs back to float for you; '
               'C code chooses with <code>want_float</code> (L05).')),
        STEP(3, 'Prove the version rule',
             CMD('wsl', '''for f in app/models/*.rknn; do echo "$f v$(od -An -tu4 -j8 -N4 $f)"; done'''),
             REF('L06_convert.txt', 'od -An', title='Versions found (WSL)'),
             P('On the board a v6 file fails exactly like this:'),
             REF('L06_convert.txt', 'RKNNLite()', title='v6 model on the board (librknnrt 1.5.0)', info=True)),
        STEP(4, 'Deploy and check that the board likes the result',
             CMD('wsl', 'bash host/deploy.sh'),
             CMD('board', '''cd ~/claude-lab/app
./build/rknn_info models/yolov5s_relu_rk3566_i8.rknn 10 | head -4'''),
             OUT(ref('L05_rknn_info.txt', 'yolov5s_relu', head=4)))),
    tips=['Use the toolkit that matches the board runtime: 1.5.0 here. Newer toolkits write v6 even when they would accept older ops.',
          'Toolkit 1.5.x needs Python 3.6/3.8/3.10 wheels; WSL\'s Python 3.8 fits. The venv pins NumPy 1.19.5 / ONNX 1.10 / onnxruntime 1.10 from the 1.5.0 requirements; torch/TensorFlow are only needed for PyTorch/TF models.',
          '<code>target_platform</code> must be <code>rk3566</code> (shared with rk3568). A model built for rk3588 fails on this board.',
          '<code>quantized_algorithm="normal"</code> (min/max) is the default. <code>"mmse"</code> can help accuracy but takes much longer.',
          'Keep the ONNX and the exact conversion command next to every .rknn — you will need them when accuracy questions come.',
          'The toolkit can also simulate on the PC (<code>init_runtime()</code> without a target) and do <code>accuracy_analysis</code> layer by layer; useful when an INT8 model disagrees with the float one.'],
    questions=[
        ('What happens if you convert with <code>std_values=[[1,1,1]]</code> but the app passes raw 0–255 pixels?',
         P('The network sees values 255× too large; detections collapse or explode. Either normalize in the app or in the config — never both, never neither.')),
        ('Why does INT8 need calibration images but FP16 (<code>--quant fp</code>) does not?',
         P('FP16 keeps a floating-point range per value. INT8 has one scale/zero point per tensor; the toolkit has to observe real data to choose them.')),
        ('Your model works on the PC simulator but fails on the board with <code>Invalid RKNN model version 6</code>. Fix?',
         P('Convert with toolkit 1.5.0 (format v4) for this board, or upgrade the board\'s librknnrt to ≥ the toolkit version (and check driver compatibility).')),
        ('Why does Rockchip ship a YOLOv5s with ReLU activations?',
         P('SiLU (x·sigmoid(x)) is costlier on the NPU and its output range quantizes less cleanly; ReLU is fast and INT8-friendly at a small accuracy cost.'))],
    interview=[
        ('Walk me through deploying a PyTorch detector to a Rockchip NPU.',
         P('Export to ONNX (static shape, supported opset), optionally cut post-processing that quantizes badly, convert with rknn-toolkit2 for the exact target and '
           'a runtime-compatible version, quantize with representative calibration images, check accuracy (simulator/accuracy_analysis, then on-board on known images), '
           'implement the matching decoder on the board, measure.')),
        ('What are the typical causes of an accuracy drop after INT8 conversion?',
         P('Unrepresentative calibration data, tensors that mix very different value ranges (e.g. concatenated boxes and scores), activations with long tails, '
           'and preprocessing mismatches (colour order, normalization) — the last one is the most common.'))],
    files=['<code>host/convert.py</code> · <code>host/build_models.sh</code> · <code>host/calib/</code> (20 COCO photos) · <code>host/models/</code> (ONNX sources)'],
    done=['<code>build_models.sh</code> runs and every model reports v4',
          'You can explain each argument of <code>rknn.config</code> and <code>rknn.build</code>',
          'You can tell from the header and from the board log why a model is rejected'],
)
