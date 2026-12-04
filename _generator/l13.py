from lib import *

LAB = dict(
    num=13, file='L13_final_demo.html', title='Final demo, review and interview',
    zh='综合演示、复盘与面试',
    goal=P('Present four live demos on this board from one checklist — photo, MP4 with recording, a stream pushed from the PC, the OV8858 camera in a Qt window — '
           'with evidence that makes the claim "this runs on the RK3566 NPU" reproducible. Then review what was wrong in the first lab set and answer interview questions.'),
    outline=['One-command rehearsal: <code>scripts/rehearse.sh</code>',
             'The live demo script (HDMI screen + PC)',
             'Evidence: versions, model checksums, stage times, recordings',
             'Review of <code>opencv_study/labs</code> (the first version) and what changed',
             'Mock interview'],
    steps=(
        STEP(1, 'Rehearse everything that does not need a person (≈2 minutes)',
             CMD('board', '''cd ~/claude-lab/app
bash scripts/rehearse.sh results/run-01 > /dev/null 2>&1; grep -E '^(########|source|frames|throughput|latency|  want|objects|median)' results/run-01/rehearsal.log'''),
             OUT('''######## photo
objects: person 0.86, person 0.86, bus 0.86, person 0.86, person 0.31
######## NPU C API
  want_float=1  set+run+get median 60.46 ms (p95 69.29) | NPU run_duration median 38.88 ms
  want_float=0  set+run+get median 43.69 ms (p95 44.92) | NPU run_duration median 37.20 ms
######## MP4 file
throughput  17.6 frames/s (first to last frame, 13.6 s)
######## live UDP
throughput  17.0 frames/s (first to last frame, 10.5 s)
latency_ms   n=175  median= 155.91 ms  p95= 233.86 ms
######## OV8858
throughput  15.3 frames/s (first to last frame, 9.8 s)
latency_ms   n=145  median= 182.80 ms  p95= 211.93 ms
######## C++ camera
frames 138 processed, 200 read, 62 dropped | 20.7 frames/s (first to last frame, 6.6 s)
######## C++ MP4
frames 240 processed, 240 read, 0 dropped | 22.2 frames/s (first to last frame, 10.8 s)''', 'Expected output (shortened, from our run-01)'),
             P('The folder keeps <code>rehearsal.log</code> (including <code>check_board.sh</code>), <code>photo/first.jpg</code>, <code>movie/annotated.mp4</code> and the CSV files of every run.')),
        STEP(2, 'The live demo (10 minutes, in this order)',
             TABLE(['#', 'Where', 'Command', 'What to say'],
                   [['1', 'board', '<code>bash scripts/check_board.sh</code>', 'versions: runtime 1.5.0 / driver 0.8.2 / models v4; why the toolkit must match'],
                    ['2', 'desktop', '<code>python3 py/detect.py assets/bus.jpg --show</code>', 'letterbox, NPU, decode, NMS; the bus at 0.86'],
                    ['3', 'desktop', '<code>python3 py/detect.py assets/test.mp4 --size 1280x720 --realtime --workers 2 --show</code>', 'VPU decode (mppvideodec) + RGA scaling, newest-frame policy'],
                    ['4', 'desktop + WSL', 'board: <code>python3 py/qt_yolo.py</code>, source <i>UDP stream</i>, Start; WSL: <code>bash host/push_stream.sh</code>', 'live stream from the PC, IDR interval, latency'],
                    ['5', 'desktop', '<code>./build/qt_yolo_cpp</code>, source <i>OV8858</i>, workers 2', 'C++ int8 decode: ~21 fps, ~140 ms; slider changes confidence live'],
                    ['6', 'board', '<code>./build/rknn_info models/yolov8n_cut_rk3566_i8.rknn 30</code>', 'quantization parameters, NPU time vs API time']])),
        STEP(3, 'Bring the evidence to Windows',
             CMD('wsl', '''cd /mnt/d/RockChip/opencv_study/claude_lab
scp -r cat@192.168.3.45:claude-lab/app/results/run-01 my_notes/'''),
             P('A claim is reproducible when it names: board and kernel (<code>uname -v</code>), runtime/driver/toolkit versions, model file and checksum, input, '
               'what the timer covers (NPU run vs API call vs frame), median and P95, and the exact command.')),
        STEP(4, 'Review: what the first lab set (opencv_study/labs) got wrong, and what this course does instead',
             TABLE(['First version', 'Problem found on this board', 'claude_lab'],
                   [['Camera via <code>cv2.CAP_V4L2</code>', 'works only with our single-planar kernel patch (#32); fails on the vendor kernel #31', '<code>v4l2-ctl</code> pipe (30 fps) on both kernels; GStreamer path explained (2 buffers → 20 fps); CAP_V4L2 kept as #32 option (L03)'],
                    ['MP4 via software FFmpeg pipe (PPM)', 'ignores the VPU; ~3 cores for decode', '<code>mppvideodec</code> → NV12 → cvtColor, decoder scaling; traps measured (L02)'],
                    ['"OpenCV/FFmpeg returned 42 of 240 frames"', 'right observation, no cause', 'cause: Rockchip FFmpeg\'s default decoder is <code>h264_rkmpp</code> (L02)'],
                    ['One model, YOLOv5s (vendor demo)', 'no conversion, no YOLOv8, decoder tied to one export', 'toolkit 1.5.0 venv, YOLOv5s + YOLOv8n converted by you, two v5 exports, cut v8 head (L06–L08)'],
                    ['Toolkit version not addressed', 'vendor 2026 models and toolkit ≥1.5.2 produce v6 files the board rejects', 'version chain explained and checked in code (L00, L04, L06)'],
                    ['<code>want_float=1</code> in a ctypes wrapper', '~11–17 ms per frame of CPU de-quantization', 'RKNNLite for learning; C++ int8 decode for speed (L05, L12)'],
                    ['Single-threaded loop, ~7 fps camera', 'NPU idle during CPU work', 'reader + N workers, newest-frame policy: 15 fps (Python) / 21 fps (C++) (L10, L12)'],
                    ['Qt viewer polling a JPEG file every 100 ms; PyQt5 not installed', 'extra JPEG encode/decode, latency, "offscreen only" test', 'QThread + signals carry QImage; PyQt5 and C++ Qt apps tested on HDMI and offscreen (L11, L12)'],
                    ['"Live MP4" = loopback HTTP on the board', 'not a real network source', 'PC pushes MPEG-TS over UDP to the board; IDR/GOP join-time measured (L09)'],
                    ['Thin pages', 'no background, questions or captured per-step outputs', 'every step has its command and the captured output from this board']])),
        STEP(5, 'Known limits of this course',
             UL(['librknnrt stays at 1.5.0 (no runtime upgrade): vendor examples for YOLO11/yolo-world/… in the 2026 archive need runtime 2.3.2.',
                 'RGA is used only inside <code>mppvideodec</code> scaling; direct librga calls (C) and zero-copy NPU buffers are the next optimization steps.',
                 'Pushing results back to Windows (<code>--udp-out</code>) needs a player and a firewall rule on Windows; verified on the board side only.']))),
    tips=['Before a live demo: <code>systemctl is-active rkaiq_3A.service</code>, close other camera users, and run the camera once for 2 s (3A warm-up).',
          'Keep <code>results/run-01</code> as your baseline; compare later runs against it after any change (model, kernel, packages).',
          'If anything hangs, check <code>dmesg | tail</code> first (NPU timeouts, RGA errors) — and never ask <code>mppvideodec</code> for BGR (L02).'],
    questions=[
        ('Which three numbers would you quote for "YOLOv8n on RK3566", and with what conditions?',
         P('NPU run ≈ 37–40 ms (PERF_RUN, int8, 640×640); full pipeline ≈ 21–22 fps in C++ with 2 workers on 720p video; camera latency ≈ 140 ms median. '
           'Conditions: runtime 1.5.0, toolkit 1.5.0, NPU devfreq default, kernel #32, 20-image calibration.')),
        ('Name the two board facts that would have broken a "copy the vendor example" approach.',
         P('The runtime only accepts RKNN format v4 (vendor 2026 models are v6); and the camera main path is multiplanar-only on the vendor kernel (OpenCV 4.2 V4L2 cannot open it).'))],
    interview=[
        ('You join a project with an RK3566 board and a YOLO model trained by another team. What are your first five steps?',
         P('1) Read the board\'s runtime/driver versions; 2) export the model to ONNX and inspect the head; 3) convert with the matching toolkit, cutting post-processing if needed, '
           'calibrate with their data; 4) verify on known images on the board with a matching decoder; 5) build the I/O pipeline with hardware decode/scaling and measure per-stage times.')),
        ('Your demo shows 20 fps but the customer measures 8 fps. What do you ask?',
         P('Which input (resolution, codec, camera path), which timer (end-to-end vs inference), how many workers/threads, which model and conf, display or not, '
           'thermal/DVFS state — then reproduce with their exact command and compare stage times.')),
        ('What would you improve next on this system?',
         P('Zero-copy NPU input from NV12 via RGA (no CPU letterbox/convert), int8 decode in Python via a small C extension, a runtime upgrade with a re-validated model set, '
           'and tracking to count objects instead of per-frame boxes.'))],
    files=['<code>app/scripts/rehearse.sh</code> · <code>app/scripts/check_board.sh</code> · <code>../labs/</code> (first version, for the review)'],
    done=['<code>rehearse.sh</code> passes and you kept <code>results/run-01</code>',
          'You ran the 6-step live demo once from the table without notes',
          'You can answer the interview questions in about a minute each'],
)
