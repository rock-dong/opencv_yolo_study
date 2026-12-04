from lib import *


def _lay(f, x, y, w, h, title, lines, kind, **kw):
    """Program / library / hardware box in the colour-blind friendly style: own brightness + a tag on the top border."""
    stroke, fill, tc, lc = LAYER[kind][:4]
    f.box(x, y, w, h, title, lines, stroke, fill, sw=3, tcolor=tc, lcolor=lc, center=True, **kw)
    layer_tag(f, x + w - tag_width(kind) - 8, y - 9.5, kind)


def _result(f, y, title, lines, ok):
    """What was measured at the end of a row: ✓ with a solid border, ✗ with a dashed border."""
    if ok:
        f.box(856, y, 134, 64, title, lines, BOARD, LIGHT[BOARD], sw=3, tsize=13, lsize=11.5, center=True)
    else:
        f.box(856, y, 134, 64, title, lines, VERM, LIGHT[VERM], sw=2.5, dash='7 4', tsize=13, lsize=11.5, center=True)


def _layer_key(f, x, y):
    """Legend items APP / LIB / HW (swatch, tag, name). Returns the x where the next item can start."""
    for kind in ('app', 'lib', 'hw'):
        stroke, fill = LAYER[kind][:2]
        f.rect(x, y - 10, 28, 20, stroke, fill, 4, 3)
        x += 36
        x += layer_tag(f, x, y - 9.5, kind) + 6
        f.text(x, y + 4.5, LAYER[kind][5], 12.5, INK)
        x += tw(LAYER[kind][5], 12.5) + 24
    return x


def _legend(f, x, y):
    x = _layer_key(f, x, y)
    f.legend(x, y, [('arrow', 'data', 'frames'), ('arrow', 'bad', 'fails / never')], gap=22)
    y += 28
    f.rect(14, y - 10, 28, 20, BOARD, LIGHT[BOARD], 4, 3)
    f.text(50, y + 4.5, '✓ solid border: worked here', 12.5, INK)
    f.rect(270, y - 10, 28, 20, VERM, LIGHT[VERM], 4, 2.5, '7 4')
    f.text(306, y + 4.5, '✗ dashed border: fails, or never use', 12.5, INK)


def figure():
    f = Fig('l02', 424, 'Four ways to decode test.mp4 on this board',
            'GStreamer: qtdemux, h264parse with alignment=au and mppvideodec on the VPU. From there an NV12 appsink plus cv2.cvtColor '
            'gives 23 fps at 1080p, 54 at 1280x720 and 140 at 640x360; mppvideodec format=BGR makes '
            'RGA fail on every frame and froze the board once. FFmpeg: cv2.VideoCapture with CAP_FFMPEG uses h264_rkmpp and returns only '
            '38 to 47 of 240 frames; an ffmpeg process with h264_rkmpp, -vsync 0 and a bgr24 pipe gives 26 to 28 fps. '
            'Each box is tagged APP (your program), LIB (library) or HW (hardware); results that worked have a check mark and a solid border, '
            'failures a cross and a dashed border.')
    f.text(150, 24, 'GStreamer  (gst-launch-1.0, or OpenCV CAP_GSTREAMER) — the course default', 13, INK, 700)
    f.text(150, 194, 'FFmpeg', 13, INK, 700)
    f.box(10, 110, 104, 230, 'test.mp4', ['1920 × 1080', 'H.264', '240 frames', '24 fps', '3 IDR frames'], BROWN, LIGHT[BROWN],
          center=True)
    # GStreamer trunk on row B (y 140)
    f.arrow([(114, 140), (150, 140)], 'data')
    _lay(f, 150, 115, 92, 50, 'qtdemux', [], 'lib')
    f.arrow([(242, 140), (272, 140)], 'data')
    _lay(f, 272, 115, 112, 50, 'h264parse', ['alignment=au'], 'lib', lmono=True, lsize=11.5)
    f.arrow([(384, 140), (414, 140)], 'data')
    _lay(f, 414, 115, 126, 50, 'mppvideodec', ['VPU hardware'], 'hw')
    f.arrow([(540, 132), (560, 132), (560, 70), (588, 70)], 'data')
    f.arrow([(540, 140), (588, 140)], 'bad')
    # row A: the course path
    _lay(f, 588, 45, 112, 50, 'NV12 appsink', ['no conversion'], 'lib', lsize=11.5)
    f.arrow([(700, 70), (722, 70)], 'data')
    _lay(f, 722, 45, 112, 50, 'cvtColor', ['CPU, NEON'], 'app', lsize=11.5)
    f.arrow([(834, 70), (856, 70)], 'data')
    _result(f, 38, '✓ 23 fps 1080p', ['54 fps at 1280×720', '140 fps at 640×360'], True)
    # row B
    f.box(588, 115, 246, 50, 'mppvideodec format=BGR', ['RGA converts inside the decoder'], VERM, LIGHT[VERM], center=True,
          dash='6 4', lsize=11.5)
    f.arrow([(834, 140), (856, 140)], 'bad')
    _result(f, 108, '✗ never', ['RGA error per frame', 'froze the board'], False)
    # FFmpeg rows
    f.arrow([(114, 240), (150, 240)], 'data')
    _lay(f, 150, 210, 390, 60, 'cv2.VideoCapture(path)  ·  CAP_FFMPEG', ['Rockchip FFmpeg 4.2.4 picks h264_rkmpp by default'], 'app')
    f.arrow([(540, 240), (856, 240)], 'bad', label='BGR frames … but 4 of every 5 are lost', lpos=(698, 232))
    _result(f, 208, '✗ drops frames', ['only 38–47 of', '240 frames'], False)
    f.arrow([(114, 315), (150, 315)], 'data')
    _lay(f, 150, 288, 390, 56, 'ffmpeg -c:v h264_rkmpp … -vsync 0', ['-f rawvideo -pix_fmt bgr24 pipe:1'], 'lib', mono=True,
         lmono=True, tsize=13, lsize=12)
    f.arrow([(540, 315), (588, 315)], 'data')
    _lay(f, 588, 288, 246, 56, 'Python reads the pipe', ['detect.py --decoder ffmpeg'], 'app', lmono=True, lsize=12)
    f.arrow([(834, 315), (856, 315)], 'data')
    _result(f, 283, '✓ 26–28 fps', ['1080p, fallback', 'path'], True)
    _legend(f, 14, 378)
    return f.html()


def figure_nv12():
    f = Fig('l02b', 284, 'NV12 in memory, as OpenCV gets it from the appsink',
            'A 1920 by 1080 NV12 frame in memory: 1080 rows of 1920 Y bytes (brightness, rows 0 to 1079), then 540 rows of '
            '1920 interleaved U and V bytes (rows 1080 to 1619: 960 by 540 pairs, one pair per 2 by 2 pixel block). '
            'OpenCV 4.2 returns it as one single-channel Mat of shape 1620 by 1920; 1620 counts memory rows, not the picture height. '
            'cv2.cvtColor with COLOR_YUV2BGR_NV12 turns it into a BGR image of shape 1080 by 1920 by 3: 1080 rows again.')
    x0, w, top, k = 110, 250, 40, 0.14
    ymid = top + 1080 * k
    bot = ymid + 540 * k
    cx = x0 + w / 2
    # width: bytes per row
    f.text(cx, 20, '1920 bytes per row', 12.5, INK, 700, 'middle')
    f.line(x0, 30, x0 + w, 30, INK, 1.5)
    for x in (x0, x0 + w):
        f.line(x, 25, x, 35, INK, 1.5)
    # height: rows of each plane
    f.line(96, top, 96, bot, INK, 1.5)
    for y in (top, ymid, bot):
        f.line(91, y, 101, y, INK, 1.5)
    f.text(86, (top + ymid) / 2 + 4.5, '1080 rows', 12.5, INK, 700, 'end')
    f.text(86, (ymid + bot) / 2 + 4.5, '540 rows', 12.5, INK, 700, 'end')
    # the two planes
    f.rect(x0, top, w, ymid - top, SLATE, '#e5e7eb', 2, 1.5)
    f.text(cx, top + 66, 'Y plane: rows 0–1079', 13.5, INK, 700, 'middle')
    f.text(cx, top + 86, '1 byte per pixel: brightness', 12.5, MUTED, 400, 'middle')
    f.text(cx, top + 104, '1920 × 1080 pixels', 12.5, MUTED, 400, 'middle')
    for i in range(w // 10):
        f.rect(x0 + i * 10, ymid, 10, bot - ymid, '#cbd5e1', '#e6f0fb' if i % 2 == 0 else '#fdf0d8', 0, 0.6)
    f.box(x0 + 10, ymid + 6, w - 20, bot - ymid - 12, 'UV plane: rows 1080–1619', ['U V U V …  = 960 × 540 pairs', '1 pair colours a 2 × 2 pixel block'],
          '#cbd5e1', WHITE, center=True, sw=1, tsize=13, lsize=11.5, pad=8)
    # the whole Mat
    f.line(372, top, 380, top, INK, 1.5)
    f.line(380, top, 380, bot, INK, 1.5)
    f.line(372, bot, 380, bot, INK, 1.5)
    f.text(394, 124, 'one Mat, shape (1620, 1920)', 13.5, INK, 700)
    f.text(394, 143, '= (rows, bytes per row), 1 channel', 12.5, MUTED)
    f.text(394, 170, '1620 = 1080 + 540 memory rows,', 12.5, INK, 700)
    f.text(394, 188, 'not the picture height', 12.5, INK, 700)
    f.arrow([(644, 153), (684, 153)], 'call')
    _lay(f, 684, 121, 166, 64, 'cv2.cvtColor(m,', ['COLOR_YUV2BGR_NV12)'], 'app', mono=True, lmono=True, tsize=12.5, lsize=12.5, pad=8)
    f.arrow([(850, 153), (870, 153)], 'data')
    f.box(870, 113, 120, 80, 'BGR image', ['(1080, 1920, 3)', '1080 rows again'], BROWN, LIGHT[BROWN], center=True, lsize=12, pad=8)
    return f.html()


# The 6 result lines of video_bench.py in output order, grouped by type (how the frames reach OpenCV):
# (letter, type name, count, API call, [(line name, decode box, make-BGR box, frame shape)]); a box is (layer, title, line).
_FULL = '(1080, 1920, 3)'
_CVT = ('app', 'cv2.cvtColor', 'NV12 → BGR on the CPU')
_PIPE = ('lib', 'ffmpeg', 'bgr24 bytes into the pipe')
WAYS = [
    ('A', "OpenCV's own FFmpeg", '1 way', 'cv2.VideoCapture(path, cv2.CAP_FFMPEG)', [
        ('cv-ffmpeg', ('hw', 'h264_rkmpp', 'VPU, inside OpenCV'), ('lib', "OpenCV's FFmpeg", 'converts to BGR inside'), _FULL)]),
    ('B', 'OpenCV + GStreamer', '3 ways', 'cv2.VideoCapture("filesrc ! qtdemux ! h264parse ! … ! appsink", cv2.CAP_GSTREAMER)', [
        ('gst-mpp-nv12', ('hw', 'mppvideodec', 'VPU, full size'), _CVT, _FULL),
        ('gst-mpp-nv12-1280x720', ('hw', 'mppvideodec', 'scales to 1280 × 720'), _CVT, '(720, 1280, 3)'),
        ('gst-mpp-nv12-640x360', ('hw', 'mppvideodec', 'scales to 640 × 360'), _CVT, '(360, 640, 3)')]),
    ('C', 'ffmpeg program + pipe', '2 ways', 'subprocess.Popen(["ffmpeg", …, "pipe:1"], stdout=subprocess.PIPE)', [
        ('ffmpeg-pipe-rkmpp', ('hw', '-c:v h264_rkmpp', 'VPU'), _PIPE, _FULL),
        ('ffmpeg-pipe-sw', ('lib', '-c:v h264', 'CPU, 4 threads'), _PIPE, _FULL)]),
]


def figure_ways():
    LANE, GAP, HEAD = 42, 11, 30
    X0, WP, XD, WB = 44, 224, 296, 210
    XC = XD + WB + 28
    XF = XC + WB + 28

    def span(g):
        return HEAD + 12 + len(g[4]) * LANE + (len(g[4]) - 1) * GAP + 14
    y_end = 34 + sum(span(g) for g in WAYS)
    f = Fig('l02c', y_end + 34, 'The six result lines of video_bench.py, in three types',
            'Six result lines in three types. Type A, cv2.VideoCapture with CAP_FFMPEG, one way: cv-ffmpeg decodes with h264_rkmpp on the '
            'VPU and the FFmpeg code inside OpenCV converts to BGR. Type B, cv2.VideoCapture with a GStreamer pipeline that ends in appsink, '
            'three ways: gst-mpp-nv12, gst-mpp-nv12-1280x720 and gst-mpp-nv12-640x360 decode with mppvideodec at full size, 1280 by 720 and 640 by 360, '
            'keep NV12, and cv2.cvtColor makes BGR. Type C, an ffmpeg program with a pipe, two ways: ffmpeg-pipe-rkmpp decodes with h264_rkmpp '
            'on the VPU and ffmpeg-pipe-sw decodes with the software h264 decoder on the CPU with 4 threads; ffmpeg writes bgr24 bytes and '
            'Python reads them with np.frombuffer. Python always gets a BGR frame: 1080 by 1920 by 3, or 720 by 1280 by 3, or 360 by 640 by 3. '
            'Each box is tagged APP (your program), LIB (library) or HW (hardware).')
    for x, t in ((X0, 'RESULT LINE'), (XD, 'DECODE'), (XC, 'MAKE BGR'), (XF, 'FRAME PYTHON GETS')):
        f.text(x, 16, t, 12, MUTED, 700)
    y, n = 34, 0
    for letter, name, count, api, lanes in WAYS:
        stroke, fill, tc, lc = LAYER['app'][:4]
        f.rect(10, y, 980, HEAD, stroke, fill, 8, 3)
        title = 'TYPE %s · %s · %s' % (letter, name, count)
        f.text(26, y + 20, title, 13.5, tc, 700)
        ax = 26 + tw(title, 13.5, True) + 24
        f._fit(api, 12.5, 990 - tag_width('app') - 16 - ax, False, True)
        f.text(ax, y + 20, api, 12.5, lc, 400, mono=True)
        layer_tag(f, 990 - tag_width('app') - 8, y - 9.5, 'app')
        y += HEAD + 12
        top = y
        for line, dec, cnv, shape in lanes:
            n += 1
            cy = y + LANE / 2
            f.line(27, cy, X0, cy, MUTED, 1.6)
            f.rect(X0, y + 3, WP, LANE - 6, INK, WHITE, (LANE - 6) / 2, 2)
            f.badge(X0 + 19, cy, n)
            f._fit(line, 12.5, WP - 46, True, True)
            f.text(X0 + 38, cy + 4.5, line, 12.5, INK, 700, mono=True)
            f.arrow([(X0 + WP, cy), (XD, cy)], 'data')
            for x, (kind, t, ln) in ((XD, dec), (XC, cnv)):
                _lay(f, x, y, WB, LANE, t, [ln], kind, mono=t.startswith(('-', 'cv2.')), lsize=11.5, pad=8)
            f.arrow([(XD + WB, cy), (XC, cy)], 'data')
            f.arrow([(XC + WB, cy), (XF, cy)], 'data')
            f.box(XF, y, 990 - XF, LANE, 'BGR frame', [shape], BROWN, LIGHT[BROWN], center=True, lmono=True, lsize=11.5, pad=8)
            y += LANE + GAP
        f.line(27, top - 12, 27, y - GAP - LANE / 2, MUTED, 1.6)
        y += 14 - GAP
    yl = y_end + 12
    x = _layer_key(f, 14, yl)
    f.rect(x, yl - 10, 28, 20, BROWN, LIGHT[BROWN], 4, 3)
    f.text(x + 36, yl + 4.5, 'frame Python gets', 12.5, INK)
    x += 36 + tw('frame Python gets', 12.5) + 24
    f.legend(x, yl, [('arrow', 'data', 'frames move')])
    return f.html()


def figure_drop():
    f = Fig('l02d', 500, 'Why many decode calls give only a few read() results: the decoder queues first, then returns a burst',
            'Time runs left to right through one read() cycle; every read() repeats the same cycle. Lane 1: your Python loop calls '
            'cap.read() once and waits. Lane 2, in the same thread: OpenCV makes one call to the old avcodec_decode_video2 per AU, '
            'AU a, AU b, AU c and so on, until one call returns a picture. One AU is one packet and gives one decoded frame. In the fill '
            'phase each call only hands its AU to the h264_rkmpp wrapper, which puts it into MPP and returns at once with no frame yet. '
            'Lane 3: MPP has its own threads, mpp_dec_parser and mpp_dec_hal, and the VPU; they decode the queued AUs in the background, '
            'in parallel. Lane 4: one decoded frame per AU, frame a, frame b, frame c, waits inside MPP. When the queue is full, one '
            'decode call waits for MPP and takes all the frames that are ready. The old API has room for one frame: it keeps the first, '
            'frame a, drops the rest and returns a picture, so read() returns one BGR frame. So there are many decode calls but few pictures.')
    for x, w, t in [(190, 410, 'Fill: each call only queues its AU'), (618, 172, 'Wait, then burst'), (812, 178, 'Return one')]:
        f.rect(x, 34, w, 28, BLUE, LIGHT[BLUE], 6, 2)
        f.text(x + w / 2, 53, t, 12.5, INK, 700, 'middle')
    for y, t1, t2 in [(78, 'Python loop', 'your code'), (156, 'OpenCV + libavcodec', 'one decode call per AU'),
                      (234, 'MPP threads + VPU', 'their own threads'), (312, 'Decoded frames', 'one per AU, inside MPP')]:
        f.text(10, y + 24, t1, 12.5, INK, 700)
        f.text(10, y + 42, t2, 12, MUTED)
    # lane 1: the Python call that waits
    _lay(f, 190, 78, 600, 56, 'cap.read()  ·  one call from Python',
         ['it waits here while OpenCV decodes AU after AU, until one picture comes back'], 'app', lsize=11.5)
    _lay(f, 812, 78, 178, 56, 'BGR frame', ['goes to Python; the next', 'read() repeats the cycle'], 'app', lsize=11)
    # lane 2: one decode call per AU
    for x, c in zip((190, 298, 406), 'abc'):
        _lay(f, x, 156, 86, 56, 'AU ' + c, ['no frame yet'], 'lib', tsize=12.5, lsize=11)
    f.text(545, 192, '…', 22, INK, 700, 'middle')
    _lay(f, 618, 156, 172, 56, 'AU n', ['waits for MPP, takes the', 'frames that are ready'], 'lib', tsize=12.5, lsize=11)
    f.arrow([(233, 134), (233, 156)], 'call', n=1, at=(207, 145))
    for x0, x1 in ((276, 298), (384, 406), (492, 520), (572, 618)):
        f.arrow([(x0, 184), (x1, 184)], 'call')
    # lane 3: MPP works in the background
    _lay(f, 190, 234, 600, 56, 'MPP threads + the VPU', ['mpp_dec_parser and mpp_dec_hal run, the VPU decodes: all in the background'], 'lib',
         tsize=12.5, lsize=11.5)
    for i, x in enumerate((233, 341, 449, 704)):
        f.arrow([(x, 212), (x, 234)], 'call', n=2 if i == 0 else None, at=(207, 223))
    # lane 4: one frame per AU piles up, then one call takes them
    for x, c in zip((190, 286, 382), 'abc'):
        f.rect(x, 320, 76, 40, BROWN, LIGHT[BROWN], 8, 3)
        f.text(x + 38, 345, 'frame ' + c, 13, INK, 700, 'middle')
    f.text(500, 348, '…', 22, INK, 700, 'middle')
    for i, x in enumerate((228, 324, 420)):
        f.arrow([(x, 290), (x, 320)], 'hw', n=3 if i == 0 else None, at=(200, 305))
    f.arrow([(536, 340), (618, 340)], 'data')
    f.rect(618, 320, 78, 40, BROWN, LIGHT[BROWN], 8, 3)
    f.text(657, 345, '✓ frame a', 12.5, INK, 700, 'middle')
    f.rect(702, 320, 88, 40, VERM, LIGHT[VERM], 8, 2.5, '7 4')
    f.text(746, 345, '✗ the rest', 12.5, INK, 700, 'middle')
    f.arrow([(790, 340), (802, 340), (802, 196), (792, 196)], 'data', n=4)
    f.arrow([(790, 170), (900, 170), (900, 136)], 'data', n=5, at=(845, 170))
    f.text(10, 398, '1 AU = 1 packet = 1 decoded frame. One cap.read() uses many AUs, but gets back only the first frame of the burst.',
           12.5, INK, 700)
    f.text(10, 420, 'Not your loop speed: the cycle is paced by the decoder queue, so a slow or a fast Python loop gives the same result.',
           12.5, INK, 700)
    f.text(10, 440, 'Not a fixed number: how many AUs queue up is the wrapper\'s own setting, so another build or board can differ.',
           12.5, INK, 700)
    x = _layer_key(f, 14, 476)
    f.legend(x, 476, [('arrow', 'call', 'call'), ('arrow', 'data', 'frames'), ('arrow', 'hw', 'hardware')])
    return f.html()


FIGURE = figure()
FIGURE_NV12 = figure_nv12()
FIGURE_WAYS = figure_ways()
FIGURE_DROP = figure_drop()
YOLO_OVERVIEW_IMAGE = 'samples/images/l02_yolo_mp4_overview.png'
YOLO_FLOW_IMAGE = 'samples/images/l02_gstreamer_yolo_flow.svg'


def _api_table(groups):
    """One table with a heading row per type: (heading, [(API, what it does), ...])."""
    rows = ''.join('<tr><th colspan="2" style="background:#dbe7f5">%s</th></tr>' % t +
                   ''.join('<tr><td>%s</td><td>%s</td></tr>' % (a, w) for a, w in items) for t, items in groups)
    return '<table><colgroup><col style="width:42%"><col></colgroup><tr><th>API or option</th><th>What it does (short words)</th></tr>' + rows + '</table>'


def _more(title, *parts):
    """Collapsed section for material that is not on the YOLO path."""
    return '<details><summary>%s</summary><div>%s</div></details>' % (title, ''.join(parts))


LAB = dict(
    num=2, file='L02_video_decode.html', title='Video files: which decoder path works on this board',
    zh='视频解码：在这块板上哪条路径可用、多快、占多少 CPU',
    goal=P('Measure six ways to turn an H.264 MP4 into OpenCV BGR frames on the RK3566 and pick the right one with evidence: '
           'frames delivered, frames per second and CPU time. YOLO uses only one of them (Step 4); the rest show why the others lose. '
           'You will meet two board-specific traps 陷阱 and the fix for each.'),
    outline=['The video stack: container → H.264 bitstream → VPU (MPP) decoder → NV12 → BGR',
             'OpenCV backends: CAP_FFMPEG, CAP_GSTREAMER (pipeline strings), raw frames through a pipe',
             'Run the benchmark, read the table',
             'Trap 1: OpenCV\'s FFmpeg backend returns only 38–47 of 240 frames',
             'Trap 2: <code>mppvideodec format=BGR</code> fails',
             'The winner: <code>mppvideodec</code> → NV12 appsink → <code>cv2.cvtColor</code>, optionally scaled by the decoder'],
    background=(
        READ('Four ways to read <code>test.mp4</code> on this board. Follow a row from left to right; the box at the end is what was measured here (hands-on step 1). '
             'Each box has a tag and its own brightness: APP = your program (light blue), LIB = library (yellow), HW = hardware (grey). '
             'A result with ✓ and a solid border worked; ✗ and a dashed border failed. Thick solid arrows carry frames; dotted arrows fail.'),
        FIGURE,
        BOX('warn', 'Never run <code>mppvideodec format=BGR</code> on this board',
            P('The decoder then asks RGA to convert every frame to BGR. RGA fails on each one (<code>rga_mm: Only get buffer … required …</code>), '
              'the kernel prints several errors per frame to the serial console, and on 2026-11-24 the board stopped answering until a power cycle. '
              'Convert with <code>cv2.cvtColor</code> instead (top row).')),
        READ('What the NV12 appsink hands to OpenCV (top row). The numbers on the left count rows of memory: the colour rows sit under '
             'the brightness rows, so the Mat is taller than the picture.'),
        FIGURE_NV12,
        P('NV12 = full-resolution Y (brightness) plane + half-resolution interleaved UV plane: 1.5 bytes per pixel. OpenCV 4.2 returns an NV12 appsink '
          'buffer as one single-channel Mat of height × 1.5 — <code>(1620, 1920)</code> for 1080p — which <code>cv2.cvtColor(..., COLOR_YUV2BGR_NV12)</code> converts. '
          'The picture is still 1080 rows high: rows 1080–1619 hold the colour, and <code>m[1080:].reshape(540, 960, 2)</code> gives the 960 × 540 U,V pairs.'),
        BOX('tip', 'Why the top row wins',
            UL(['The VPU decodes; the CPU only does one colour conversion with OpenCV\'s NEON-optimized <code>cvtColor</code>.',
                'Asking the decoder for a smaller size (<code>--size 1280x720</code>) makes the hardware scale: 54 fps instead of 23.',
                '<code>CAP_FFMPEG</code> is the easy OpenCV call, but on this board it silently returns only about one frame in five.'])),
        KEYWORDS(['<b>VPU</b>: the video decode/encode hardware block. <b>MPP</b> (Media Process Platform): Rockchip\'s user-space library for it; '
                  '<code>mppvideodec</code>/<code>mpph264enc</code> are its GStreamer elements and <code>h264_rkmpp</code> its FFmpeg decoder.',
                  '<b>RGA</b>: Rockchip\'s 2D engine for scaling and colour conversion (librga 1.9.2 here).',
                  '<b>demux / parse</b>: <code>qtdemux</code> takes the H.264 stream out of the MP4 container; <code>h264parse</code> cuts it into whole frames (access units).',
                  '<b>appsink</b>: the GStreamer element that hands buffers to an application — here to <code>cv2.VideoCapture</code>.',
                  '<b>IDR frame</b>: a frame the decoder can start from; <code>test.mp4</code> has only 3 (more in L09).'])),
    steps=(
        BOX('ok', 'Which path does YOLO use? Only one',
            UL(['<b>MP4 file, UDP, RTSP, HTTP</b>: GStreamer <code>mppvideodec</code> → NV12 <code>appsink</code> → <code>cv2.cvtColor</code> (Step 4; <code>py/sources.py</code>).',
                'Cameras are in L03 and L10: the OV8858 reads through <code>v4l2-ctl</code>, a USB camera through <code>cv2.CAP_V4L2</code>.',
                'Everything else in this lab is comparison. <b>Must do:</b> Step 1 (read the table) and Step 4. '
                '<b>Optional:</b> the collapsed "Reference" and "deep dive" sections, which explain why the other ways lose.'])),
        STEP(1, 'Run the benchmark (about 1 minute)',
             CMD('board', '''cd ~/claude-lab/app
python3 py/video_bench.py assets/test.mp4 2>/dev/null | grep -E '^(file|cv-|gst-|ffmpeg-)' '''),
             REF('L02_video_bench.txt', 'video_bench'),
             P('The first line, <code>file says</code>, is only the file header. Each of the 6 lines after it is <b>one way</b> to decode the same file: '
               '<b>6 lines = 6 ways</b>. The 6 ways come in <b>3 types</b>, by how the frames get into OpenCV: '
               '<b>A</b> OpenCV\'s own FFmpeg (1 way), <b>B</b> OpenCV with a GStreamer pipeline (3 ways), '
               '<b>C</b> the <code>ffmpeg</code> program and a pipe 管道 (2 ways).'),
             _more('Reference: the 6 ways drawn as 6 rows',
                   READ('The 6 ways as 6 rows, numbered in output order; the pill has the name that starts each result line. Read a row from left to right: '
                        'who decodes, who makes the BGR picture, and the frame that Python gets. Tags: APP = your program, LIB = library, HW = hardware.'),
                   FIGURE_WAYS,
                   P('<b>What changes from way to way:</b>'),
                   UL(['<b>Ways 2, 3, 4</b>: only the frame size. The decoder scales the picture, so the CPU has less to convert.',
                       '<b>Ways 5 and 6</b>: only who decodes: the VPU (5) or the CPU (6).']),
                   P('The Background figure shows 4 paths, not 6: it draws the three <code>gst-mpp-nv12…</code> ways as one, leaves out '
                     '<code>ffmpeg-pipe-sw</code>, and adds <code>mppvideodec format=BGR</code>, which the script never runs (Step 3).')),
             BOX('note', 'How to read each column of a result line', TABLE(['Column', 'What it is', 'How to read it'], [
                 ['<code>file says</code> line', 'The file header: width × height, frames per second, number of frames. Read with <code>cap.get(…)</code>.',
                  'Not a way. The pipe ways need the width and height from here.'],
                 ['<code>name</code>', 'The name of the way. It is the name in the pill of the figure.', '6 names = 6 lines.'],
                 ['<code>frames=</code>', 'How many frames Python got.',
                  'The file has 240. Fewer = frames were lost: <code>cv-ffmpeg</code> returns only 38 (Step 2).'],
                 ['<code>shape=</code>', 'Size of one frame: (height, width, channels).',
                  '(1080, 1920, 3) = full size, 3 colours (B, G, R). (720, 1280, 3) and (360, 640, 3) = the decoder made it smaller.'],
                 ['<code>… fps</code>', 'Frames per second: frames ÷ seconds from open to close.', 'Higher = faster. The video itself is 24 fps.'],
                 ['<code>cpu= … s</code>', 'CPU seconds used by Python and its child programs (user + system).',
                  'Lower = less work for the CPU. Compare totals only between ways with 240 frames.'],
                 ['<code>(… % of one core)</code>', 'CPU seconds ÷ clock seconds.',
                  '100% = one core busy all the time. The board has 4 Cortex-A55 cores, so the top is 400%.']])),
             _more('Reference: the main APIs in <code>video_bench.py</code>, by type', BOX('note', 'The main APIs in <code>video_bench.py</code>, by type', _api_table([
                 ('Type A · OpenCV\'s own FFmpeg (1 way)', [
                     ('<code>cv2.VideoCapture(path, cv2.CAP_FFMPEG)</code>',
                      'OpenCV opens the file and decodes it with the FFmpeg code inside OpenCV. You get BGR frames. The script also uses it once at the start, '
                      'only to read the file header: <code>cap.get(cv2.CAP_PROP_FRAME_WIDTH)</code>, <code>…HEIGHT</code>, <code>…FPS</code>, <code>…FRAME_COUNT</code>.')]),
                 ('Type B · OpenCV + GStreamer (4 ways)', [
                     ('<code>cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)</code>',
                      '<code>pipeline</code> is one text string. Elements are joined with <code>!</code> and data flows left to right. '
                      'The last element must be <code>appsink</code>: the exit where OpenCV takes the frames.'),
                     ('<code>filesrc ! qtdemux ! h264parse ! video/x-h264,alignment=au ! mppvideodec</code>',
                      'Read the file → take the H.264 stream out of the MP4 → cut it into whole frames → decode on the VPU. '
                      'The script builds this string in <code>gst()</code> and <code>dec</code>.'),
                     ('<code>mppvideodec width=1280 height=720</code>',
                      'The decoder scales the picture before it leaves (the RGA hardware does it). <code>0</code>, the default, keeps the original size. '
                      'A smaller frame means less work for the CPU later.'),
                     ('<code>video/x-raw,format=NV12</code> + <code>cv2.cvtColor(frame, cv2.COLOR_YUV2BGR_NV12)</code>',
                      'Keep NV12 and let OpenCV convert it. The script\'s <code>nv12()</code> wrapper calls <code>cvtColor</code> inside <code>read()</code>.'),
                     ('<code>appsink sync=false max-buffers=2</code>',
                      '<code>sync=false</code>: do not wait for the clock, give frames as fast as possible. '
                      '<code>max-buffers=2</code>: keep at most 2 frames in the queue.')]),
                 ('Type C · the ffmpeg program + a pipe (2 ways)', [
                     ('<code>subprocess.Popen(["ffmpeg", …, "pipe:1"], stdout=subprocess.PIPE)</code>',
                      'Start <code>ffmpeg</code> as its own program. <code>pipe:1</code> = write to its standard output; Python reads that pipe. '
                      'This is the <code>PipeReader</code> class.'),
                     ('<code>-c:v h264_rkmpp</code> or <code>-threads 4 -c:v h264</code>',
                      'Choose the decoder: the VPU (<code>ffmpeg-pipe-rkmpp</code>) or the CPU software decoder with 4 threads (<code>ffmpeg-pipe-sw</code>).'),
                     ('<code>-an -vsync 0 -f rawvideo -pix_fmt bgr24</code>',
                      '<code>-an</code>: no audio. <code>-vsync 0</code>: one output frame for each decoded frame, no repeats. '
                      '<code>rawvideo bgr24</code>: plain bytes, B, G, R for each pixel, no header. ffmpeg converts to BGR on the CPU.'),
                     ('<code>p.stdout.read(w * h * 3)</code> then <code>np.frombuffer(buf, np.uint8).reshape(h, w, 3)</code>',
                      'Read exactly one frame of bytes, then look at it as an image. Raw bytes have no frame marks, so <code>w</code> and <code>h</code> '
                      'come from the file header. No copy is made, so the array is read-only: <code>py/sources.py</code> adds <code>.copy()</code>.')]),
                 ('In every way', [
                     ('<code>cap.isOpened()</code> · <code>cap.read()</code> · <code>cap.release()</code>',
                      'Is it open? · next frame as <code>(ok, frame)</code>, and <code>ok</code> is False at the end · close. '
                      '<code>Conv</code> and <code>PipeReader</code> have the same three methods, so one loop, <code>run()</code>, can time all 6 ways.')]),
                 ('Timing, and the script options', [
                     ('<code>time.perf_counter()</code>',
                      'Clock time in seconds, read before the open and after the close. It is the time in <code>fps</code>.'),
                     ('<code>resource.getrusage(RUSAGE_SELF)</code> and <code>RUSAGE_CHILDREN</code>',
                      'CPU seconds (user + system) of this Python process, and of child programs that have ended: the <code>ffmpeg</code> process '
                      'is counted after <code>p.wait()</code>.'),
                     ('<code>--only name …</code> · <code>--limit N</code>',
                      'Run only the named ways, for example <code>--only gst-mpp-nv12 ffmpeg-pipe-rkmpp</code>. Stop after N frames '
                      '(default: all).')])])))),
        STEP(2, 'Trap 1 — OpenCV\'s FFmpeg backend returns only ~45 of 240 frames (do not use it)',
             CMD('board', '''ffmpeg -hide_banner -nostdin -i assets/test.mp4 -frames:v 1 -f null - 2>&1 | grep -E 'h264_rkmpp' '''),
             REF('L02_video_bench.txt', 'h264_rkmpp'),
             P('The board\'s FFmpeg 4.2.4 is Rockchip\'s build: its <b>default</b> H.264 decoder is <code>h264_rkmpp</code>, the VPU. OpenCV 4.2 links the same libavcodec, '
               'so <code>cv2.VideoCapture(file, cv2.CAP_FFMPEG)</code> also decodes on the VPU. But OpenCV uses the <b>old</b> decode call, which has room for one frame, '
               'and this decoder returns frames in bursts 突发: libavcodec keeps the first and drops the rest (<code>Some frames will be dropped</code>). '
               '<code>read()</code> walks the whole file, but only 38–47 of the 240 frames reach Python. '
               '<b>Rule: for files, do not use <code>CAP_FFMPEG</code>; use GStreamer (Step 4).</b>'),
             _more('Optional deep dive: what happens inside one <code>read()</code>',
             READ('Time runs left to right through <b>one</b> <code>read()</code>; every <code>read()</code> repeats the cycle. Four lanes: your Python loop '
                  '(one call), OpenCV + libavcodec (one decode call per AU: AU a, AU b, …), MPP\'s own threads and the VPU, and the decoded frames '
                  '(one per AU: frame a, frame b, …) waiting inside MPP. Follow the numbers 1 to 5 '
                  '(listed under the figure). The figure shows the logic only: the counts differ between builds and files, so it has no numbers. '
                  'Tags: APP = your program, LIB = library, HW = hardware.'),
             FIGURE_DROP,
             OL(['<code>cap.read()</code> is <b>one</b> call from Python, but it starts a loop in OpenCV: read one <b>packet</b> from the MP4 (one <b>AU</b>, access unit 访问单元: '
                 'the data of one picture, which gives one decoded frame), call <code>avcodec_decode_video2</code> with it, and repeat with the next AU until a call returns a picture. '
                 'libavcodec only runs the bitstream filter <code>h264_mp4toannexb</code> (MP4 framing → Annex B start codes); nobody needs to split the stream.',
                 'The <code>h264_rkmpp</code> wrapper puts each AU into MPP. It starts no thread. For the first few calls it returns "no frame yet" <b>at once</b>: '
                 'it keeps several AUs queued so the VPU never waits. OpenCV sees "no picture" and loops: next AU, next call.',
                 'Meanwhile MPP\'s own two threads (<code>mpp_dec_parser</code>, <code>mpp_dec_hal</code>) and the VPU decode the queued AUs, in parallel with your thread: '
                 'one frame per AU. The decoded frames wait inside MPP; nobody collects them yet.',
                 'When the queue is full, the next decode call <b>waits</b> for MPP and takes <b>all</b> the frames that are ready.',
                 'The old API has room for one frame: libavcodec keeps the first (the oldest AU of this cycle), drops the rest (<code>Some frames will be dropped</code>) and reports "got a picture". '
                 'OpenCV converts it to BGR and <code>read()</code> returns. The next <code>read()</code> runs the same cycle.']),
             P('We measured this on the board with a small hook on <code>avcodec_decode_video2</code>: the calls with "no frame yet" return in well under a millisecond, '
               'the call that returns a picture waits tens of milliseconds, and that picture is several frames older than the packet just sent. '
               'A slower or faster Python loop does not change the result, because the queue sets the pace. How many AUs queue up is the wrapper\'s own '
               'setting, so another FFmpeg build or board can show another ratio; only this board and <code>test.mp4</code> were measured. '
               'The source of the board\'s patched FFmpeg build is not available, so the queue explanation rests on these measurements and on mainline FFmpeg\'s <code>rkmppdec.c</code>.')),
             P('The <code>ffmpeg</code> program itself is fine (the pipe rows deliver all 240). So is GStreamer: <code>mppvideodec</code> talks to MPP directly '
               'and does not use libavcodec.')),
        STEP(3, 'Trap 2 — <code>mppvideodec</code> must not output BGR',
             P('<b>Do not ask <code>mppvideodec</code> for BGR</b> (<code>format=16</code>). The plugin then converts with RGA and every frame fails, '
               'in user space and in the kernel. It is not in the benchmark any more, because the kernel error flood on the 1.5 Mbaud serial console '
               'froze this board once (power cycle needed). <b>RGA itself is fine</b>: it works without errors in Step 2 (the <code>h264_rkmpp</code> frame copies) '
               'and does the scaling in Step 4. Only this one request, BGR output from the decoder, passes wrong sizes to it. '
               'The command that triggers it, and the evidence:'),
             OUT('''gst-launch-1.0 filesrc location=assets/test.mp4 ! qtdemux ! h264parse ! video/x-h264,alignment=au ! \\
    mppvideodec format=16 ! video/x-raw,format=BGR ! fakesink''', 'Command that triggers it (do NOT run; shown so you can recognise it)'),
             OUT('''# user space (librga, printed to stdout)
 RgaBlit(1465) RGA_BLIT fail: Invalid argument
rect[0, 0, 1920, 1080, 5760, 1080, 1792, 0]
# kernel (serial console / dmesg), several lines per frame
rga_mm: Only get buffer 6221824 byte from dma_buf_ptr = 0xffffffc073ad5c00, but current image required 18662400 byte
rga_mm: rga_mm_map_buffer map dma_buf error!
rga_job: rga_job_commit: failed to map job info
rga: request[10723] submit failed!''', 'Captured on this board (do not reproduce)'),
             P('Read the numbers: the BGR buffer has 1920 × 1080 × 3 = 6,220,800 bytes (6,221,824 after alignment); the plugin passed a stride of '
               '5760 (bytes) where RGA expects pixels, so RGA computed 5760 × 1080 × 3 = 18,662,400 bytes and refused. The same family of failure '
               'happens with <code>mpph264enc</code> on BGR input (L09). NV12 through RGA works: the scaled rows reach 54 fps (1280×720) and 140 fps (640×360).'),
             BOX('tip', 'Tested on this board: RGA needs a DMA buffer to be fast',
                 P('We wrote a small C++ test (<code>librga</code>, <code>imcvtcolor</code>) that converts one 1920×1080 NV12 frame to BGR. '
                   'RGA <b>can</b> do NV12 → BGR: the result differs from <code>cv2.cvtColor</code> by at most 1 level per pixel. '
                   'The speed depends on where the buffers live:') +
                 TABLE(['Way (1920×1080, NV12 → BGR)', 'Time per frame', 'Why'],
                       [['RGA, normal memory (<code>malloc</code>)', '22.6 ms', 'the driver has to map and sync the user pages on every call (our reading, not measured separately)'],
                        ['<code>cv2.cvtColor</code> on the CPU', '8.0 ms', 'NEON (the ARM vector unit); uses CPU time'],
                        ['<b>RGA, DMA buffer (dma-buf 共享缓冲区)</b>', '<b>4.9 ms</b>', 'a buffer RGA can address directly; the CPU does nothing']]) +
                 P('<b>This is why MPP and RGA work well together</b> (our reading; the kernel messages name a <code>dma_buf</code>, but we did not trace the hand-over). '
                   'The decoder (MPP) writes its frames into DMA buffers. It passes the buffer\'s file descriptor to RGA, '
                   'RGA scales the picture from that buffer, and no CPU copy happens. That is how <code>mppvideodec width=1280 height=720</code> (Step 4) scales for free. '
                   'The same RGA with plain memory is about 4.6 times slower, and slower than the CPU for this job. '
                   'The 1280×720 case showed the same order: 9.7 ms against 2.8 ms (virtual address against DMA buffer).') +
                 P('Rule: give RGA a DMA buffer, or do not use RGA. The BGR failure above is a different bug (wrong stride), not a limit of RGA.'))),
        STEP(4, 'Use the winner from your own code',
             IMG(YOLO_OVERVIEW_IMAGE, 'The full MP4-to-display path in detect.py with --size 1280x720. '
                 'The example below uses GStreamer and OpenCV to read and convert one frame.'),
             P(f'<a href="{YOLO_OVERVIEW_IMAGE}">Open the overview at full size (PNG)</a>'),
             CMD('board', '''python3 - <<'EOF'
import cv2
pipe = ("filesrc location=assets/test.mp4 ! qtdemux ! h264parse ! video/x-h264,alignment=au ! "
        "mppvideodec width=1280 height=720 ! video/x-raw,format=NV12 ! appsink sync=false")
cap = cv2.VideoCapture(pipe, cv2.CAP_GSTREAMER)
ok, nv12 = cap.read()
bgr = cv2.cvtColor(nv12, cv2.COLOR_YUV2BGR_NV12)
print(nv12.shape, "->", bgr.shape)
EOF'''),
             OUT('''(1080, 1280) -> (720, 1280, 3)'''),
             P('This is what <code>py/sources.py</code> and <code>cpp/src/sources.hpp</code> build for every file and network source.'),
             IMG(YOLO_FLOW_IMAGE, 'Step 4 follows arrows 1–10 and ends with OpenCV converting NV12 to BGR. '
                 'Arrows 11a–15 show how the YOLO app uses that frame.'),
             P(f'<a href="{YOLO_FLOW_IMAGE}">Open the diagram at full size (SVG)</a>'))),
    tips=['<code>alignment=au</code> after <code>h264parse</code> is required for MPEG-TS input (L09); for MP4 it is harmless, so the course always adds it.',
          'With <code>sync=false</code> the appsink delivers frames as fast as possible (file processing). <code>sync=true</code> plays at the file\'s own speed ("realtime", L09).',
          'GStreamer warnings like <code>unable to query duration of stream</code> are normal for appsink pipelines.',
          'If the board ever floods the serial console with kernel errors, it can become unresponsive; check <code>dmesg | tail</code> after any new pipeline.',
          'Scale in the decoder when the next step is YOLO: 1280×720 is plenty for a 640×640 letterbox and halves the CPU cost of cvtColor.',
          'For <code>ffmpeg ... -f rawvideo</code> output always add <code>-vsync 0</code>: this file has 24 fps content but a 30 tbr, so without it ffmpeg duplicates frames (we got 300+ instead of 240).'],
    questions=[
        ('How many bytes does one 1920×1080 NV12 frame have? And BGR?',
         P('NV12: 1920 × 1080 × 1.5 = 3,110,400. BGR: × 3 = 6,220,800.')),
        ('Why is <code>gst-mpp-nv12-640x360</code> so much faster than <code>gst-mpp-nv12</code> although the VPU decodes the same 1080p stream?',
         P('RGA scales in hardware, straight from the decoder\'s DMA buffer (no CPU copy, Step 3 box); the CPU then copies and converts 0.23 Mpixel instead of 2.07 Mpixel per frame. The CPU work, not the VPU, was the limit.')),
        ('Software decode through the ffmpeg pipe (29.6 fps) is faster than rkmpp (26.7 fps). Why prefer hardware anyway?',
         P('Look at the CPU column: 275% vs 116%. The NPU pipeline needs those cores for prepare, post-processing and drawing. Hardware decode leaves them free.')),
        ('OpenCV reports <code>shape=(1620, 1920)</code> for a frame. What is it?',
         P('A 1920×1080 NV12 frame as one single-channel image: 1080 rows of Y plus 540 rows of interleaved UV.'))],
    interview=[
        ('Your detector reads an MP4 at 1 fps on an ARM board although the VPU decodes at 60 fps. How do you find the bottleneck?',
         P('Measure each stage separately (decode-only benchmark like this one, CPU time per process), look for CPU copies/conversions of DMA buffers '
           '(a generic converter reading uncached memory), move scaling/conversion into hardware or do one bulk copy then convert with an optimized routine, and check the decoder really is the hardware one.')),
        ('What is NV12 and why do camera and video pipelines prefer it?',
         P('4:2:0 YUV: a full Y plane and one interleaved half-resolution UV plane. 1.5 bytes per pixel instead of 3, and it is the native output of ISPs and video decoders, so it avoids conversions until you really need RGB.'))],
    files=['<code>app/py/video_bench.py</code> (the six ways) · <code>app/py/sources.py</code> (the chosen paths, with the board notes in its docstring)'],
    done=['Your benchmark table matches the reference within ~10%',
          'You can name the two traps and the fix for each',
          'You can write the GStreamer pipeline string for a scaled NV12 decode from memory'],
)
