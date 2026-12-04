from lib import *
import re


def _shot(name, head, body, half=False):
    """One saved picture with a caption: file · size, then the call that made its pixels.
    half=True shows a 320-px picture at half the width of the 640-px ones, so the sizes compare."""
    cap = f'<b>{name}</b> · {head}<br>{body}'
    alt = E(re.sub(r'<[^>]+>', '', cap.replace('<br>', ': ')))
    w = ' style="width:50%"' if half else ' style="width:100%"'
    return f'<figure><img src="samples/images/l01_{name}" alt="{alt}"{w}><figcaption>{cap}</figcaption></figure>'


def _scene(f, x, y, w, h, r):
    """A small 'photo': sky, ground and a round object (to show stretching)."""
    f.rect(x, y, w, h, GREY, '#dbeefa', 2, 1.2)
    f.rect(x, y + h * 0.7, w, h * 0.3, GREY, '#ece4cf', 0, 0)
    f.add(f'<circle cx="{x + w / 2:g}" cy="{y + h * 0.55:g}" r="{r:g}" fill="#fbd38d" stroke="{BROWN}" stroke-width="1.5"/>')


def figure():
    f = Fig('l01', 528, 'From a photo to the NPU input and back: letterbox',
            'A 1920 by 1080 BGR photo is resized by 0.333 to 640 by 360 (1), padded with gray 114 bars of 140 rows to 640 by 640 (2), '
            'converted from BGR to RGB (3) and run on the NPU, which gives boxes on the 640 by 640 input (4). Unletterbox maps them '
            'back to the photo (5), where the box is drawn around the same object. Why 640 by 640: the .rknn model has a fixed 640 by 640 input, set when it was exported, '
            'so every frame must become exactly that size. A plain resize to a square would stretch objects; letterbox keeps their shape.')
    xs = [10, 216, 422, 628, 834]
    W, Y, H = 156, 14, 236
    cards = [('photo (BGR)', ['cv2.imread → ndarray', 'shape (1080, 1920, 3)', 'uint8 · order B, G, R']),
             ('resized', ['scale = 0.333', '= min(640/W, 640/H)', '→ 640 × 360']),
             ('letterboxed', ['gray (114) bars', '140 rows top + bottom', '→ 640 × 640']),
             ('RGB order', ['cvtColor BGR2RGB', 'the model was', 'converted for RGB']),
             ('NPU output', ['boxes on the 640 × 640', 'input: x′, y′', '(after decode, L07)'])]
    for x, (t, lines) in zip(xs, cards):
        f.rect(x, Y, W, H, BLUE, WHITE, 9, 2)
        f.text(x + W / 2, Y + 24, t, 14, INK, 700, 'middle')
        for i, ln in enumerate(lines):
            f._fit(ln, 12.5, W - 16)
            f.text(x + W / 2, Y + 168 + i * 18, ln, 12.5, MUTED, 400, 'middle')
    # 1 photo 16:9
    _scene(f, xs[0] + 8, 52, 140, 79, 20)
    f.text(xs[0] + 78, 150, '1920 × 1080', 11.5, MUTED, 400, 'middle', mono=True)
    # box from step 5: the card-5 box with the bar removed and the scale undone (90 px card-5 width = 140 px photo width)
    k = 140 / 90
    bx, by = xs[0] + 8 + 29 * k, 52 + (33 - 19.7) * k
    f.rect(bx, by, 32 * k, 32 * k, ORANGE, 'none', 1, 2.5)
    f.badge(bx + 32 * k, by, 5)
    f._fit('5: box drawn here', 12.5, W - 16, True)
    f.text(xs[0] + W / 2, Y + 168 + 3 * 18, '5: box drawn here', 12.5, BLACK, 700, 'middle')
    # 2 resized
    _scene(f, xs[1] + 31, 65, 94, 53, 13)
    f.text(xs[1] + 78, 150, '640 × 360', 11.5, MUTED, 400, 'middle', mono=True)
    # 3 letterboxed square, 140/640 of the height gray on each side
    sx, sy = xs[2] + 33, 46
    f.rect(sx, sy, 90, 90, GREY, '#727272', 0, 1.2)
    _scene(f, sx, sy + 19.7, 90, 50.6, 12.6)
    f.text(xs[2] + 78, 150, '640 × 640', 11.5, MUTED, 400, 'middle', mono=True)
    f._fit("= the model's input", 12.5, W - 16, True)
    f.text(xs[2] + W / 2, Y + 168 + 3 * 18, "= the model's input", 12.5, BROWN, 700, 'middle')
    # 4 channel swap
    cx = xs[3] + 28
    for i, ch in enumerate('BGR'):
        f.rect(cx + i * 36, 56, 30, 24, SLATE, '#eef2f7', 4, 1.5)
        f.text(cx + i * 36 + 15, 73, ch, 13, INK, 700, 'middle')
    for i, ch in enumerate('RGB'):
        f.rect(cx + i * 36, 110, 30, 24, BLUE, '#e0f0fa', 4, 1.5)
        f.text(cx + i * 36 + 15, 127, ch, 13, INK, 700, 'middle')
    for a, b in ((0, 2), (1, 1), (2, 0)):
        f.arrow([(cx + a * 36 + 15, 82), (cx + b * 36 + 15, 108)], 'thin')
    # 5 output with a box
    sx = xs[4] + 33
    f.rect(sx, sy, 90, 90, GREY, '#727272', 0, 1.2)
    _scene(f, sx, sy + 19.7, 90, 50.6, 12.6)
    f.rect(sx + 29, sy + 33, 32, 32, ORANGE, 'none', 1, 2.5)
    f.text(xs[4] + 78, 150, '(x1′, y1′, x2′, y2′)', 11.5, MUTED, 400, 'middle', mono=True)
    for i, lab in enumerate(['resize', 'pad', 'RGB', 'NPU']):
        f.arrow([(xs[i] + W, 110), (xs[i + 1], 110)], 'data', n=i + 1, label=lab)
    f.arrow([(912, Y + H), (912, 282), (88, 282), (88, Y + H)], 'ret', n=5, at=(500, 282))
    f.text(500, 308, 'unletterbox: x = (x′ − pad_x) / scale,  y = (y′ − pad_y) / scale,  then clip to the photo',
           13, BLACK, 700, 'middle')
    # why 640 x 640: the model, not the photo, sets the size
    f.line(10, 330, 990, 330, '#e2e8f0', 1.5, '3 4')
    f.text(14, 381, 'Why 640 × 640?', 14, INK, 700)
    f.box(170, 342, 820, 72, 'The .rknn model has a fixed input: 640 × 640 × 3 (RGB, uint8)',
          ['fixed when the model was exported (ONNX input [1, 3, 640, 640]); the NPU runs this one shape only',
           'so every frame must become exactly 640 × 640 (steps 1 and 2); a model exported at 640 × 384 would need 640 × 384'],
          BROWN, LIGHT[BROWN], sw=2.5, tcolor=BROWN)
    # why letterbox
    D = 82
    f.text(14, 382 + D, 'Why letterbox?', 14, INK, 700)
    f.rect(170, 344 + D, 80, 80, GREY, '#dbeefa', 2, 1.2)
    f.rect(170, 400 + D, 80, 24, GREY, '#ece4cf', 0, 0)
    f.add(f'<ellipse cx="210" cy="{388 + D}" rx="11" ry="20" fill="#fbd38d" stroke="{BROWN}" stroke-width="1.5"/>')
    f.text(264, 374 + D, 'plain resize 1920 × 1080 → 640 × 640', 12.5, INK, 700)
    f.text(264, 393 + D, '✗ objects get thin, confidence drops', 12.5, VERM, 700)
    f.rect(600, 344 + D, 80, 80, GREY, '#727272', 0, 1.2)
    _scene(f, 600, 361.5 + D, 80, 45, 11)
    f.text(694, 374 + D, 'letterbox: one scale, pad the rest', 12.5, INK, 700)
    f.text(694, 393 + D, '✓ shapes kept, two gray bars', 12.5, BOARD, 700)
    return f.html()


FIGURE = figure()


def flow():
    """Which array each saved picture comes from in image_basics.py (data flow, not script order)."""
    f = Fig('l01-flow', 492, 'image_basics.py: where each picture comes from',
            'img, read from bus.jpg, is the source of six arrays: rgb (cvtColor BGR2RGB, not saved), small (resize 320 by 320, resized.jpg), '
            'stretched (resize 640 by 360, stretched.jpg), gray (cvtColor BGR2GRAY, gray.png), roi (a NumPy slice, roi.jpg) and drawn '
            '(copy, then rectangle and putText, drawn.jpg). Only two pictures come from another array: letterbox.jpg is made from stretched by letterbox(), '
            'and edges.png is made from gray by GaussianBlur, whose result is not saved, then Canny.')
    X2, X3, X4, BW, BH = 350, 640, 840, 150, 64
    rows = [14 + i * 72 for i in range(6)]
    f.box(10, rows[0], 140, rows[5] + BH - rows[0], 'img', ['cv2.imread', '(bus.jpg)', '640 × 640 × 3', 'BGR, uint8', '',
                                                            'six arrays', 'come straight', 'from img'],
          BROWN, LIGHT[BROWN], mono=True, center=True, sw=3, tsize=16)

    def arr(x, y, name, lines, saved=True):
        f.box(x, y, BW, BH, name, lines, BROWN, LIGHT[BROWN] if saved else WHITE, mono=True, sw=2 if saved else 1.8,
              dash=None if saved else '6 4')

    def link(x0, x1, y, label):
        f.arrow([(x0, y + BH / 2), (x1, y + BH / 2)], 'call', label=label)

    calls = ['cvtColor BGR2RGB', 'resize (320, 320)', 'resize (640, 360)', 'cvtColor BGR2GRAY', 'slice [160:480, 160:480]', 'copy()']
    for y, lab in zip(rows, calls):
        link(150, X2, y, lab)
    y0, y1, y2, y3, y4, y5 = rows
    arr(X2, y0, 'rgb', ['not saved', '640 × 640 × 3, RGB'], saved=False)
    f.text(X3, y0 + 36, 'only printed: pixel (100, 200) = [20, 40, 38]', 12, MUTED)
    arr(X2, y1, 'small', ['→ resized.jpg', '320 × 320'])
    arr(X2, y2, 'stretched', ['→ stretched.jpg', '640 × 360'])
    link(X2 + BW, X3, y2, 'letterbox()')
    arr(X3, y2, 'boxed', ['→ letterbox.jpg', '640 × 640'])
    arr(X2, y3, 'gray', ['→ gray.png', '640 × 640, 1 channel'])
    link(X2 + BW, X3, y3, 'GaussianBlur 5×5')
    arr(X3, y3, '(blurred)', ['not saved', '640 × 640, 1 channel'], saved=False)
    link(X3 + BW, X4, y3, 'Canny')
    arr(X4, y3, 'edges', ['→ edges.png', '0 or 255 only'])
    arr(X2, y4, 'roi', ['→ roi.jpg', '320 × 320'])
    f.text(X3, y4 + 28, 'a view: it shares img\'s memory,', 12, MUTED)
    f.text(X3, y4 + 46, 'no pixels are copied (not OpenCV)', 12, MUTED)
    arr(X2, y5, 'drawn', ['→ drawn.jpg', '640 × 640'])
    f.text(X3, y5 + 28, 'cv2.rectangle + cv2.putText draw on', 12, MUTED)
    f.text(X3, y5 + 46, 'this copy in place; img stays clean', 12, MUTED)
    # legend
    ly = 470
    f.rect(10, ly - 8, 22, 16, BROWN, LIGHT[BROWN], 4, 2)
    f.text(40, ly + 4.5, 'array saved by cv2.imwrite', 12, MUTED)
    f.rect(240, ly - 8, 22, 16, BROWN, WHITE, 4, 1.8, '6 4')
    f.text(270, ly + 4.5, 'array in memory only, not saved', 12, MUTED)
    f.arrow([(500, ly), (534, ly)], 'call')
    f.text(542, ly + 4.5, 'the call that makes the next array from this one', 12, MUTED)
    return f.html()


FLOW = flow()


LAB = dict(
    num=1, file='L01_images.html', title='OpenCV images: arrays, colour order, resize and letterbox',
    zh='OpenCV 图像基础：数组、BGR、缩放与 letterbox 预处理',
    goal=P('Read an image with OpenCV and explain every number in <code>shape</code>, <code>dtype</code> and a pixel value. '
           'Then build the exact preprocessing a YOLO model needs on this board — <b>letterbox</b> 等比缩放加灰边 to 640×640, BGR→RGB — '
           'and map a box from the model back to the original picture.'),
    outline=['An image is a NumPy array: (height, width, channels), uint8',
             'BGR vs RGB, and why the NPU model wants RGB',
             'resize (dsize is width, height) vs letterbox',
             'Mapping boxes back: subtract the padding, divide by the scale, clip',
             'Grayscale, blur, Canny, ROI slicing, drawing'],
    background=(
        READ('The numbers 1 to 5 are the order: 1 to 4 prepare the network input, 5 maps the boxes back to the original photo.'),
        FIGURE,
        BOX('tip', 'Why letterbox and not a plain resize?',
            P('Stretching a 16:9 frame into a square makes people thin and cars short (bottom of the figure). The network was trained on '
              'undistorted objects, so stretched input lowers the confidence. Letterbox keeps the shape and pays with a few gray rows.')
            + UL(['Python: <code>letterbox()</code> and <code>unletterbox()</code> in <code>py/common.py</code>, used by every detector in this course.',
                  'C++: the same arithmetic inside <code>RknnYolo::detect()</code> in <code>cpp/src/rknn_yolo.hpp</code> (L12).',
                  'Forget number 5 and the boxes are drawn in the wrong place: shifted by the bar and scaled by 1/0.333.'])),
        KEYWORDS(['<b>ndarray</b>: NumPy\'s N-dimensional array; an OpenCV image is an ndarray of shape (height, width, channels), type uint8.',
                  '<b>BGR</b>: OpenCV\'s channel order (blue first). The models in this course and Qt expect <b>RGB</b>.',
                  '<b>letterbox</b>: resize with the aspect ratio kept, then pad to the network\'s square input; gray 114 is the value YOLO training uses.',
                  '<b>unletterbox</b>: the inverse for boxes: subtract the padding, divide by the scale, clip to the image.'])),
    steps=(
        STEP(1, 'Run the image tour',
             CMD('board', '''cd ~/claude-lab/app
python3 py/image_basics.py assets/bus.jpg --out results/l01'''),
             REF('L01_image_basics.txt', 'image_basics'),
             P('Read it line by line: shape is (rows, cols, channels); the pixel at row 100, column 200 reverses its three numbers after BGR→RGB; '
               '<code>cv2.resize(img, (320, ...))</code> takes <b>(width, height)</b> while <code>shape</code> reports <b>(height, width)</b>.'),
             BOX('note', 'Every OpenCV call in <code>image_basics.py</code>, in script order',
                 TABLE(['OpenCV call (argument names)', 'What it does here', 'Watch out (checked on the board, OpenCV 4.2.0)'], [
                     ['<code>cv2.imread(filename)</code>',
                      'Reads <code>assets/bus.jpg</code> and decodes it into a NumPy array: BGR, uint8, shape (640, 640, 3).',
                      'A wrong path returns <code>None</code>, no exception. The default flag <code>IMREAD_COLOR</code> always gives 3 channels, even for a gray PNG.'],
                     ['<code>cv2.cvtColor(src, code)</code><br>code = <code>cv2.COLOR_BGR2RGB</code>',
                      'Returns a <b>new</b> array with channels 0 and 2 swapped: pixel (100, 200) [38, 40, 20] → [20, 40, 38].',
                      'The model wants RGB, but OpenCV reads, draws and writes BGR. Convert only the copy that goes to the NPU.'],
                     ['<code>cv2.resize(src, dsize)</code>',
                      'Scales to <code>dsize</code> = <b>(width, height)</b>: (320, 320) here, then (640, 360). Default interpolation 插值: <code>INTER_LINEAR</code>.',
                      'It does not keep the aspect ratio for you: the script computes the height itself. <code>(640, 360)</code> stretches this square photo on purpose.'],
                     ['<code>cv2.imwrite(filename, img)</code><br>(inside <code>save</code>)',
                      'Encodes by the file extension (.jpg lossy 有损, .png lossless) and writes the file.',
                      'Returns <code>False</code> if the folder does not exist; that is why <code>save</code> prints "could not write". An unknown extension (.xyz) raises <code>cv2.error</code>.'],
                     ['<code>cv2.copyMakeBorder(src, top, bottom, left, right, borderType, value)</code><br>(inside <code>letterbox()</code>, <code>py/common.py</code>)',
                      'Adds rows and columns around the image: here 140 rows of gray (114, 114, 114) on top and bottom → 640 × 640, with <code>cv2.BORDER_CONSTANT</code>.',
                      'One call instead of <code>np.full</code> + copy; part of the 14 ms → 2 ms speed-up in the Tips.'],
                     ['<code>cv2.cvtColor(src, code)</code><br>code = <code>cv2.COLOR_BGR2GRAY</code>',
                      'One channel: gray = 0.299 R + 0.587 G + 0.114 B. Shape (640, 640), no third number.',
                      'Pixel (100, 200): 0.299×20 + 0.587×40 + 0.114×38 = 34, the same value OpenCV gives.'],
                     ['<code>cv2.GaussianBlur(src, ksize, sigmaX)</code>',
                      'Smooths each pixel with its 5 × 5 neighbours, weights 1, 4, 6, 4, 1 (÷ 16) in each direction. <code>sigmaX = 0</code>: computed from the size.',
                      'ksize must be odd: (4, 4) raises <code>cv2.error</code>. Blurring first removes noise: 34715 edge pixels with it, 68132 without.'],
                     ['<code>cv2.Canny(image, threshold1, threshold2)</code>',
                      'Edge detector 边缘检测 with thresholds 60 and 140. Output: uint8, same size, only 0 or 255.',
                      'Gradient above 140 = edge; 60 to 140 = edge only if connected to a strong edge (hysteresis 滞后阈值); below 60 = dropped.'],
                     ['<code>cv2.countNonZero(src)</code>',
                      'Counts the pixels that are not 0: 34715 edge pixels.',
                      'Single-channel images only; a BGR image raises <code>cv2.error</code>.'],
                     ['<code>cv2.rectangle(img, pt1, pt2, color, thickness)</code>',
                      'Draws a box from top-left (100, 130) to bottom-right (550, 460). Points are <b>(x, y)</b>; colour (0, 255, 0) is BGR green; line 2 px. Thickness −1 fills the box.',
                      'Draws <b>in place</b> 原地: it changes the array you pass. That is why the script draws on <code>img.copy()</code>.'],
                     ['<code>cv2.putText(img, text, org, fontFace, fontScale, color, thickness, lineType)</code>',
                      'Draws "bus?" in place. <code>org</code> (100, 120) is the <b>bottom-left</b> of the text, its baseline 基线, so the text sits just above the box. '
                      'Font <code>FONT_HERSHEY_SIMPLEX</code>, scale 1.0, red (0, 0, 255), 2 px; <code>LINE_AA</code> = anti-aliased 抗锯齿, smooth edges.',
                      'The Hershey fonts are ASCII only: "中" is drawn as "???". <code>cv2.getTextSize</code> measures text first: "bus?" is 75 × 22 px.']])
                 + P('Not OpenCV: <code>img.shape</code>, <code>img.dtype</code>, <code>img[100, 200]</code>, the slice <code>img[h // 4: …]</code> and '
                     '<code>img.copy()</code> are NumPy, because an OpenCV image <b>is</b> a NumPy array.'))),
        STEP(2, 'Look at the seven saved images',
             P('Copy the folder to Windows and open the images.'),
             CMD('wsl', '''cd /mnt/d/RockChip/opencv_study/claude_lab
scp -r cat@192.168.3.45:claude-lab/app/results/l01 my_notes/'''),
             P('<b>Trap:</b> the script order is not the data flow. Six arrays come straight from <code>img</code>; only <code>letterbox.jpg</code> '
               '(from <code>stretched</code>) and <code>edges.png</code> (from <code>gray</code>, through a blur that is not saved) are made from another array.'),
             FLOW,
             P('The pictures below are in script order. <code>cv2.imwrite</code> writes every file (inside <code>save</code>); '
               'each caption names the call that made the pixels.'),
             '<div class="grid">'
             + _shot('resized.jpg', '320 × 320, 3 channels',
                     '<code>cv2.resize(img, (320, 320))</code>: the whole photo, half the width and half the height. The ratio is kept because the script '
                     'computed the height (640 × 320 / 640 = 320). The black side bars were already in the vendor\'s bus.jpg.', half=True)
             + _shot('stretched.jpg', '640 × 360, 3 channels',
                     '<code>cv2.resize(img, (640, 360))</code>: the square photo forced into 16:9, so the people and the bus look short and wide. '
                     'Done on purpose, to act like a 16:9 camera frame for the next picture.')
             + _shot('letterbox.jpg', '640 × 640, 3 channels',
                     '<code>letterbox()</code> → <code>cv2.copyMakeBorder(…, cv2.BORDER_CONSTANT, value=(114, 114, 114))</code>: 140 gray rows on top and bottom. '
                     'Scale is 1.000 (the input is already 640 wide), so no <code>cv2.resize</code> runs. The people look squashed because the input was stretched.jpg.')
             + _shot('gray.png', '640 × 640, 1 channel',
                     '<code>cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)</code>: one brightness number per pixel, 0.299 R + 0.587 G + 0.114 B.')
             + _shot('edges.png', '640 × 640, 1 channel, only 0 or 255',
                     '<code>cv2.GaussianBlur(gray, (5, 5), 0)</code>, then <code>cv2.Canny(…, 60, 140)</code>: white = edge pixel, 34715 of them '
                     '(<code>cv2.countNonZero</code>). The straight vertical lines are the borders of the black side bars.')
             + _shot('roi.jpg', '320 × 320, 3 channels',
                     '<b>No OpenCV call</b>: the NumPy slice <code>img[160:480, 160:480]</code> (rows and columns h/4 to 3h/4) cuts out the centre. '
                     'Only <code>cv2.imwrite</code> is OpenCV here.', half=True)
             + _shot('drawn.jpg', '640 × 640, 3 channels',
                     '<code>img.copy()</code>, then <code>cv2.rectangle(drawn, (100, 130), (550, 460), (0, 255, 0), 2)</code> and '
                     '<code>cv2.putText(drawn, "bus?", (100, 120), …, (0, 0, 255), 2, cv2.LINE_AA)</code>: green box, red text (BGR colours). '
                     'The text\'s bottom-left is (100, 120), just above the box.')
             + '</div>',
             P('In the output, the model box <code>[100, 100, 300, 200]</code> became <code>[100, 0, 300, 60]</code>: y1 = 100 − 140 = −40 lies in the top bar and is '
               '<b>clipped</b> to 0. Boxes that reach into the padding are normal near image borders; always clip after mapping back.')),
        STEP(3, 'Change it yourself',
             UL(['Edit <code>py/image_basics.py</code>: letterbox a <b>portrait</b> image (e.g. <code>cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)</code>) — the bars move to the left and right (<code>pad_x</code> &gt; 0).',
                 'Change the Canny thresholds (60, 140) to (100, 200) and compare the edge pixel count. What the board shows:'
                 + UL(['<code>4 gray ... edges: 25082 edge pixels</code>, down from 34715 (−28%). The separate edge lines drop from 592 to 408.',
                       '<b>Higher thresholds only remove edges.</b> 0 pixels are new: every (100, 200) edge pixel is also a (60, 140) edge pixel. '
                       'A pixel stays only if its gradient 梯度 is above the low threshold and it is connected to a pixel above the high one; higher numbers make both tests harder.',
                       '<b>What goes is weak texture 纹理</b> (the red lines in the picture below are the lines that (100, 200) misses): tree leaves, paving stones, folds in clothes. The middle third (bus, people) keeps 81% of its edge pixels, '
                       'the bottom third (paving) only 66%. Lost pixels have a median gradient of 104, kept ones 226 (OpenCV uses |gx| + |gy| from a 3×3 Sobel filter).',
                       'So higher thresholds give cleaner outlines with less detail; lower thresholds give more detail and more noise.',
                       'The portrait run (first bullet) still prints 34715 and writes the same edges.png: Canny reads <code>gray</code>, which comes from <code>img</code>, '
                       'not from the letterboxed picture (see the figure in step 2).'])
                 + IMG('samples/images/l01_canny_diff.png', 'Red lines = the lines that (100, 200) misses. (60, 140) finds them, (100, 200) does not. '
                       'White lines = found by both settings. There are no lines that only (100, 200) finds.', 360),
                 'Write into <code>roi[:] = 0</code> and save <code>img</code>: the original changes, because a slice is a <b>view</b> 视图, not a copy.']))),
    tips=['<code>cv2.imread</code> returns <code>None</code> (no exception) when the path is wrong — always check.',
          '<code>img[y, x]</code> is row first; OpenCV drawing functions take points as <code>(x, y)</code>.',
          'Colours in drawing calls are BGR: <code>(0, 0, 255)</code> is red.',
          '<code>cv2.cvtColor(img, cv2.COLOR_BGR2RGB)</code> returns a new contiguous array; <code>img[:, :, ::-1]</code> is a strided view that must be copied before it goes to the NPU. '
          'On the board, switching our prepare step from <code>np.full</code> + slice-assign + <code>[:, :, ::-1].copy()</code> to <code>copyMakeBorder</code> + <code>cvtColor</code> cut it from 14 ms to 2 ms per 640×640 frame.',
          'YOLO models in this course were converted for <b>RGB uint8</b> input with mean 0 / std 255 inside the model (L06). Feeding BGR still "works" but lowers scores.'],
    questions=[
        ('<code>img.shape</code> is <code>(1080, 1920, 3)</code>. What is <code>cv2.resize(img, (640, 360)).shape</code>?',
         P('<code>(360, 640, 3)</code> — dsize is (width, height), shape is (height, width, channels).')),
        ('A 1920×1080 frame is letterboxed to 640. What are scale, pad_x and pad_y?',
         P('scale = min(640/1920, 640/1080) = 0.333; new size 640×360; pad_x = 0, pad_y = (640−360)/2 = 140.')),
        ('The model reports a box with x1 = 220 on the 640×640 input of that frame. What is x1 in the original frame?',
         P('(220 − 0) / 0.333 = 660.')),
        ('Why is the padding value 114 and not 0?',
         P('Ultralytics trains with gray 114 padding; using the same value keeps the input distribution close to training. 0 also works but can change scores slightly near the borders.'))],
    interview=[
        ('Walk me through YOLO preprocessing on an embedded board and where the time goes.',
         P('Decode → (optional) scale in hardware → letterbox (resize + border) → colour conversion to RGB → hand uint8 NHWC to the NPU runtime, '
           'which normalizes and re-layouts. On this board our Python prepare step costs ~2 ms for a 640×640 photo and ~10 ms for a 1080p frame; '
           'scaling in the video decoder first (L02) makes it cheaper.')),
        ('How do you map detections back when the input was letterboxed?',
         P('Subtract the padding offsets, divide by the single scale factor, clip to the original width/height. Store (scale, pad_x, pad_y) per frame with the result.'))],
    files=['<code>app/py/image_basics.py</code> · <code>app/py/common.py</code> (<code>letterbox</code>, <code>unletterbox</code>, drawing helpers)'],
    done=['You can predict shape/dtype of each saved image before opening it',
          'You can compute scale and padding for any frame size by hand',
          'You know why the detector converts BGR→RGB and where it maps boxes back'],
)
