from lib import *


# Three bands snake from top to bottom: decode (an OpenCV VideoCapture that owns a GStreamer pipeline), your threads and
# queues, encode (an OpenCV VideoWriter that owns a GStreamer pipeline). The side columns hold what is outside the
# process: files, the PC, the screen.
BX, BW = 128, 744
CX0, CX1 = BX + 8, BX + BW - 8
YA, HA, YB, HB, YC, HC = 34, 172, 234, 154, 416, 172
RA, RB, RC = YA + 56, YB + 44, YC + 56          # tops of the boxes in each band
BOX_H = 100


def spread(widths):
    """x of each box when boxes of these widths are spread evenly over the content width of a band."""
    gap = (CX1 - CX0 - sum(widths)) / (len(widths) - 1)
    xs, x = [], CX0
    for w in widths:
        xs.append(x)
        x += w + gap
    return xs


def draw_bands(f, a_title, c_title):
    f.panel(BX, YA, BW, HA, a_title, None, PURPLE)
    f.panel(BX, YB, BW, HB, 'detect.py: your threads and queues', None, BLUE)
    f.panel(BX, YC, BW, HC, c_title, None, PURPLE)


def gst_group(f, x0, x1, y):
    """A dashed frame around the boxes that are elements of the GStreamer pipeline (draw it before the boxes)."""
    f.rect(x0 - 6, y + 38, x1 - x0 + 12, BOX_H + 26, PURPLE, WHITE, 9, 1.5, '6 4')
    f.text(x0 + 22, y + 52, 'GStreamer pipeline', 11, PURPLE, 700)


def node(f, x, y, w, title, lines=(), color=PURPLE, num=None, chip=None, star=False, lmono=True, dash=None,
         tcolor=INK, lcolor=MUTED, fill=WHITE, h=BOX_H, sw=2):
    """A box. num = step badge, chip = grey 'a chip does the work' tag, star = differs from step 1."""
    f.box(x, y, w, h, title, lines, color, fill, lmono=lmono, tsize=13, lsize=11.5, pad=9, dash=dash,
          tcolor=tcolor, lcolor=lcolor, sw=sw)
    if chip:
        cw = tw(chip, 11, True) + 12
        f.rect(x + w - 8 - cw, y - 11, cw, 17, GREY, GREY, 8.5, 1)
        f.text(x + w - 8 - cw / 2, y + 1.5, chip, 11, WHITE, 700, 'middle')
    if star:
        f.text(x + w - 22, y + 21, '★', 15, BROWN, 700)
    if num is not None:
        f.badge(x, y, num)
    return x, y, w, h


def queue(f, x, y, w, title, lines, n, filled, more=False, star=False):
    """A queue box: one square per frame it can hold, orange = a frame is waiting."""
    box = node(f, x, y, w, title, lines, BROWN, lmono=False, fill=LIGHT[BROWN], star=star)
    total = n * 18 - 4 + (16 if more else 0)
    sx = x + (w - total) / 2
    for i in range(n):
        f.rect(sx + i * 18, y + BOX_H - 24, 14, 14, BROWN, ORANGE if i < filled else WHITE, 3, 1.5)
    if more:
        f.text(sx + n * 18, y + BOX_H - 11, '…', 15, BROWN, 700)
    return box


def note(f, y, title, lines):
    """The pace-and-buffering summary under a figure. Returns its bottom y."""
    h = 28 + 17 * len(lines)
    f.rect(10, y, 980, h, SLATE, '#f8fafc', 9, 1.5)
    f.text(24, y + 21, title, 13, INK, 700)
    for i, ln in enumerate(lines):
        f._fit(ln, 12, 950)
        f.text(24, y + 42 + 17 * i, ln, 12, MUTED)
    return y + h


def across(f, a, b, label=None, style='data'):
    """Arrow between two boxes of the same row."""
    (ax, ay, aw, ah), (bx, by, bw, bh) = a, b
    y = (max(ay, by) + min(ay + ah, by + bh)) / 2
    pts = [(ax + aw, y), (bx, y)] if bx > ax else [(ax, y), (bx + bw, y)]
    f.arrow(pts, style, label=label)


def hop(f, a, b, label=None, style='data', lpos=None):
    """Arrow from the bottom of box a, down and sideways, to the top of box b in the next row."""
    (ax, ay, aw, ah), (bx, by, bw, bh) = a, b
    xa, xb, y1 = ax + aw / 2, bx + bw / 2, ay + ah
    kw = dict(label=label, lpos=lpos, lanchor='start')
    if abs(xa - xb) < 1:
        f.arrow([(xa, y1), (xb, by)], style, **kw)
    else:
        ym = (y1 + by) / 2
        f.arrow([(xa, y1), (xa, ym), (xb, ym), (xb, by)], style, **kw)


def legend(f, y, extra=()):
    f.legend(14, y, [('box', PURPLE, 'OpenCV / GStreamer'), ('box', BLUE, 'your Python'), ('box', BROWN, 'queue: 1 square = 1 frame'),
                     ('fill', GREY, 'chip: hardware'), ('arrow', 'data', 'frame'), *extra])


def figure_local():
    f = Fig('l09a', 736, 'Step 1 on the board: the buffers between the stages, and who sets the pace (file mode)',
            'Three bands, read like lines of text. Top band, left to right: an OpenCV VideoCapture owns a GStreamer pipeline. 1: filesrc, qtdemux, '
            'h264parse with alignment=au and mppvideodec on the VPU (scaled to 1280 by 720) feed an appsink with max-buffers=2, sync=false and '
            'drop=false, a queue of 2 frames. 2: cap.read() in the reader thread pulls one NV12 frame out of the appsink and cv2.cvtColor makes it '
            'BGR in 2.9 ms. Middle band, right to left: the reader thread puts frames into inq, a queue of 4 frames (2 times the 2 workers) and '
            'waits when it is full. 3: two NPU workers prepare (10 ms), run the NPU (94 ms) and post-process (9 ms), and put results in outq, '
            'which has no limit. 4: the main thread stops the latency clock, draws the boxes and calls write(); there is no --show, so the HDMI '
            'desktop on the left is unused. Bottom band, left to right: 5: write() pushes the BGR frame into appsrc with block=1 and the '
            'timestamp n divided by 24 fps. 6: videoconvert to NV12, mpph264enc on the VPU (gop -1, one IDR per second, SPS and PPS only in the '
            'first frame), h264parse, mp4mux and filesink write movie.mp4. Because every queue is full and pushes back, nothing is dropped and '
            'the NPU sets the speed, 17.3 fps; the latency is 399 ms.')
    f.text(14, 22, 'board $ python3 py/detect.py assets/test.mp4 --size 1280x720 --workers 2 --record results/l09/movie.mp4 '
                   '--out results/l09/movie', 12, INK, 700, mono=True)
    draw_bands(f, 'OpenCV: cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)',
               'OpenCV: cv2.VideoWriter(pipeline, cv2.CAP_GSTREAMER, 0, fps, size)')
    # ---- band A: decode, left to right
    wa = [170, 136, 140, 132]
    xa = spread(wa)
    gst_group(f, xa[0], xa[2] + wa[2], YA)
    dm = node(f, xa[0], RA, wa[0], 'demux + parse', ['filesrc ! qtdemux', '! h264parse', 'alignment=au'], num=1)
    dc = node(f, xa[1], RA, wa[1], 'mppvideodec', ['VPU decodes H.264', 'scaled to 1280×720', 'by --size'], chip='VPU')
    ap = node(f, xa[2], RA, wa[2], 'appsink', ['max-buffers=2', 'sync=false', 'drop=false'], sw=3)
    for i in range(2):
        f.rect(ap[0] + (ap[2] - 32) / 2 + i * 18, RA + BOX_H - 22, 14, 14, BROWN, ORANGE, 3, 1.5)
    rd = node(f, xa[3], RA, wa[3], 'cap.read()', ['pulls 1 NV12 frame', 'then cvtColor → BGR', 'cvtColor: 2.9 ms'], num=2, lmono=False)
    # ---- band B: your threads, right to left
    wb = [136, 112, 132, 112, 132]
    xb = spread(wb)
    main = node(f, xb[0], RB, wb[0], 'main thread', ['latency clock stops', 'draw_detections', 'then write()'], BLUE, num=4, lmono=False)
    outq = queue(f, xb[1], RB, wb[1], 'outq', ['no maxsize', 'in frame order'], 4, 0, more=True)
    wk = node(f, xb[2], RB, wb[2], 'NPU workers ×2', ['prepare 10 ms', 'NPU run 94 ms', 'post 9 ms'], BLUE, num=3, chip='NPU', lmono=False)
    inq = queue(f, xb[3], RB, wb[3], 'inq', ['maxsize 4', 'full: waits'], 4, 4)
    rt = node(f, xb[4], RB, wb[4], 'reader thread', ['loops cap.read()', 'latency clock t0', 'starts before read'], BLUE, lmono=False)
    # ---- band C: encode, left to right
    wc = [136, 108, 112, 136, 136]
    xc = spread(wc)
    gst_group(f, xc[1], xc[4] + wc[4], YC)
    wr = node(f, xc[0], RC, wc[0], 'write(frame)', ['PTS = n ÷ fps', 'fps = 24 (file)', 'blocks when full'], num=5, lmono=False)
    asrc = node(f, xc[1], RC, wc[1], 'appsrc', ['block=1', 'is-live=0', 'format=time'], num=6, sw=3)
    cvt = node(f, xc[2], RC, wc[2], 'videoconvert', ['BGR → NV12', 'on the CPU'], lmono=False)
    enc = node(f, xc[3], RC, wc[3], 'mpph264enc', ['gop −1: 1 IDR/s', 'rc-mode cbr', 'SPS/PPS first only'], chip='VPU')
    mux = node(f, xc[4], RC, wc[4], 'h264parse', ['! mp4mux', '! filesink'])
    # ---- outside the process
    fin = node(f, 10, RA + 8, 92, 'test.mp4', ['1920×1080', 'H.264', '24 fps'], SLATE, lmono=False, h=84)
    ghost = node(f, 10, RB + 8, 92, '--show', ['off in step 1', 'no window'], MUTED, lmono=False, h=84, dash='6 5', tcolor=MUTED)
    fout = node(f, 898, RC + 8, 92, 'movie.mp4', ['1280×720', '24 fps', '+ movie/ csv'], SLATE, lmono=False, h=84)
    # ---- flow
    across(f, fin, dm, style='call')
    across(f, dm, dc)
    across(f, dc, ap, 'NV12')
    across(f, ap, rd, 'NV12')
    hop(f, rd, rt, 'BGR frame', lpos=(rd[0] + rd[2] / 2 + 14, YA + HA + 17))
    across(f, rt, inq)
    across(f, inq, wk)
    across(f, wk, outq)
    across(f, outq, main)
    across(f, main, ghost, style='bad')
    hop(f, main, wr, 'drawn BGR frame', lpos=(main[0] + main[2] / 2 + 14, YB + HB + 17))
    across(f, wr, asrc, 'BGR')
    across(f, asrc, cvt)
    across(f, cvt, enc, 'NV12')
    across(f, enc, mux, 'H.264')
    across(f, mux, fout, style='call')
    y = note(f, YC + HC + 16, 'Pace and buffering in file mode', [
        '• No clock: appsink has sync=false, so the decoder runs only as fast as read() pulls. The slowest stage, the NPU, sets the speed: 17.3 fps.',
        '• Full queues push back: inq (4) full → the reader waits → appsink (2) full → the decoder waits. Nothing is dropped: 240 read, 240 processed.',
        '• The price is waiting: latency 399 ms = about 143 ms of work + 256 ms in the queues. The clock stops before draw, so write() is not in it.',
        '• With --realtime (step 5) the appsink becomes sync=true drop=true max-buffers=1: paced at 24 fps like a camera, and frames can be dropped.'])
    legend(f, y + 24, [('arrow', 'call', 'file'), ('arrow', 'bad', 'not used')])
    return f.html()


def figure_live():
    f = Fig('l09b', 760, 'The live setup: same stages and buffers, but the sender sets the pace and frames are thrown away',
            'The same three bands and stages 1 to 6 as in step 1; boxes marked with a star differ. A: on the PC, ffmpeg -re sends test_live.mp4 as '
            'MPEG-TS over UDP at 24 fps and never waits for the board. 1: udpsrc asks for a 4 MB socket buffer but the kernel grants 416 KB, about '
            '1.1 s of video; tsdemux, h264parse with alignment=au and mppvideodec on the VPU feed an appsink with drop=true, max-buffers=1 and '
            'sync=false, a queue of one frame that silently discards the older frame when a new one arrives. 2: cap.read() pulls one frame and '
            'converts it to BGR. Middle band: inq holds one frame; when it is full the reader evicts the old frame and counts dropped += 1. 3: '
            'two NPU workers prepare (7 ms), run the NPU (75 ms) and post-process (7 ms). 4: the main thread stops the latency clock, draws the '
            'boxes, then shows them with cv2.imshow (B: a GTK window on the Xorg desktop :0, the HDMI monitor) and calls write(). 5: write() '
            'stamps frames with n divided by 15 fps, the live default, whatever the real speed. 6: appsrc, videoconvert, mpph264enc, h264parse, '
            'mpegtsmux and udpsink send MPEG-TS to VLC on Windows (C), or mp4mux and filesink for --record.')
    f.text(14, 22, 'board $ python3 py/detect.py udp://:5000 --workers 2 --show --record x.mp4 --udp-out pc:5600',
           12, INK, 700, mono=True)
    draw_bands(f, 'OpenCV: cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)',
               'OpenCV: cv2.VideoWriter(pipeline, cv2.CAP_GSTREAMER, 0, fps, size)')
    # ---- band A: decode, left to right
    wa = [158, 150, 140, 132]
    xa = spread(wa)
    gst_group(f, xa[0], xa[2] + wa[2], YA)
    us = node(f, xa[0], RA, wa[0], 'udpsrc ! tsdemux', ['buffer-size 4 MB', 'kernel gives 416 KB', '= 1.1 s of video'], num=1, star=True,
              lmono=False)
    dc = node(f, xa[1], RA, wa[1], 'parse + decode', ['h264parse', 'alignment=au', 'mppvideodec'], chip='VPU')
    ap = node(f, xa[2], RA, wa[2], 'appsink', ['drop=true', 'max-buffers=1', 'sync=false'], star=True, sw=3)
    f.rect(ap[0] + (ap[2] - 14) / 2, RA + BOX_H - 22, 14, 14, BROWN, ORANGE, 3, 1.5)
    rd = node(f, xa[3], RA, wa[3], 'cap.read()', ['pulls 1 NV12 frame', 'then cvtColor → BGR', 'cvtColor: 2.9 ms'], num=2, lmono=False)
    # ---- band B: your threads, right to left
    wb = [136, 112, 132, 112, 132]
    xb = spread(wb)
    main = node(f, xb[0], RB, wb[0], 'main thread', ['latency clock stops', 'draw_detections', 'imshow · write()'], BLUE, num=4, lmono=False)
    outq = queue(f, xb[1], RB, wb[1], 'outq', ['no maxsize', 'in frame order'], 4, 0, more=True)
    wk = node(f, xb[2], RB, wb[2], 'NPU workers ×2', ['prepare 7 ms', 'NPU run 75 ms', 'post 7 ms'], BLUE, num=3, chip='NPU', lmono=False)
    inq = queue(f, xb[3], RB, wb[3], 'inq', ['maxsize 1', 'full: evicts', 'dropped += 1'], 1, 1, star=True)
    rt = node(f, xb[4], RB, wb[4], 'reader thread', ['loops cap.read()', 'latency clock t0', 'starts before read'], BLUE, lmono=False)
    # ---- band C: encode, left to right
    wc = [136, 108, 112, 136, 136]
    xc = spread(wc)
    gst_group(f, xc[1], xc[4] + wc[4], YC)
    wr = node(f, xc[0], RC, wc[0], 'write(frame)', ['PTS = n ÷ fps', 'fps = 15 (live)', 'blocks when full'], num=5, star=True, lmono=False)
    asrc = node(f, xc[1], RC, wc[1], 'appsrc', ['block=1', 'is-live=0', 'format=time'], num=6, sw=3)
    cvt = node(f, xc[2], RC, wc[2], 'videoconvert', ['BGR → NV12', 'on the CPU'], lmono=False)
    enc = node(f, xc[3], RC, wc[3], 'mpph264enc', ['gop −1: 1 IDR/s', 'rc-mode cbr', 'SPS/PPS first only'], chip='VPU')
    mux = node(f, xc[4], RC, wc[4], 'h264parse', ['! mpegtsmux', '! udpsink', 'sync=false'], star=True)
    # ---- outside the process
    pc = node(f, 10, RA - 2, 92, 'ffmpeg -re', ['test_live', '24 fps', 'MPEG-TS'], WSL, num='A', lmono=False, h=84)
    desk = node(f, 10, RB + 8, 92, 'Xorg :0', ['GTK window', 'cv2.imshow'], SLATE, num='B', chip='HDMI', lmono=False, h=84)
    vlc = node(f, 898, RC + 8, 92, 'VLC', ['on Windows', 'udp://@:5600'], WSL, num='C', lmono=False, h=84)
    # ---- flow
    across(f, pc, us, 'UDP', 'net')
    across(f, us, dc)
    across(f, dc, ap, 'NV12')
    across(f, ap, rd, 'NV12')
    hop(f, rd, rt, 'BGR frame', lpos=(rd[0] + rd[2] / 2 + 14, YA + HA + 17))
    across(f, rt, inq)
    across(f, inq, wk)
    across(f, wk, outq)
    across(f, outq, main)
    across(f, main, desk)
    hop(f, main, wr, 'drawn BGR frame', lpos=(main[0] + main[2] / 2 + 14, YB + HB + 17))
    across(f, wr, asrc, 'BGR')
    across(f, asrc, cvt)
    across(f, cvt, enc, 'NV12')
    across(f, enc, mux, 'H.264')
    across(f, mux, vlc, 'UDP', 'net')
    y = note(f, YC + HC + 16, 'Pace and buffering in live mode', [
        '• The clock is the sender: ffmpeg -re sends 24 fps and never waits. Nothing pushes back, so a slower consumer makes frames vanish instead of wait.',
        '• Three places lose frames: the kernel socket buffer (only if everything stalls), the appsink (silent, not counted) and inq (counted as "dropped").',
        '• Measured on the board: of 24 fps, about 6.5 vanish at the appsink, 1.5 are evicted from inq and 16 are detected. Latency 155 ms = 124 ms work + 31 ms waiting.',
        '• Bare read() loop, no NPU: appsink drop=true max-buffers=1 reads only 19 of 24 fps; max-buffers=2 reads 23.7. The recorded or sent video is stamped n ÷ 15 fps.'])
    legend(f, y + 24, [('arrow', 'net', 'UDP')])
    f.text(14, y + 50, '★ differs from step 1   ·   A, B, C: boxes that only the live setup has', 12, MUTED)
    return f.html()


def figure_timing():
    f = Fig('l09d', 468, 'Where one frame spends its time, and where frames are lost',
            'Top: the life of one frame in milliseconds, medians measured on the board with 2 NPU workers. In file mode (step 1): read 30, waiting in '
            'queues 256, prepare 10, NPU 94, post 9, so the latency is 399 ms. In live mode (step 2): read 35, waiting 31, prepare 7, NPU 75, post 7, '
            'so the latency is 155 ms. The clock starts before read() and stops when the result leaves the workers, so drawing, writing and showing '
            'are not counted. Bottom: frames per second. File mode detects 17.3 fps and loses none because the decoder waits. In live mode the '
            'stream carries 24 fps: 16.0 are detected, 1.5 are evicted from inq and counted as dropped, and about 6.5 are discarded silently by the '
            'appsink before Python sees them. A bare read loop with no NPU reads 19.1 fps with drop=true max-buffers=1, 23.7 with drop=true '
            'max-buffers=2 and 24 with no drop.')
    X0, K = 150, 1.7
    f.text(14, 22, "One frame's life, median milliseconds (board, 1280×720, 2 NPU workers)", 14, INK, 700)
    fills = {'read': ('#e4dbf3', PURPLE), 'wait': ('#fbe7b8', BROWN), 'prep': ('#cfe6f8', BLUE), 'NPU': ('#e1e4e9', GREY),
             'post': ('#cfe6f8', BLUE)}
    rows = [(60, 'file mode', 'step 1', [('read', 29.6, ''), ('wait', 256.0, 'wait 256 · behind a full inq (4 frames × 59 ms)'),
                                          ('prep', 10.4, ''), ('NPU', 93.7, ''), ('post', 9.1, '')], 399, ''),
            (122, 'live mode', 'step 2', [('read', 35.1, ''), ('wait', 31.1, ''), ('prep', 6.6, ''), ('NPU', 74.8, ''),
                                           ('post', 7.0, '')], 155, 'wait 31: inq holds only 1 frame')]
    for y, name, sub, segs, total, why in rows:
        f.text(14, y + 16, name, 13, INK, 700)
        f.text(14, y + 32, sub, 12, MUTED)
        x = X0
        for kind, ms, label in segs:
            w = ms * K
            fill, stroke = fills[kind]
            f.rect(x, y, w, 30, stroke, fill, 3, 1.5)
            if w >= 52:
                f.text(x + w / 2, y + 20, label or '%s %d' % (kind, round(ms)), 12, INK, 700, 'middle')
            else:
                f.text(x + w / 2, y + 46, '%s %d' % (kind, round(ms)), 11, MUTED, 700, 'middle')
            x += w
        f.line(x, y - 6, x, y + 36, VERM, 2.5)
        f.text(x + 8, y + 12, 'latency %d ms' % total, 12, VERM, 700)
        f.text(x + 8, y + 26, 'clock stops, then', 11, MUTED)
        f.text(x + 8, y + 39, 'draw, write, show', 11, MUTED)
        if why:
            f.text(x + 8, y + 54, why, 11, BROWN, 700)
    f.line(X0, 54, X0, 184, INK, 1.5, '3 3')
    f.text(X0 - 6, 52, 't0: clock starts before read()', 11, MUTED, 400, 'start')
    for ms in range(0, 401, 100):
        f.line(X0 + ms * K, 190, X0 + ms * K, 196, MUTED, 1.2)
        f.text(X0 + ms * K, 210, '%d ms' % ms, 11, MUTED, 400, 'middle')
    f.line(10, 222, 990, 222, '#e2e8f0', 1.5, '3 4')
    f.text(14, 236, 'Frames per second: where the frames go', 14, INK, 700)
    K2 = 25
    f.text(14, 278, 'file mode', 13, INK, 700)
    f.rect(X0, 260, 17.3 * K2, 30, BLUE, '#cfe6f8', 3, 1.5)
    f.text(X0 + 17.3 * K2 / 2, 280, 'detected 17.3 fps', 12, INK, 700, 'middle')
    f.text(X0 + 17.3 * K2 + 10, 280, 'nothing is lost: the decoder waits (240 of 240)', 12, MUTED)
    f.text(14, 334, 'live mode', 13, INK, 700)
    f.text(X0 + 300, 308, 'the stream carries 24 fps (ffmpeg -re)', 12, MUTED, 400, 'middle')
    f.line(X0, 314, X0 + 24 * K2, 314, MUTED, 1.5)
    f.line(X0, 310, X0, 318, MUTED, 1.5)
    f.line(X0 + 24 * K2, 310, X0 + 24 * K2, 318, MUTED, 1.5)
    x = X0
    for ms, label, fill, stroke, text in ((16.0, 'detected 16.0', '#cfe6f8', BLUE, True), (1.5, '', '#fbe7b8', BROWN, False),
                                         (6.5, 'lost 6.5', '#fbdcc8', VERM, True)):
        f.rect(x, 320, ms * K2, 30, stroke, fill, 3, 1.5)
        if text:
            f.text(x + ms * K2 / 2, 340, label, 12, INK, 700, 'middle')
        x += ms * K2
    f.line(X0 + 16.75 * K2, 350, X0 + 16.75 * K2, 358, BROWN, 1.5)
    f.text(X0 + 16.75 * K2, 372, '1.5 evicted from inq (counted as "dropped")', 11, BROWN, 700, 'middle')
    f.text(X0 + 24 * K2 + 12, 332, 'silent: the appsink discards', 12, VERM, 700)
    f.text(X0 + 24 * K2 + 12, 347, 'them, no counter sees it', 12, MUTED)
    f.text(14, 408, 'Bare read() loop on the same stream, no NPU:  drop=true max-buffers=1 → 19.1 fps   ·   drop=true max-buffers=2 → 23.7 fps   ·   '
                    'no drop (max-buffers=2 or 30) → 24 fps.', 12, MUTED)
    f.text(14, 426, 'Kernel UDP buffer: asked 4 MB, granted 416 KB (net.core.rmem_max = 212992) = 1.1 s of 3 Mbit/s video; it matters only if the whole pipeline stalls.', 12, MUTED)
    f.text(14, 452, 'Live numbers: one 7.5 s run, 120 detected + 11 evicted + about 49 discarded = 180 frames sent. File numbers: the L09 reference run (step 1).', 12, MUTED)
    return f.html()


def figure_gop():
    f = Fig('l09c', 240, 'Joining a stream late: where a receiver can start',
            'A decoder can only start at an IDR frame, a full picture that comes with the SPS and PPS headers. A receiver that joins at '
            'frame 160 must wait for the next one. test_live.mp4 has an IDR frame every 24 frames, so it waits 8 frames, 0.3 s, and never '
            'more than 1 s. test.mp4 has IDR frames only at frames 0, 44 and 137, so it waits 80 frames, 3.3 s, for the loop to restart.')
    f.text(14, 24, 'Where can a late receiver start? Only at an IDR frame (sent with SPS + PPS). Example: it joins at frame 160.',
           13, INK, 700)
    X0, K = 220, 3.0
    for y, name, sub, idr, nxt, msg in (
            (62, 'test_live.mp4', 'IDR every 24 frames', list(range(0, 240, 24)), 168, 'starts after 8 frames (0.3 s); never more than 1 s'),
            (128, 'test.mp4', 'IDR at frames 0, 44, 137', [0, 44, 137], 240, 'waits 80 frames (3.3 s) for the loop to restart')):
        f.text(14, y + 6, name, 13, INK, 700, mono=True)
        f.text(14, y + 23, sub, 12, MUTED)
        f.rect(X0, y - 4, 240 * K, 18, SLATE, '#eef2f7', 2, 1)
        for i in idr:
            f.rect(X0 + i * K, y - 10, 4, 30, INK, INK, 0, 0)
        f.rect(X0 + 240 * K, y - 10, 4, 30, INK, INK, 0, 0)
        jx, nx = X0 + 160 * K, X0 + nxt * K
        f.line(jx, y - 14, jx, y + 24, VERM, 3)
        f.add(f'<path d="M{jx:g} {y + 32} H{nx:g}" stroke="{VERM}" stroke-width="2.5" fill="none" '
              f'marker-end="url(#{f.name}-bad)"/>')
        f.text(X0 + 120 * K, y + 50, msg, 12, VERM, 700, 'middle', halo=True)
    for s in range(11):
        f.line(X0 + s * 24 * K, 184, X0 + s * 24 * K, 190, MUTED, 1.2)
        f.text(X0 + s * 24 * K, 204, '%d s' % s, 11, MUTED, 400, 'middle')
    f.text(X0 + 240 * K + 8, 74, 'loop', 11, MUTED)
    f.text(X0 + 240 * K + 8, 140, 'loop', 11, MUTED)
    f.legend(14, 226, [('fill', INK, 'IDR frame (a decoder can start here)'), ('box', SLATE, 'P frames (need earlier frames)'),
                       ('arrow', 'bad', 'receiver waiting')])
    return f.html()


FIGURE_LOCAL = figure_local()
FIGURE_LIVE = figure_live()
FIGURE_TIMING = figure_timing()
FIGURE_GOP = figure_gop()


LAB = dict(
    num=9, file='L09_streams.html', title='MP4 files and live streams: decode, detect, record, re-stream',
    zh='MP4 文件与实时流：硬件解码、检测、录制与推流',
    goal=P('Run YOLO on a whole MP4 with hardware decode, record an annotated MP4 with the hardware encoder, and handle a <b>live</b> stream that the PC pushes to '
           'the board over UDP — including joining a stream that is already running, a stream that stops, and sending the annotated video back out.'),
    outline=['Who does what: GStreamer (files, codecs, network) and OpenCV (pixels), joined by <code>appsink</code> and <code>appsrc</code>',
             'File mode (backpressure, every frame) vs live mode (newest frame wins): the queues, who sets the pace, and where the latency comes from',
             'Recording: OpenCV VideoWriter → GStreamer → <code>mpph264enc</code> (NV12 only)',
             'Live stream: MPEG-TS over UDP, pushed from WSL through Windows NAT',
             'Showing the boxes on the HDMI desktop (<code>--show</code>, <code>cv2.imshow</code>)',
             'Joining late: IDR frames, SPS/PPS, GOP length',
             'Silent streams, latency, and sending the result back (<code>--udp-out</code>)'],
    background=(
        P('<b>Where does this lab start?</b> <a href="L02_video_decode.html">L02</a> decoded video on the VPU and <a href="L04_npu_python.html">L04</a> ran the NPU. '
          '<code>py/detect.py</code> joins them: it reads a video, detects objects in every frame, and writes or shows the result. '
          'Two libraries do the video work, and both live <b>inside the same Python process</b>: <b>GStreamer</b> opens files and streams, decodes and encodes; '
          '<b>OpenCV</b> keeps a frame as a numpy array and draws on it. Your Python code only connects them.'),
        '<span id="fig-local"></span>',
        READ('Read it like three lines of text. The top band goes left to right (GStreamer decodes, OpenCV reads the frame), the middle band goes right to left '
             '(your threads and queues), the bottom band goes left to right (OpenCV hands the frame back, GStreamer encodes). Numbers 1 to 6 are the order a frame travels. '
             'Brown boxes are queues: each square is one frame, orange means a frame is waiting. The thick-bordered boxes, <code>appsink</code> and <code>appsrc</code>, are the doors '
             'between GStreamer and OpenCV. A grey chip means a chip does the work (VPU or NPU). The dashed box on the left is the HDMI desktop, which step 1 does not use.'),
        FIGURE_LOCAL,
        P('<b>A frame crosses from one library to the other twice, and each door has a buffer.</b> <code>cv2.VideoCapture(text, cv2.CAP_GSTREAMER)</code> builds the decode pipeline 管线 from a text such as '
          '<code>filesrc ! qtdemux ! … ! appsink</code>, a chain of small <i>elements</i> 元素 joined by <code>!</code>. OpenCV looks for the element named <b>appsink</b> in your text and keeps your '
          '<code>max-buffers=</code> (it sets 1 only when you wrote none); <code>read()</code> waits until one frame can be pulled out (1 → 2). '
          '<code>cv2.VideoWriter(text, cv2.CAP_GSTREAMER, …)</code> is the mirror image: <code>write()</code> pushes a frame into <b>appsrc</b>, which OpenCV sets to <code>block=1</code> '
          '(<code>write()</code> waits when the encoder is behind), and it stamps the frame with <i>frame number ÷ fps</i>, not with the real time (5 → 6). '
          'Both facts come from the OpenCV 4.2.0 source, <code>cap_gstreamer.cpp</code>.'),
        BOX('tip', 'Why GStreamer for the video and OpenCV for the pixels?',
            P('Each library does what works on this board. OpenCV\'s own FFmpeg reader returned only 38 to 47 of the 240 frames of <code>test.mp4</code> '
              '(<a href="L02_video_decode.html">L02</a>); GStreamer with the VPU element <code>mppvideodec</code> returns all 240.')
            + UL(['The decoder\'s own pixel layout is <b>NV12</b>. Asking GStreamer for BGR directly failed or ran at about 1 fps here, so the appsink delivers NV12 and '
                  '<code>cv2.cvtColor</code> converts it on the CPU.',
                  'The encoder <code>mpph264enc</code> also wants NV12, so <code>videoconvert</code> converts the drawn BGR frame back (see the warning in step 1).',
                  '<code>--size 1280x720</code> scales inside the decoder: <code>test.mp4</code> is 1920×1080, but the frames that reach OpenCV are already 1280×720.',
                  'Only decode, encode and the NPU are done by chips; converting, preparing and drawing are OpenCV and numpy on the CPU.'])),
        P('<b>What happens when the NPU is slower than the source?</b> In <b>file mode</b> (step 1) the queues fill up and push back: the reader waits, then the decoder waits, so every frame is processed '
          'and the NPU sets the speed. In <b>live mode</b> (cameras, UDP, <code>--realtime</code> files) the source cannot wait, so the newest frame wins and older frames are thrown away. '
          'Waiting costs latency; throwing away costs frames. The timing figure below puts numbers on both.'),
        P('<b>Steps 2 to 5 change only the ends of this chain.</b> The stages 1 to 6 stay the same, and so do the queues, but their settings change: the frames now come from the network (A), '
          'the appsink and the queue hold one frame and drop, and the result can also go to the HDMI screen (B) or back to the PC (C).'),
        '<span id="fig-live"></span>',
        READ('Same bands and same numbers 1 to 6 as the first figure. Letters A, B and C are boxes that only the live setup has. '
             '★ marks what differs from step 1: the socket buffer of <code>udpsrc</code>, the one-frame <code>appsink</code> that drops (<code>drop=true</code>), the one-frame <code>inq</code> that evicts, '
             'the 15 fps timestamps and the UDP output.'),
        FIGURE_LIVE,
        '<span id="fig-timing"></span>',
        P('<b>Where do the frames wait, and where are they lost?</b> The two modes run the same stages, so the whole difference sits in the queues. In file mode a frame waits about 256 ms behind the others; '
          'in live mode it waits about 31 ms, but about one frame in four never reaches Python.'),
        READ('Top: one frame from <code>t0</code>, just before <code>read()</code>, to the moment its result leaves the NPU workers; drawing, writing and showing come after the clock stops. '
             'Bottom: how many frames per second survive. All numbers are medians or counts measured on the board.'),
        FIGURE_TIMING,
        BOX('tip', 'The "dropped" counter does not show every loss',
            UL(['<code>detect.py</code> counts only what <code>inq</code> evicts. The appsink discards older frames silently, so <code>dropped</code> understates the loss: '
                'in the 7.5 s run it showed 11, while about 49 more frames never reached Python.',
                'With <code>drop=true max-buffers=1</code> even a bare read loop gets only 19 of 24 fps; <code>max-buffers=2</code> gets 23.7. A second slot would keep those frames at the price of up to one more frame of delay. '
                'The course keeps 1 (<code>nv12_tail()</code> in <code>py/sources.py</code>); measure before you change it.',
                '<code>udpsrc buffer-size=4194304</code> asks for 4 MB, but the kernel limit <code>net.core.rmem_max</code> is 212992, so the board grants 416 KB: about 1.1 s of this 3 Mbit/s video. '
                'It fills only if the whole pipeline stalls.',
                'The latency clock stops before drawing, so <code>latency_ms</code> does not include <code>write()</code>, <code>imshow</code> or the encoder.'])),
        '<span id="hdmi"></span>',
        P('<b>How do the boxes reach the HDMI screen? (B)</b> Stage 4 has already drawn them into the frame, so <code>--show</code> only has to display a picture. '
          '<code>cv2.imshow()</code> is OpenCV\'s window function; in the OpenCV 4.2 build on this board it uses GTK+ and talks to the X server 显示服务 <code>Xorg</code>. '
          '<code>detect.py</code> sets <code>DISPLAY=:0</code>, the desktop on the HDMI monitor, so an ordinary window opens there even when you started the program over ssh '
          '(the desktop must be logged in as <code>cat</code>). <code>cv2.waitKey(1)</code> lets the window refresh; <b>q</b> or Esc quits and the space bar pauses. '
          'For sliders and lists use Qt: <a href="L11_qt_python.html">L11</a> (Python) and <a href="L12_cpp.html">L12</a> (C++, <code>qt_yolo_cpp</code>). '
          'The C++ tool <code>yolo_cpp --show</code> uses <code>cv::imshow</code> as well.'),
        '<span id="fig-gop"></span>',
        READ('Why a receiver that joins late may wait: the black bars are IDR frames, the red line is the moment it joins, and the red arrow is how long it waits.'),
        FIGURE_GOP,
        BOX('tip', 'Why stream test_live.mp4 and not test.mp4?',
            P('A decoder can only start at an IDR frame, which comes with the SPS and PPS headers. <code>test.mp4</code> has IDR frames at 0, 44 and 137 only, '
              'so a receiver that joins after frame 137 waits until the loop restarts (up to 4.3 s; 3.2 s measured in hands-on step 3). '
              '<code>test_live.mp4</code> was re-encoded on WSL with an IDR every 24 frames (<code>-g 24 -keyint_min 24 -sc_threshold 0</code>): the first frame arrives in about 0.7 s.')
            + UL(['Start the receiver first, then the sender: the receiver then sees the very first IDR.',
                  'With MPEG-TS input, <code>h264parse</code> must output whole frames (<code>alignment=au</code>), or <code>mppvideodec</code> outputs nothing.'])),
        KEYWORDS(['<b>GStreamer</b> 流媒体框架: a library that builds a <b>pipeline</b> 管线 from small <b>elements</b> 元素 joined by <code>!</code>; here it reads, decodes, encodes and moves video over the network.',
                  '<b>OpenCV</b>: here it opens those pipelines (<code>VideoCapture</code>, <code>VideoWriter</code>), converts NV12 to BGR and draws the boxes; a frame is a numpy array.',
                  '<b>appsink / appsrc</b>: the last and the first element of a pipeline that belong to your program: <code>read()</code> takes frames out of appsink, <code>write()</code> puts frames into appsrc. '
                  'An appsink keeps <code>max-buffers</code> frames; when it is full, <code>drop=true</code> discards the oldest and <code>drop=false</code> makes the decoder wait.',
                  '<b>backpressure</b> 背压: when a queue is full, the stage in front of it must wait, so the slowest stage sets the speed and nothing is lost (file mode).',
                  '<b>queue / buffer</b> 队列 / 缓冲: frames waiting between two stages; every frame in it adds about one frame time of latency.',
                  '<b>latency_ms</b> 延迟: in <code>detect.py</code>, the time from just before <code>read()</code> until the result leaves the NPU workers; drawing, writing and showing are not included.',
                  '<b>PTS</b> 时间戳: the presentation time stamped on each frame; OpenCV\'s writer computes it as frame number ÷ fps, whatever the real speed.',
                  '<b>demux / mux</b> 解复用 / 封装: demux splits a container 容器 (MP4, MPEG-TS) into its video stream; mux packs a stream into a container.',
                  '<b>NV12 / BGR</b>: NV12 is the decoder\'s own pixel layout (<a href="L02_video_decode.html">L02</a>); BGR, three bytes per pixel, is the layout OpenCV draws on.',
                  '<b>VPU</b>: the chip block that decodes and encodes H.264 (Rockchip MPP); the NPU is the separate block that runs the neural network.',
                  '<b>MPEG-TS</b>: a container made of 188-byte packets, designed for streaming; 7 of them fit one 1316-byte UDP datagram.',
                  '<b>IDR / GOP</b>: an IDR frame is a full picture a decoder can start from; a GOP is the group of frames from one IDR to the next.',
                  '<b>SPS / PPS</b>: small H.264 headers with the stream settings (size, profile); the decoder needs them before the first IDR.',
                  '<b>UDP</b>: a network protocol with no connection and no retries: low delay, but lost packets stay lost.',
                  '<b>-re</b>: ffmpeg reads the file at its own frame rate, like a camera, instead of as fast as possible.'])),
    steps=(
        STEP(1, 'A whole file, recorded with the hardware encoder',
             P('This is the <a href="#fig-local">first figure</a>: stages 1 to 6, all on the board. There is no <code>--show</code>, so nothing is drawn on the screen and it also works over ssh.'),
             CMD('board', '''cd ~/claude-lab/app
python3 py/detect.py assets/test.mp4 --size 1280x720 --workers 2 --record results/l09/movie.mp4 --out results/l09/movie
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,avg_frame_rate -of compact results/l09/movie.mp4'''),
             OUT(ref('L09_streams.txt', '--record results/l09/movie.mp4', drop=r'^model') + '\n' + ref('L09_streams.txt', 'ffprobe')),
             P('All 240 frames, 17 fps of detection on a 24 fps file, and a playable 1280×720 H.264 file at the original 24 fps. Latency is large in file mode because '
               'frames wait in the queue; it is not meaningful here. Copy <code>results/l09/movie.mp4</code> to Windows and play it.'),
             IMG('samples/images/l09_movie.jpg', 'Frame 4 of results/l09/movie.mp4 (board output, yolov8n): the rocks are labelled "sheep" 0.56–0.59 — '
                 'false positives of a COCO model on cartoon content. <code>--conf 0.6</code> removes these three; the cartoon bird later in the clip scores 0.76 (L11 screenshot).', 560),
             BOX('warn', 'Encoder input must be NV12', P('<code>appsrc ! video/x-raw,format=BGR ! mpph264enc</code> stops at once with <code>Internal data stream error</code> on this image. '
                 '<code>videoconvert</code> to NV12 in front of the encoder works (and costs little from normal memory).'))),
        STEP(2, 'The PC pushes a live stream to the board',
             P('In the <a href="#fig-live">live figure</a> this is A → 1 → 2 → 3 → 4: no screen, no output yet. Start the receiver first, then the sender <b>within about 15 s</b>: '
               'the board command ends by itself after <code>--seconds 40</code>, and a sender that starts later is never received (the board prints <code>first frame never arrived</code>). '
               'The sender cannot stop the board; it stops by itself after <code>timeout 10</code>. In a demo leave out <code>--seconds</code> / <code>timeout</code>.'),
             CMD('board', '''python3 py/detect.py udp://:5000 --workers 2 --seconds 40'''),
             CMD('wsl', '''cd /mnt/d/RockChip/opencv_study/claude_lab
timeout 10 bash host/push_stream.sh            # app/assets/test_live.mp4 -> udp://192.168.3.45:5000'''),
             REF('L09_streams.txt', 'push_stream', title='Board output (Windows VPN was on; WSL -> board UDP still works)'),
             P('The captured output above used <code>--seconds 16</code> because the capture script starts both sides together; typing by hand needs the longer window. '
               'WSL sits behind Windows\' NAT: WSL can <b>send</b> to the board, but the board cannot open a connection to WSL. That is why the PC pushes (UDP) instead of the board pulling (RTSP/HTTP from WSL). '
               'The <code>waiting</code> line appears after the sender stopped: a UDP stream has no "end", so the program prints a hint every 3 s until <code>--seconds</code> or Ctrl+C.')),
        STEP(3, 'Join a live stream late — why the encoder settings matter',
             P('Without the PC: <code>scripts/loopback_stream.sh</code> sends the same packets to 127.0.0.1. The sender starts in the background and the receiver 4 s later, once with each file. '
               '<b>Paste the whole block at once</b>: the sender lives only 14 s, and Python plus the model need about 4 s more to start, so the receiver really joins about 8 s after the sender; typing the lines one by one can be too slow. '
               '<code>&lt;/dev/null</code> keeps the background <code>ffmpeg</code> away from the terminal: in an interactive ssh or serial shell it would otherwise be stopped by the terminal and send no packet (the receiver then prints <code>first frame never arrived</code>).'),
             CMD('board', '''bash scripts/loopback_stream.sh assets/test.mp4 5000 14 >/dev/null 2>&1 </dev/null & sleep 4
python3 py/detect.py udp://:5000 --seconds 8 | grep -E '^(waiting|frames|first)'; wait
echo ---
bash scripts/loopback_stream.sh assets/test_live.mp4 5000 14 >/dev/null 2>&1 </dev/null & sleep 4
python3 py/detect.py udp://:5000 --workers 2 --seconds 8 | grep -E '^(frames|first|throughput|latency)'; wait'''),
             OUT(ref('L09_streams.txt', 'loopback_stream.sh assets/test.mp4 ') + '\n---\n' + ref('L09_streams.txt', 'loopback_stream.sh assets/test_live.mp4')),
             P('3.2 s vs 0.7 s to the first frame. Three more runs on the board gave 2.8, 2.8 and 4.6 s for <code>test.mp4</code>, and 0.7 s for <code>test_live.mp4</code>; '
               'the <code>waiting</code> line only appears when the wait is longer than 3 s. Count the IDR frames yourself:'),
             CMD('board', '''for f in assets/test.mp4 assets/test_live.mp4; do
  echo "$f: $(ffmpeg -v error -i $f -c copy -bsf:v h264_mp4toannexb -f h264 - | python3 -c "import sys,re; d=sys.stdin.buffer.read(); print(sum(1 for m in re.finditer(b'\\x00\\x00\\x01', d) if d[m.end()] & 31 == 5), 'IDR')")"
done'''),
             OUT('''assets/test.mp4: 3 IDR
assets/test_live.mp4: 10 IDR'''),
             P('<code>test_live.mp4</code> was made on WSL with <code>-g 24 -keyint_min 24 -sc_threshold 0</code> (x264, 1280×720, 3 Mbit/s). '
               'Note that <code>ffprobe ... key_frame</code> marked all 240 frames of <code>test.mp4</code> as key frames — count NAL type 5 instead. '
               'A receiver that is started <b>before</b> the sender always gets the first IDR.')),
        STEP(4, 'Send the annotated video back out',
             CMD('board', '''python3 py/detect.py udp://:5000 --workers 2 --udp-out 127.0.0.1:5600 --seconds 20'''),
             P('This adds stages 5 and 6 and box C of the <a href="#fig-live">live figure</a>. <code>--udp-out host:port</code> encodes the annotated frames with <code>mpph264enc</code> and sends MPEG-TS (7 TS packets per datagram). '
               'Checked on the board with a small socket counter on port 5600: 10 s of detection produced 1461 datagrams of exactly 1316 bytes (1.9 MB). '
               'Sending to the PC goes to the Windows host address (the board saw packets from <code>192.168.3.43</code>), and needs a player on Windows (VLC: <i>Media → Open Network Stream → udp://@:5600</i>) and a firewall rule.')),
        STEP(5, 'Play a file "as if live"',
             CMD('board', '''python3 py/detect.py assets/test.mp4 --size 1280x720 --realtime --workers 2 --show      # on the HDMI desktop'''),
             P('<code>--realtime</code> turns on <code>appsink sync=true drop=true</code>: the file plays at 24 fps and late frames are dropped, exactly like a camera. Compare the '
               '<code>dropped</code> count and latency with step 1. <code>--show</code> is box B of the <a href="#fig-live">live figure</a>: <a href="#hdmi">how the frame reaches the HDMI screen</a>.'))),
    tips=['<code>h264parse ! video/x-h264,alignment=au</code> is required for MPEG-TS input: with <code>alignment=nal</code> <code>mppvideodec</code> accepts data but never outputs a frame.',
          'OpenCV\'s GStreamer <code>open()</code> blocks until the first data arrives; <code>py/sources.py</code> opens network sources inside the reader thread so <code>--seconds</code> and Ctrl+C still work.',
          'For ffmpeg raw output use <code>-vsync 0</code>; for pushing use <code>-re</code> (real-time pace) and <code>-c copy</code> (no re-encoding).',
          'RTSP cameras: <code>python3 py/detect.py rtsp://user:pass@ip:554/stream</code> (H.264). The board is the client there, so it works with any camera on the LAN.',
          'Lowest latency comes from: few buffers everywhere, newest-frame policy, decoder scaling (<code>--size</code>), IDR intervals of ~1 s, and no B-frames in the source.'],
    questions=[
        ('Why does the live run report "dropped" frames but the file run does not?',
         P('File mode never lets a queue overflow: when <code>inq</code> (4 slots) is full the reader waits, then the appsink (2 slots) fills and the decoder waits, so every frame is processed (0 dropped) '
           'but each one waits about 256 ms (latency 399 ms). A live source cannot wait, so the newest frame wins: <code>inq</code> has 1 slot and evicts the old frame (<code>dropped += 1</code>), '
           'and the appsink (<code>drop=true max-buffers=1</code>) discards frames too, silently. Latency stays near 155 ms, but <code>dropped</code> counts only the first kind.')),
        ('A receiver starts 4 s after the sender of <code>test.mp4</code>. Why does it see nothing for ~3 s?',
         P('It must wait for the next IDR frame with SPS/PPS; test.mp4 has only 3 in 240 frames, so the next one comes when the file loops.')),
        ('Why does the board not pull the stream from WSL with RTSP?',
         P('WSL2 is behind Windows NAT: the board cannot open connections to WSL (without port forwarding). WSL → board works, so the PC pushes.')),
        ('What changes in the pipeline between <code>--record</code> and <code>--udp-out</code>?',
         P('Only the muxer and sink: <code>mp4mux ! filesink</code> vs <code>mpegtsmux alignment=7 ! udpsink</code>. MP4 needs a clean end (EOS) to write its index; MPEG-TS does not.')),
        ('In step 1, which of the six stages belong to GStreamer, to OpenCV and to your own threads?',
         P('GStreamer: 1 (decode pipeline) and 6 (encode pipeline). OpenCV: 2 (<code>read()</code> and <code>cvtColor</code>), 4 (draw) and 5 (<code>write()</code>). '
           'Your threads: 3 (queue and NPU workers, which call OpenCV for the input preparation). The frame passes through <code>appsink</code> (1 → 2) and <code>appsrc</code> (5 → 6).')),
        ('Step 1 never opens a window. What do you add to see the boxes on the HDMI monitor, and where does it happen?',
         P('Add <code>--show</code>. After stage 4, <code>cv2.imshow</code> sends the already drawn frame to a GTK window on the Xorg desktop <code>:0</code> (box B in the live figure); '
           '<code>detect.py</code> sets <code>DISPLAY=:0</code> itself.'))],
    interview=[
        ('Design a low-latency video analytics pipeline for an edge box receiving a network camera.',
         P('RTSP/UDP in, hardware decode with scaling, newest-frame queue of depth 1, NPU workers with their own contexts, post-processing in parallel, '
           'results drawn/sent asynchronously; encoder in hardware; measure capture-to-display latency and drops, not just fps. Ask the camera for short GOPs.')),
        ('A client complains the stream takes 5–10 s to appear. Cause and fix?',
         P('The receiver waits for an IDR: long GOP or IDR only at start. Fix on the sender (GOP ~1 s, repeat SPS/PPS) or start receivers before senders; '
           'also check jitter buffers (rtspsrc latency).'))],
    files=['<code>app/py/detect.py</code> (<code>--record</code>, <code>--udp-out</code>, <code>--realtime</code>) · <code>app/py/sources.py</code> · <code>app/py/pipeline.py</code>',
           '<code>host/push_stream.sh</code> (WSL) · <code>app/scripts/loopback_stream.sh</code> (board) · <code>app/assets/test_live.mp4</code> (GOP 24)'],
    done=['You recorded an annotated MP4 and played it on Windows',
          'You can say which of the six stages in step 1 are GStreamer, OpenCV or your own threads',
          'The PC pushed a stream and the board detected on it',
          'You can explain the 3.2 s vs 0.7 s join time with IDR frames'],
)
