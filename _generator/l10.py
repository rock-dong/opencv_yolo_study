from lib import *

# Colour-blind friendly: CPU and NPU bars differ in brightness (light vs mid grey, as LAYER 'app' / 'hw' in svg.py), and every
# bar carries a text label; waiting is a hatched bar with a dashed outline and the word "wait".
CPU_STROKE, CPU_FILL = LAYER['app'][0], LAYER['app'][1]
NPU_STROKE, NPU_FILL = LAYER['hw'][0], LAYER['hw'][1]
def _hatch(pid):
    return (f'<defs><pattern id="{pid}" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<rect width="7" height="7" fill="#ffffff"/><line x1="0" y1="0" x2="0" y2="7" stroke="#9ca3af" stroke-width="2.2"/>'
            '</pattern></defs>')


WAIT_HATCH = _hatch('l10-wait')


def _bar(f, x0, k, y, a, b, kind, label='', pat='l10-wait'):
    x, w = x0 + a * k, (b - a) * k
    if kind == 'cpu':
        f.rect(x, y, w, 24, CPU_STROKE, CPU_FILL, 3, 1.5)
        f.text(x + w / 2, y + 16, label, 11, BLACK, 700, 'middle')
    elif kind == 'npu':
        f.rect(x, y, w, 24, NPU_STROKE, NPU_FILL, 3, 1.5)
        f.text(x + w / 2, y + 16, label, 11.5, BLACK, 700, 'middle')
    else:
        f.rect(x, y, w, 24, NPU_STROKE, f'url(#{pat})', 3, 1.3, '4 3')
        f.text(x + w / 2, y + 16, 'wait', 11, BLACK, 600, 'middle', halo=True)


def figure():
    f = Fig('l10', 668, 'Threads, queues and why two workers keep the single NPU core busy',
            'The reader thread puts frames into an input queue: for live sources one slot where the newest frame replaces the old '
            'one, for files two per worker. Each worker thread has its own RKNN context and runs all three stages on its own frame: '
            'prepare (letterbox, BGR to RGB), the NPU call, and post-processing (decode the six output tensors, threshold, NMS). '
            'The workers are not split by stage. The results are put back in frame order and drawn, shown or recorded. Latency is '
            'the time from reading a frame to having its result. In the schematic timeline one worker leaves the NPU idle while it '
            'prepares and post-processes; with two workers the CPU work of one overlaps the NPU time of the other, so the NPU is '
            'busy all the time. In the timeline, CPU bars are light and labelled pre or post, NPU bars are darker and labelled NPU, '
            'and waiting bars are hatched with a dashed outline and labelled wait, so colour is not needed to read it.')
    f.add(WAIT_HATCH)
    f.box(14, 106, 112, 60, 'reader thread', ['camera, file,', 'or UDP'], BLUE, center=True, tsize=13, lsize=11.5, pad=8)
    f.arrow([(126, 136), (156, 136)], 'data', n=1, at=(141, 112))
    f.box(156, 96, 116, 80, 'input queue', ['live: 1 slot,', 'newest wins', 'file: 2 × workers'], PURPLE, center=True, tsize=13,
          lsize=11.5, pad=8)
    f.arrow([(272, 120), (295, 120), (295, 85), (318, 85)], 'data', r=5)
    f.arrow([(272, 152), (295, 152), (295, 187), (318, 187)], 'data', r=5)
    f.text(348, 27, 'two worker threads: each takes whole frames and runs all three stages', 12.5, INK, 700)
    f.badge(318, 40, 2)
    for i, ly in enumerate((40, 142), 1):
        f.rect(318, ly, 364, 90, BLUE, '#f1f7fc', 9, 2)
        f.text(330, ly + 19, 'worker %d' % i, 13, INK, 700)
        f.text(398, ly + 19, '· own RKNN context', 12, MUTED)
        cy = ly + 28
        f.box(326, cy, 104, 54, 'prepare', ['letterbox 640', 'BGR → RGB'], CPU_STROKE, CPU_FILL, center=True, tsize=13, lsize=11,
              pad=6, tcolor=BLACK, lcolor=LAYER['app'][3])
        f.box(448, cy, 104, 54, 'NPU', ['rknn_run', 'thread waits'], NPU_STROKE, NPU_FILL, center=True, tsize=13, lsize=11, pad=6,
              tcolor=BLACK, lcolor=LAYER['hw'][3])
        f.box(570, cy, 104, 54, 'post-process', ['decode 6 tensors', 'NMS → boxes'], CPU_STROKE, CPU_FILL, center=True, tsize=13,
              lsize=11, pad=6, tcolor=BLACK, lcolor=LAYER['app'][3])
        f.text(439, cy + 32, '›', 20, MUTED, 700, 'middle')
        f.text(561, cy + 32, '›', 20, MUTED, 700, 'middle')
    f.text(500, 252, 'Both workers run the same chain on different frames. There is no separate "pre-process worker" or "post-process worker".',
           12.5, INK, 600, 'middle')
    f.arrow([(682, 85), (704, 85), (704, 125), (726, 125)], 'data', r=5)
    f.arrow([(682, 187), (704, 187), (704, 147), (726, 147)], 'data', r=5)
    f.box(726, 106, 122, 60, 'reorder', ['by sequence number'], PURPLE, center=True, tsize=13, lsize=11.5, pad=8)
    f.arrow([(848, 136), (880, 136)], 'data', n=3, at=(864, 112))
    f.box(880, 106, 110, 60, 'draw · show', ['record · stream'], BLUE, center=True, tsize=13, lsize=11.5, pad=8)
    f.add(f'<path d="M70 172 V272 H935 V172" fill="none" stroke="{VERM}" stroke-width="2"/>')
    f.text(502, 292, 'latency = time from reading a frame to having its result (what you see on the screen)', 12.5, VERM, 700,
           'middle')
    # timelines (schematic)
    f.line(10, 310, 990, 310, '#e2e8f0', 1.5, '3 4')
    f.text(14, 334, 'Schematic timeline, 240 ms (NPU ≈ 40 ms per frame; prepare and post-process on the CPU)', 13, INK, 700)
    X0, K = 150, 3.4
    one = {'worker 1': [(0, 12, 'cpu'), (12, 52, 'npu'), (52, 66, 'cpu'), (66, 78, 'cpu'), (78, 118, 'npu'), (118, 132, 'cpu'),
                        (132, 144, 'cpu'), (144, 184, 'npu'), (184, 198, 'cpu'), (198, 210, 'cpu'), (210, 240, 'npu')]}
    two = {'worker 1': [(0, 12, 'cpu'), (12, 52, 'npu'), (52, 66, 'cpu'), (66, 78, 'cpu'), (78, 92, 'wait'), (92, 132, 'npu'),
                        (132, 146, 'cpu'), (146, 158, 'cpu'), (158, 172, 'wait'), (172, 212, 'npu'), (212, 226, 'cpu'),
                        (226, 238, 'cpu')],
           'worker 2': [(6, 18, 'cpu'), (18, 52, 'wait'), (52, 92, 'npu'), (92, 106, 'cpu'), (106, 118, 'cpu'), (118, 132, 'wait'),
                        (132, 172, 'npu'), (172, 186, 'cpu'), (186, 198, 'cpu'), (198, 212, 'wait'), (212, 240, 'npu')]}
    y = 352
    for title, rows, note in (('1 worker', one, 'NPU idle while the worker prepares and post-processes → one result every ~66 ms'),
                              ('2 workers', two, 'CPU work overlaps the other worker\'s NPU time → NPU never idle, one result every ~40 ms')):
        f.text(14, y + 16, title, 13.5, INK, 700)
        for name, segs in rows.items():
            y += 30
            f.text(140, y + 17, name, 12, MUTED, 400, 'end')
            step = 0
            for a, b, kind in segs:
                if kind == 'cpu':       # CPU bars alternate: prepare of a frame, then post-process of it
                    _bar(f, X0, K, y, a, b, kind, ('pre', 'post')[step % 2])
                    step += 1
                else:
                    _bar(f, X0, K, y, a, b, kind, 'NPU')
        y += 30
        f.text(140, y + 17, 'NPU core', 12, INK, 700, 'end')
        f.rect(X0, y, 240 * K, 24, NPU_STROKE, '#f5f6f8', 3, 1)
        for name, segs in rows.items():
            for a, b, kind in segs:
                if kind == 'npu':
                    _bar(f, X0, K, y, a, b, kind, name.replace('worker ', 'w'))
        t = 0
        for a, b in sorted((a, b) for segs in rows.values() for a, b, kind in segs if kind == 'npu') + [(240, 240)]:
            if a - t > 12:      # a gap longer than the start-up: the NPU core really sits idle
                f.text(X0 + (t + a) / 2 * K, y + 16, 'idle', 11.5, BLACK, 600, 'middle')
            t = max(t, b)
        f.text(X0 + 240 * K, y + 44, note, 12, INK, 700, 'end')
        y += 52
    for ms in range(0, 241, 40):
        f.line(X0 + ms * K, y - 4, X0 + ms * K, y + 2, MUTED, 1.2)
        f.text(X0 + ms * K, y + 16, '%d ms' % ms, 11, MUTED, 400, 'middle')
    lx = 14
    for stroke, fill, dash, txt in ((CPU_STROKE, CPU_FILL, None, 'CPU (light): pre = prepare, post = post-process'),
                                    (NPU_STROKE, NPU_FILL, None, 'NPU (darker grey): rknn_run'),
                                    (NPU_STROKE, 'url(#l10-wait)', '4 3', 'wait (hatched, dashed): waiting for the NPU')):
        f.rect(lx, y + 28, 26, 16, stroke, fill, 3, 1.5, dash)
        f.text(lx + 34, y + 40.5, txt, 12, MUTED)
        lx += 34 + tw(txt, 12) + 26
    return f.html()


def figure_reorder():
    f = Fig('l10b', 692, 'Why the results are put back in frame order: two workers can finish out of order',
            'Top: two consecutive frames, number 10 and 11, on the two workers. Worker 1 has the busy scene number 10, whose post-process '
            'is long. Worker 2 has the empty frame number 11, whose post-process is short. Both use the NPU one after the other, but '
            'number 11 reaches the output queue first and number 10 second. Bottom: three snapshots of the reorder buffer in the main '
            'thread. First number 11 arrives and is held back because the counter nxt waits for number 10. Then number 10 arrives, and '
            'numbers 10 and 11 are handed to draw, show and record in this order. The code of results() and the effect of not '
            'reordering are shown below the snapshots.')
    f.add(_hatch('l10b-wait'))
    X0, K = 150, 6
    f.text(14, 24, 'Two consecutive frames on the two workers (schematic, time in ms)', 13.5, INK, 700)
    f.text(14, 43, '#10 and #11 are sequence numbers: a worker stamps one on every frame it takes from the input queue (under a lock).',
           12, MUTED)
    f.text(14, 60, '#10 is a busy scene (15 people → long NMS); #11 is an empty frame (0 boxes → the post-process is fast).', 12, MUTED)
    y1, y2, y3, yq = 78, 112, 146, 192
    for name, y, col, wt in (('worker 1', y1, MUTED, 400), ('worker 2', y2, MUTED, 400), ('NPU core', y3, INK, 700)):
        f.text(140, y + 17, name, 12, col, wt, 'end')
    f.rect(X0, y3, 125 * K, 24, NPU_STROKE, '#f5f6f8', 3, 1)
    P_ = 'l10b-wait'
    _bar(f, X0, K, y1, 0, 12, 'cpu', 'pre #10')
    _bar(f, X0, K, y1, 12, 52, 'npu', 'NPU #10')
    _bar(f, X0, K, y1, 52, 112, 'cpu', 'post #10 · long NMS')
    _bar(f, X0, K, y2, 6, 18, 'cpu', 'pre #11')
    _bar(f, X0, K, y2, 18, 52, 'wait', pat=P_)
    _bar(f, X0, K, y2, 52, 92, 'npu', 'NPU #11')
    _bar(f, X0, K, y2, 92, 100, 'cpu', 'post')
    _bar(f, X0, K, y3, 12, 52, 'npu', '#10')
    _bar(f, X0, K, y3, 52, 92, 'npu', '#11')
    x11, x10 = X0 + 100 * K, X0 + 112 * K
    f.line(x11, y2 + 24, x11, yq, MUTED, 1.5, '4 3')
    f.line(x10, y1 + 24, x10, yq, MUTED, 1.5, '4 3')
    f.text(140, yq + 17, 'outq (arrivals)', 12, INK, 700, 'end')
    for x, txt in ((x11, '1st  #11'), (x10, '2nd  #10')):
        f.rect(x - 32, yq, 64, 26, INK, '#ffffff', 5, 2)
        f.text(x, yq + 17.5, txt, 12, BLACK, 700, 'middle')
    f.text(x11 - 44, yq + 17.5, 'the results reach outq as #11, then #10: out of order', 12.5, VERM, 700, 'end')
    ya = 236
    for ms in range(0, 121, 20):
        f.line(X0 + ms * K, ya - 4, X0 + ms * K, ya + 2, MUTED, 1.2)
        f.text(X0 + ms * K, ya + 16, '%d ms' % ms, 11, MUTED, 400, 'middle')
    # the reorder buffer in the main thread
    f.line(10, 268, 990, 268, '#e2e8f0', 1.5, '3 4')
    f.text(14, 292, 'What the main thread does with them: the reorder buffer (a dictionary pending and a counter nxt)', 13.5, INK, 700)
    cy, ch, cw = 308, 192, 308

    def card(i, title, sub):
        x = (14, 346, 678)[i - 1]
        f.rect(x, cy, cw, ch, CPU_STROKE, '#f1f7fc', 9, 2)
        f.badge(x + 22, cy + 24, i)
        f.text(x + 42, cy + 29, title, 13, INK, 700)
        f._fit(title, 13, cw - 54, True)
        f.text(x + 16, cy + 52, sub, 11.5, MUTED, 400, mono=False)
        return x

    def slot(x, y, seq, state):
        if state == 'held':
            f.rect(x, y, 84, 46, CPU_STROKE, CPU_FILL, 5, 1.8)
            word = 'result'
        elif state == 'missing':
            f.rect(x, y, 84, 46, INK, '#ffffff', 5, 1.8, '5 3')
            word = 'missing'
        else:
            f.rect(x, y, 84, 46, '#94a3b8', '#ffffff', 5, 1.2, '2 3')
            word = 'not yet'
        f.text(x + 42, y + 20, '#%d' % seq, 13, BLACK if state != 'empty' else MUTED, 700, 'middle')
        f.text(x + 42, y + 37, word, 11.5, BLACK if state != 'empty' else MUTED, 600 if state != 'empty' else 400, 'middle')

    def nxt(x, text):
        f.add(f'<path d="M{x + 42} {cy + 120} l-7 9 h14 Z" fill="{BLACK}"/>')
        f.text(x + 54, cy + 129, text, 12, BLACK, 700)

    for i, (title, sub, states, nx, out1, out2) in enumerate((
            ('t = 100 ms: #11 arrives first', 'pending[11] = result', ('missing', 'held', 'empty'), 'nxt = 10: waiting for #10',
             'yield: nothing yet', '#11 is held back, because #10 is not here'),
            ('t = 112 ms: #10 arrives', 'pending[10] = result', ('held', 'held', 'empty'), 'nxt = 10 → 11 → 12',
             'yield: #10, then #11', 'both leave in frame order, pending is empty')), 1):
        x = card(i, title, sub)
        for k, st in enumerate(states):
            slot(x + 16 + k * 94, cy + 64, 10 + k, st)
        nxt(x + 16, nx)
        f.text(x + 16, cy + 158, out1, 13, INK, 700)
        f.text(x + 16, cy + 177, out2, 11.5, MUTED)
    x = card(3, 'What draw · show · record gets', 'the frames always come in frame order')
    for k, txt in enumerate(('#10', '#11')):
        f.rect(x + 16 + k * 120, cy + 64, 84, 46, INK, '#ffffff', 5, 2)
        f.text(x + 58 + k * 120, cy + 92, txt, 14, BLACK, 700, 'middle')
    f.arrow([(x + 102, cy + 87), (x + 134, cy + 87)], 'data')
    f.text(x + 16 + 240 + 6, cy + 92, '…', 16, MUTED, 700)
    f.text(x + 16, cy + 158, 'cost: #11 waited 12 ms', 13, INK, 700)
    f.text(x + 16, cy + 177, 'its latency includes the time held back', 11.5, MUTED)
    # code and the "without" box
    yc, hc = 516, 124
    f.rect(14, yc, 600, hc, CPU_STROKE, '#ffffff', 9, 2)
    f.text(28, yc + 24, 'results() in py/pipeline.py (simplified)', 12.5, INK, 700)
    code = ('pending[seq] = res          # park the result under its number',
            'while nxt in pending:       # is the next frame in line here?',
            '    res = pending.pop(nxt)  # yes: take it out ...',
            '    nxt += 1',
            '    yield res               # ... and hand it to draw · show')
    for k, ln in enumerate(code):
        f._fit(ln, 12.5, 570, False, True)
        f.text(28, yc + 46 + k * 18, ln, 12.5, BLACK, 400, mono=True)
    f.rect(634, yc, 352, hc, VERM, '#ffffff', 9, 2, '6 4')
    f.text(650, yc + 24, 'Without the reorder buffer', 12.5, INK, 700)
    for k, ln in enumerate(('draw · show would get #11, then #10:', '• the picture jumps back one frame',
                            '• the recorded video has its frames', '   in the wrong order')):
        f._fit(ln, 12, 320)
        f.text(650, yc + 48 + k * 19, ln, 12, MUTED if k else BLACK, 400 if k else 600)
    lx, ly = 14, 664
    for stroke, fill, dash, txt in ((CPU_STROKE, CPU_FILL, None, 'CPU (light)'),
                                    (NPU_STROKE, NPU_FILL, None, 'NPU (darker grey)'),
                                    (NPU_STROKE, 'url(#l10b-wait)', '4 3', 'wait (hatched, dashed)'),
                                    (CPU_STROKE, CPU_FILL, None, 'result held in pending (solid, "result")'),
                                    (INK, '#ffffff', '5 3', 'not here yet (dashed, "missing")')):
        f.rect(lx, ly, 26, 16, stroke, fill, 3, 1.5, dash)
        f.text(lx + 34, ly + 12.5, txt, 12, MUTED)
        lx += 34 + tw(txt, 12) + 22
    return f.html()


FIGURE = figure()
FIGURE_REORDER = figure_reorder()


LAB = dict(
    num=10, file='L10_live_camera.html', title='Live camera detection: threads, throughput and latency',
    zh='实时摄像头检测：多线程流水线、吞吐与延迟',
    goal=P('Run YOLO on the OV8858 and the USB camera, show it on the HDMI desktop, and tune the pipeline with numbers: frames per second, '
           'capture-to-result <b>latency</b> 延迟, drops. Understand why a second NPU worker helps and a third mostly adds latency.'),
    outline=['The pipeline: reader thread → N NPU workers (one RKNN context each) → in-order results',
             'Newest-frame policy for live sources',
             'Throughput vs latency with 1, 2, 3 workers',
             'GIL: why Python threads still help here',
             'Show on HDMI, keys, and the OV8858 vs USB camera'],
    background=(
        READ('Top: the threads and queues of <code>py/pipeline.py</code> (the C++ <code>pipeline.hpp</code> is the same design). '
             'Each worker box shows the whole chain one worker runs on one frame. '
             'Bottom: a schematic timeline that shows why a second worker helps although the RK3566 NPU has only one core.'),
        FIGURE,
        P('Every worker runs the same three stages on its own frame: <b>prepare</b> (letterbox to 640×640, BGR to RGB), the <b>NPU</b> call '
          '(<code>rknn_run</code>, the thread waits until it returns) and <b>post-process</b> (decode the six yolov8 output tensors, threshold, NMS 非极大值抑制, '
          'back to frame pixels). The workers are not split by stage: there is no "pre-process worker" and "post-process worker", so a '
          'worker never waits for another worker\'s CPU stage, only for the NPU. '
          'RKNNLite releases Python\'s GIL while the NPU runs (a Python busy loop kept 90% of its speed next to an inference thread), so threads are enough; '
          'no multiprocessing needed. Each worker has its own context because one RKNN context must not be used by two threads at once.'),
        '<span id="fig-reorder"></span>',
        P('<b>Why does the figure have a reorder box?</b> A worker stamps every frame with a sequence number <code>seq</code> when it takes the frame from the input queue, '
          'under a lock, so the number is the capture order. Two workers do not always finish in that order: if #10 is a busy scene (a long NMS), or its worker is '
          'preempted 抢占 by the OS or waits for the GIL, the empty frame #11 can be ready first. Draw, show and record still need #10 before #11. '
          '<code>results()</code> therefore parks each result in a dictionary <code>pending</code> and hands out a result only when the next number <code>nxt</code> is there. '
          'In the recorded runs the post-process took 13 ms (median) and 44 ms at most, less than the gap between two NPU jobs (about 60 ms), so a swap needs an extra stall; '
          'the buffer is a safety net, and it costs nothing when the results arrive in order.'),
        READ('Top: two consecutive frames on the two workers (schematic, same bar styles as above). The two chips at the bottom show the order in which the results reach '
             '<code>outq</code>. Below: three snapshots of the reorder buffer, the code, and what happens without it.'),
        FIGURE_REORDER,
        BOX('tip', 'Throughput or latency: more workers is not always better',
            P('Measured with the OV8858 at 1280×960 (Python, hands-on step 1):')
            + TABLE(['workers', 'frames/s', 'latency (median)'], [['1', '11.9', '139 ms'], ['2', '15.1–15.3', '183 ms'], ['3', '15.8', '236 ms']])
            + P('The third worker adds almost no frames per second — the NPU is already busy — but every frame waits longer in the queue. '
                'For a live demo, 2 workers is the balance; for an offline MP4 job, use more.')),
        KEYWORDS(['<b>throughput</b>: results per second. <b>latency</b>: delay of one frame from capture to result. They are different goals.',
                  '<b>GIL</b> (global interpreter lock): lets only one Python thread run Python code at a time; C code such as the NPU call can release it.',
                  '<b>worker</b>: a thread with its own RKNN context that runs prepare → NPU → post for one frame at a time.',
                  '<b>reorder buffer</b>: the dictionary <code>pending</code> and the counter <code>nxt</code> in <code>results()</code>; a result that arrives early waits there until all earlier frames have been handed out.',
                  '<b>drop policy</b>: for live sources the queue keeps only the newest frame, so a slow detector skips frames instead of falling behind.'])),
    steps=(
        STEP(1, 'Measure 1, 2 and 3 workers on the OV8858',
             CMD('board', '''cd ~/claude-lab/app
for w in 1 2 3; do python3 py/detect.py /dev/video0 --workers $w --seconds 8 | grep -E '^(frames|throughput|npu_ms|latency)'; done'''),
             OUT('\n'.join(ref('L10_camera.txt', '--workers %d --seconds' % w, grep=r'^(frames|throughput|npu_ms|latency)') + ('\n---' if w < 3 else '')
                           for w in (1, 2, 3))),
             TABLE(['workers', 'frames/s', 'NPU call (median)', 'latency (median)', 'reading'],
                   [['1', '11.9', '61 ms', '139 ms', 'NPU idle while the CPU prepares/decodes'],
                    ['2', '15.1', '100 ms', '183 ms', 'NPU busy most of the time: best trade-off'],
                    ['3', '15.8', '138 ms', '236 ms', 'NPU saturated: +5% fps, +29% latency']]),
             P('"NPU call" grows with workers because each call now includes waiting for the other workers\' jobs. Choose 2 for demos; 1 when latency matters most.')),
        STEP(2, 'The USB camera',
             CMD('board', '''python3 py/detect.py /dev/video9 --workers 2 --seconds 8 | grep -E '^(source|frames|throughput|npu_ms|latency)' '''),
             REF('L10_camera.txt', '/dev/video9'),
             P('640×480 frames are cheaper to convert and letterbox than 1280×960, so the CPU side is lighter: 17.6 fps.')),
        STEP(3, 'Show it on the HDMI screen',
             CMD('desk', '''cd ~/claude-lab/app
python3 py/detect.py /dev/video0 --workers 2 --show            # q or Esc quits, space pauses
python3 py/detect.py /dev/video0 --workers 2 --show --fullscreen --classes person'''),
             P('From an ssh session the program sets <code>DISPLAY=:0</code> itself; the desktop user <code>cat</code> owns the X session, so no extra permission is needed. '
               'The overlay shows fps, NPU time and latency for every frame. Point the camera at people, a bottle, a cup, a chair, a laptop — COCO classes.')),
        STEP(4, 'Record what the camera sees',
             CMD('board', '''python3 py/detect.py /dev/video0 --workers 2 --seconds 8 --record results/l10/camera.mp4 --out results/l10/camera | grep -E '^(frames|throughput)'
ffprobe -v error -show_entries stream=nb_frames,avg_frame_rate,width,height -of compact results/l10/camera.mp4'''),
             OUT('''frames      120 processed, 244 read, 120 dropped (live sources keep the newest frame)
throughput  15.2 frames/s (first to last frame, 7.8 s)
$ ffprobe -v error -show_entries stream=nb_frames,avg_frame_rate,width,height -of compact results/l10/camera.mp4
stream|width=1280|height=960|avg_frame_rate=15/1|nb_frames=120''', 'Expected output (8 s run)'),
             P('Live recordings are written at 15 fps by default (<code>--record-fps</code> to change): about what the detector delivers, so the video plays at real speed. '
               'Writing at the camera\'s 30 fps would make it play twice as fast. '),
             P('<code>frames.csv</code> has one row per processed frame with every stage time; <code>boxes.csv</code> one row per detection. Plot latency over time in a spreadsheet: '
               'the first ~1 s is slower (3A warm-up, NPU first runs).'))),
    tips=['Only one process can use a camera. Stop <code>detect.py</code> before starting <code>qt_yolo.py</code> on the same device.',
          'If fps drops in a dark room, the sensor itself slows down (longer exposure); check the <code>read</code> rate in <code>summary.txt</code>.',
          'The C++ version of the same pipeline (L12) reaches 20.7 fps / 138 ms with 2 workers: less CPU per frame.',
          'More NPU workers than 2–3 just queue on the single NPU core and use more DMA memory (~10 MB per YOLOv8n context).',
          'Use <code>--size 640x480</code> for the OV8858 to lower CPU load further; the ISP scales the full view.'],
    questions=[
        ('Why does a second worker raise fps although there is only one NPU core?',
         P('While the NPU runs worker A\'s job, worker B does CPU work (prepare, output conversion, decode). The NPU sits idle less.')),
        ('Why does latency rise with more workers?',
         P('Each frame waits longer in the NPU queue; more frames are "in flight" at once. Throughput gains flatten once the NPU is always busy.')),
        ('Live source: the camera gives 30 fps, the detector 15 fps. Where do the other 15 frames go, and why is that good?',
         P('The reader replaces the queued frame with the newest one (<code>dropped</code>). Processing old frames would only add latency; the display stays current.')),
        ('Why does each worker need its own RKNN context?',
         P('A context holds the model\'s input/output buffers and run state; concurrent calls on one context are not safe.'))],
    interview=[
        ('How do you decide between optimizing fps and latency for an edge detector?',
         P('Ask what the output drives: an alarm or a robot needs low latency (1 worker, depth-1 queues); counting/analytics needs throughput (more workers, larger batches/queues). '
           'Measure both per frame, and report P95, not only averages.')),
        ('Python is slow — why is a Python pipeline acceptable here?',
         P('The heavy parts run in native code that releases the GIL (OpenCV, NumPy, librknnrt); Python orchestrates. The remaining CPU cost is visible in the stage times and '
           'the C++ port (L12) recovers ~25%.'))],
    files=['<code>app/py/pipeline.py</code> · <code>app/py/detect.py</code> · <code>app/py/sources.py</code> (<code>open_camera</code>)'],
    done=['Your 1/2/3-worker table matches the reference within ~15%',
          'You ran the detector on the HDMI desktop with both cameras',
          'You can explain the throughput/latency trade-off with your own numbers'],
)
