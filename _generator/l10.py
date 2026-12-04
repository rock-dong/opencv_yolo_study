from lib import *


def _bar(f, x0, k, y, a, b, kind):
    style = {'cpu': (BLUE, '#dcebf7'), 'npu': (GREY, '#c9ced6'), 'wait': ('#9ca3af', WHITE)}[kind]
    f.rect(x0 + a * k, y, (b - a) * k, 24, style[0], style[1], 3, 1.3, '4 3' if kind == 'wait' else None)


def figure():
    f = Fig('l10', 540, 'Threads, queues and why two workers keep the single NPU core busy',
            'The reader thread puts frames into an input queue: for live sources one slot where the newest frame replaces the old '
            'one, for files two per worker. Each worker has its own RKNN context and runs prepare, NPU and post-processing; the results '
            'are put back in frame order and drawn, shown or recorded. Latency is the time from reading a frame to having its result. '
            'In the schematic timeline one worker leaves the NPU idle while it prepares and post-processes; with two workers the CPU '
            'work of one overlaps the NPU time of the other, so the NPU is busy all the time.')
    f.box(14, 52, 140, 56, 'reader thread', ['camera, file or UDP'], BLUE, center=True, lsize=12)
    f.arrow([(154, 80), (196, 80)], 'data', n=1, at=(175, 56))
    f.box(196, 44, 200, 72, 'input queue', ['live: 1 slot, newest wins', 'file: 2 × workers'], PURPLE, center=True, lsize=12)
    f.arrow([(396, 72), (418, 72), (418, 52), (440, 52)], 'data', r=5)
    f.arrow([(396, 88), (418, 88), (418, 108), (440, 108)], 'data', r=5)
    f.box(440, 30, 170, 44, 'worker 1', ['own RKNN context'], BLUE, center=True, tsize=13, lsize=11.5)
    f.box(440, 86, 170, 44, 'worker 2', ['own RKNN context'], BLUE, center=True, tsize=13, lsize=11.5)
    f.badge(440, 30, 2)
    f.arrow([(610, 52), (632, 52), (632, 72), (654, 72)], 'data', r=5)
    f.arrow([(610, 108), (632, 108), (632, 88), (654, 88)], 'data', r=5)
    f.box(654, 52, 160, 56, 'reorder', ['by sequence number'], PURPLE, center=True, lsize=12)
    f.arrow([(814, 80), (850, 80)], 'data', n=3, at=(832, 56))
    f.box(850, 52, 140, 56, 'draw · show', ['record · stream'], BLUE, center=True, lsize=12)
    f.add(f'<path d="M84 122 V136 H920 V122" fill="none" stroke="{VERM}" stroke-width="2"/>')
    f.text(502, 156, 'latency = time from reading a frame to having its result (what you see on the screen)', 12.5, VERM, 700,
           'middle')
    # timelines (schematic)
    f.line(10, 178, 990, 178, '#e2e8f0', 1.5, '3 4')
    f.text(14, 202, 'Schematic timeline, 240 ms (NPU ≈ 40 ms per frame; prepare and post-process on the CPU)', 13, INK, 700)
    X0, K = 150, 3.4
    one = {'worker 1': [(0, 12, 'cpu'), (12, 52, 'npu'), (52, 66, 'cpu'), (66, 78, 'cpu'), (78, 118, 'npu'), (118, 132, 'cpu'),
                        (132, 144, 'cpu'), (144, 184, 'npu'), (184, 198, 'cpu'), (198, 210, 'cpu'), (210, 240, 'npu')]}
    two = {'worker 1': [(0, 12, 'cpu'), (12, 52, 'npu'), (52, 66, 'cpu'), (66, 78, 'cpu'), (78, 92, 'wait'), (92, 132, 'npu'),
                        (132, 146, 'cpu'), (146, 158, 'cpu'), (158, 172, 'wait'), (172, 212, 'npu'), (212, 226, 'cpu'),
                        (226, 238, 'cpu')],
           'worker 2': [(6, 18, 'cpu'), (18, 52, 'wait'), (52, 92, 'npu'), (92, 106, 'cpu'), (106, 118, 'cpu'), (118, 132, 'wait'),
                        (132, 172, 'npu'), (172, 186, 'cpu'), (186, 198, 'cpu'), (198, 212, 'wait'), (212, 240, 'npu')]}
    y = 220
    for title, rows, note in (('1 worker', one, 'NPU idle while the worker prepares and post-processes → one result every ~66 ms'),
                              ('2 workers', two, 'CPU work overlaps the other worker\'s NPU time → NPU never idle, one result every ~40 ms')):
        f.text(14, y + 16, title, 13.5, INK, 700)
        for name, segs in rows.items():
            y += 30
            f.text(140, y + 17, name, 12, MUTED, 400, 'end')
            for a, b, kind in segs:
                _bar(f, X0, K, y, a, b, kind)
        y += 30
        f.text(140, y + 17, 'NPU core', 12, INK, 700, 'end')
        f.rect(X0, y, 240 * K, 24, GREY, '#f5f6f8', 3, 1)
        for name, segs in rows.items():
            for a, b, kind in segs:
                if kind == 'npu':
                    f.rect(X0 + a * K, y, (b - a) * K, 24, GREY, '#c9ced6', 3, 1.3)
                    f.text(X0 + (a + b) / 2 * K, y + 16, name.replace('worker ', 'w'), 11.5, INK, 700, 'middle')
        f.text(X0 + 240 * K, y + 44, note, 12, BLUE, 700, 'end')
        y += 52
    for ms in range(0, 241, 40):
        f.line(X0 + ms * K, y - 4, X0 + ms * K, y + 2, MUTED, 1.2)
        f.text(X0 + ms * K, y + 16, '%d ms' % ms, 11, MUTED, 400, 'middle')
    f.legend(14, y + 36, [('box', BLUE, 'CPU: prepare / post-process'), ('box', GREY, 'NPU: rknn_run'),
                          ('box', '#9ca3af', 'waiting for the NPU (dashed)')])
    return f.html()


FIGURE = figure()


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
             'Bottom: a schematic timeline that shows why a second worker helps although the RK3566 NPU has only one core.'),
        FIGURE,
        P('RKNNLite releases Python\'s GIL while the NPU runs (a Python busy loop kept 90% of its speed next to an inference thread), so threads are enough; '
          'no multiprocessing needed. Each worker has its own context because one RKNN context must not be used by two threads at once.'),
        BOX('tip', 'Throughput or latency: more workers is not always better',
            P('Measured with the OV8858 at 1280×960 (Python, hands-on step 1):')
            + TABLE(['workers', 'frames/s', 'latency (median)'], [['1', '11.9', '139 ms'], ['2', '15.1–15.3', '183 ms'], ['3', '15.8', '236 ms']])
            + P('The third worker adds almost no frames per second — the NPU is already busy — but every frame waits longer in the queue. '
                'For a live demo, 2 workers is the balance; for an offline MP4 job, use more.')),
        KEYWORDS(['<b>throughput</b>: results per second. <b>latency</b>: delay of one frame from capture to result. They are different goals.',
                  '<b>GIL</b> (global interpreter lock): lets only one Python thread run Python code at a time; C code such as the NPU call can release it.',
                  '<b>worker</b>: a thread with its own RKNN context that runs prepare → NPU → post for one frame at a time.',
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
